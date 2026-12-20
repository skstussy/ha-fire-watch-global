"""Fire Watch Global readiness and routing regressions with isolated targets."""

import json
from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from test_patch71 import T, item, prepared

from custom_components.ha_fire_watch_global import monitoring, regional
from custom_components.ha_fire_watch_global import readiness as r
from custom_components.ha_fire_watch_global.core import DAY


def test_local_baseline_recovery_and_gap():
    days = [[T - DAY * i + offset, 5] for i in [3, 2, 1] for offset in (-3600, 0)]
    spike = [[T - 2700, 50], [T - 1800, 4], [T - 900, 5], [T, 6]]

    def sample(rows):
        return r.room_stats(rows, 6, T, UTC, 35)

    assert sample(days + spike)["returned"] == {"t": T, "duration": 2700}
    assert not sample(days[2:] + spike)["baseline"]
    assert not sample(days + spike[:-1])["returned"]
    assert not sample(days + [[T - 5000, 44]] + spike[1:])["returned"]
    assert sample([[T - 900 * i, 4] for i in range(24, -1, -1)])["status"] == "constant"


@pytest.mark.parametrize(
    ("age", "unit", "value", "expected"),
    [
        (0, "µg/m³", "4", "current"),
        (1801, "µg/m³", "4", "stale"),
        (0, "ppm", "3", "units"),
        (0, "µg/m³", "nan", "invalid"),
        (0, "µg/m³", "12000", "range"),
    ],
)
def test_room_quality(age, unit, value, expected):
    d = prepared().data
    s = SimpleNamespace(
        state=value,
        last_reported=datetime.fromtimestamp(T - age, UTC),
        attributes={"device_class": "pm25", "unit_of_measurement": unit},
    )
    ids = [f"sensor.p{i}" for i in range(10)]
    for t in [T, T + 1]:
        r.rooms(d, {"rooms": ids}, dict.fromkeys(ids, s), t, UTC)
    assert len(d["room_quality"]) == 8
    assert all(v["status"] == expected for v in d["room_quality"])
    assert len(d["room_samples"][ids[0]]) == int(expected == "current")


async def test_instruments_and_loss():
    rt = prepared()
    d = rt.data
    d["points"][0]["group"] = "A"
    await rt.check_alerts(T, True)
    d["points"].append(dict(d["points"][0], source="NOAA-20", id="B"))
    await rt.check_alerts(T + 60, True)
    assert d["brief"]["multiple"] == 1
    rt.dispatch.assert_any_call("multi_satellite")
    d["health"]["MODIS"]["error"] = "timeout"
    await rt.check_alerts(T + 120, True)
    assert not d["brief"]["multiple"]
    assert d["health_log"]["MODIS"] == {"checks": 3, "usable": 2}
    rt.dispatch.assert_any_call("essential_loss")
    assert len([v for v in d["milestones"] if v["kind"] == "multi_satellite"]) == 1


def test_comparison_gaps():
    d = prepared().data
    d.update(
        analysis={"end": T, "covered": True},
        points=[dict(d["points"][0], t=T - h * 3600, group="A") for h in (11, 5, 4, 2, 1)],
    )
    assert r.evolution(d, T)[0]["trend"] == "more"
    d["analysis"]["covered"] = False
    assert r.evolution(d, T)[0]["trend"] == "limited"


async def test_explicit_cancellation_only():
    rt = prepared()
    await rt.check_alerts(T, True)
    d = rt.data
    old = {"readiness": dict(rt.state["readiness"], warning="Active", warning_id="alpha")}
    for ref in ["beta", "alpha"]:
        d["regional_warning"] = {"status": "Cancelled", "references": [ref]}
        events = r.assess(d, rt.opt, {}, T, UTC, old, {})
        assert ("warning_cancelled" in events) == (ref == "alpha")


async def test_replay_routing_and_health():
    rt = prepared()
    d = rt.data
    phone = rt.opt["phones"][0]
    rt.opt.update(closer_only=[phone], closer=True, notify_inner=True, notify_outer=True)
    d["zones"][2]["notify"] = True
    await rt.check_alerts(T, True)
    d["reports"] = [dict(item(), km=30)]
    await rt.check_alerts(T + 60, True)
    rt.hass.services.async_call.assert_not_called()
    d["reports"][0]["km"] = 2
    await rt.check_alerts(T + 120, True)
    send = rt.hass.services.async_call
    send.assert_awaited_once()
    assert "Closer report" in send.call_args.args[2]["message"]
    assert d["device_health"]["1"]["accepted"] == 1
    assert d["cooling"][0]["count"] == 1
    log = d["route_log"]
    rows = r.replay(log + log[-1:], rt.opt, d["watch"], UTC, rt.device_numbers)
    assert [v["reason"] for v in rows] == ["Inward only", "Would advise", "Cooldown"]
    send.assert_awaited_once()
    assert phone not in json.dumps(rows)


async def test_quiet_heat_and_wind_replay():
    rt = prepared()
    rt.opt.update(quiet_start=0, quiet_end=23)
    await rt.check_alerts(T, True)
    rt.data["points"].append(dict(rt.data["points"][0], id="b", t=T + 3600))
    await rt.check_alerts(T + 3600, True)
    log = rt.data["route_log"]
    assert len(log) == 1

    def check():
        return r.replay(log, rt.opt, {}, UTC, rt.device_numbers)[0]

    assert check()["reason"] == "Quiet hours"
    rt.opt.update(quiet_end=0)
    assert check()["key"] == "heat + wind"
    assert check()["reason"] == "Would advise"
    rt.hass.services.async_call.assert_not_called()


async def test_annual_outage_restart():
    rt = prepared()
    for hour in range(366 * 24):
        if hour in (0, 4000):
            if hour:
                saved = json.loads(json.dumps(rt.store.async_save.call_args.args[0]))
                assert len(json.dumps(saved)) < 2_000_000
                rt = prepared()
                rt.hass.async_add_executor_job = AsyncMock(side_effect=lambda f, *a: f(*a))
                rt.store.async_load.return_value = saved
                rt.data["extended"] = True
                await rt.restore()
            rt.data.update(extended=True, points=[], Weather=[])
            rt.opt.update(phones=[], year=True)
        t = T + hour * 3600
        d = rt.data
        for row in d["health"].values():
            row.update(at=t, stamp=t, error="offline" if 3960 <= hour < 4032 else "")
        rt.days = monitoring.context(dict(d, days=rt.days), [], t)
        await rt.check_alerts(t, True)
        if hour % 100 == 0:
            rt.store.async_save.reset_mock()
            rt.dispatch.reset_mock()
    assert len(rt.days) == 365
    checks = d["health_log"]["MODIS"]
    assert checks["checks"] == 366 * 24 and checks["checks"] - checks["usable"] == 72
    assert sum(e["kind"] == "essential_loss" for e in d["milestones"]) == 1
    rt.hass.services.async_call.assert_not_called()


async def test_many_places_and_reports():
    watches = [prepared() for _ in range(25)]
    for i, rt in enumerate(watches):
        rt.opt["phones"] = []
        rt.data["name"] = str(i)
        await rt.check_alerts(T, True)
    rows = [dict(item(i), point=[100, 10.04 + i / 10000]) for i in range(1000)]
    rt = watches[0]
    regional.regional(rt.data, {}, {"US": {"rows": rows}}, T)
    await rt.check_alerts(T + 60, True)
    assert sum(rt.data["zone_counts"]) == 1000
    assert len(rt.data["reports"]) == 100 and len(rt.data["route_log"]) == 200
    assert not any(w.data["reports"] for w in watches[1:])
    assert not any(w.hass.services.async_call.called for w in watches)


async def test_replay_preserves_transitions_when_changing_notifications():
    rt = prepared()
    await rt.check_alerts(T, True)
    rt.data["reports"] = [item()]
    await rt.check_alerts(T + 60, True)
    saved = json.loads(json.dumps(rt.store.async_save.call_args.args[0]))
    for limit in (5, 4):
        restored = prepared()
        restored.hass.async_add_executor_job = AsyncMock(side_effect=lambda f, *a: f(*a))
        restored.store.async_load.return_value = saved
        restored.data["zones"][0].update(limit=limit, notify=False)
        await restored.restore()
        assert len(restored.data["route_log"]) == int(limit == 5)
        restored.hass.services.async_call.assert_not_called()
