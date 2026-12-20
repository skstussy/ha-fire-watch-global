"""Exercise full-coverage zones, outages and simulated targets."""

from unittest.mock import AsyncMock, Mock, patch

import pytest
from test_watch_recovery import T, item, setup_watch

from custom_components.ha_fire_watch_global import command as cmd
from custom_components.ha_fire_watch_global import international, regional


def prepared():
    rt = setup_watch(0)
    rt.opt.update(agency_alerts=False, remind=0, intelligent=True)
    rt.data.update(baselines=["US"])
    rt.data["zones"][0]["notify"] = True
    rt.dispatch = Mock()
    return rt


async def test_restore_boundary():
    rt = prepared()
    d = rt.data
    d["reports"] = [dict(item(), boundary="US boundary", km=40, edge=3)]
    for i, error in enumerate(["", "offline", ""]):
        d["health"]["US boundary"]["error"] = error
        await rt.check_alerts(T + i * 60, True)
        assert d["boundary_gap"] == bool(error)
    assert "zone_entry" not in [call.args[0] for call in rt.dispatch.call_args_list]


async def test_overflow():
    rt = prepared()
    d = rt.data
    await rt.check_alerts(T, True)
    rows = [dict(item(i), point=[100, 10.24]) for i in range(201)]
    rows.append(
        dict(
            item(500),
            point=[100, 10.32],
            rings=[[[100, 10.01], [100, 10.02], [100.1, 10.02], [100, 10.01]]],
        )
    )
    regional.regional(d, {}, {"US": {"rows": rows}}, T)
    await rt.check_alerts(T + 60, True)
    assert len(d["reports"]) == 100 and d["zone_counts"] == [1, 0, 201]
    assert d["reports"][0]["id"] == "US:500"
    rt.dispatch.assert_any_call("zone_entry")


async def test_separate_targets():
    rt = prepared()
    rt.opt.update(
        phones=["mobile_app_a", "mobile_app_b", "mobile_app_c"],
        exclude_intelligence=["mobile_app_c"],
    )
    send = rt.hass.services.async_call
    send.side_effect = [None, RuntimeError(), None, None]
    await rt.check_alerts(T, True)
    for i in (1, 2):
        rt.data["reports"].append(item(i))
        await rt.check_alerts(T + 60 * i, True)
        if i == 1:
            assert list(rt.state["advisories"]) == ["mobile_app_a"]
    assert send.await_count == 4
    assert "US:2" in send.call_args.args[2]["message"]


async def test_stale_deferred():
    rt = prepared()
    await rt.check_alerts(T, True)
    rt.store.async_save.side_effect = [RuntimeError(), None]
    rt.data["reports"] = [item()]
    await rt.check_alerts(T + 60, True)
    assert rt.deferred
    rt.data["reports"][0]["out"] = True
    await rt.check_alerts(T + 120, True)
    rt.hass.services.async_call.assert_not_called()


@pytest.mark.parametrize("failed", [True, False])
async def test_fallback(failed):
    rt = prepared()
    rt.hass.async_add_executor_job = AsyncMock(side_effect=lambda fn, *args: fn(*args))
    meta = rt.data["health"]["US"]
    canada = [dict(item(i), id=f"CA:{i}", name=f"BC · K{i}") for i in (1, 2)]
    rt.client.fetch.side_effect = [
        (meta, {"rows": canada}),
        RuntimeError()
        if failed
        else (meta, {"rows": [dict(item(), id="BC:2026-K1")], "partial": True}),
    ]
    with (
        patch(
            "custom_components.ha_fire_watch_global.runtime.routes",
            return_value={"CA": "a", "BC": "b"},
        ),
        patch("custom_components.ha_fire_watch_global.runtime.time", return_value=T),
    ):
        await rt.supplemental(T)
    assert {r["id"] for r in rt.data["reports"]} == {"CA:2", "CA:1" if failed else "BC:2026-K1"}


def test_wrong_day():
    with pytest.raises(ValueError):
        international.inpe(b"lat,lon,data_hora_gmt,satelite\n1,2,2001-01-01,GOES-19", T)


def test_timing():
    d = prepared().data
    d.update(
        measurements={"outdoor": [[T - 6500, 1], [T - 4600, 2], [T - 3400, 30], [T - 2300, 50]]},
        trend={"rapid": True, "t": T},
        room=[{"key": "outdoor", "value": 55, "t": T - 30}],
        outlook=[{"aligned": False}],
    )
    assert cmd.trends(d, T)["outdoor"]["delta"] is None
    state = {}
    assert "inside_after" in cmd.transitions(
        d,
        {},
        T,
        {"intelligence": {"high": True, "outside_at": T - 9000, "outside_sample": T - 3000}},
        state,
        d,
    )
    assert state["intelligence"]["outside_at"] == T - 30
