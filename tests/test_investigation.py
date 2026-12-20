"""Local synthetic observations, no live notifications or network."""

import json
from unittest.mock import AsyncMock, call

import pytest
from test_stable import T, item, prepared, reading

from custom_components.ha_fire_watch_global import evidence
from custom_components.ha_fire_watch_global.investigation import journal, modify
from custom_components.ha_fire_watch_global.runtime import validate_history


async def test_journal_gap_and_notes():
    rt = prepared()
    rt.opt.update(outdoor="sensor.air", rooms=["sensor.a", "sensor.b"], phones=[])
    for i, values in enumerate([(4, 6, 5), (46, 12, 4), (52, 45, 44), (61, 68, 33), (60, 34, 32)]):
        t = T + i * 900
        rt.hass.states = {
            k: reading(t, v)
            for k, v in zip(["sensor.air", "sensor.a", "sensor.b"], values, strict=True)
        }
        await rt.check_alerts(t, True)
    d = rt.data
    for kind in ["outdoor_jump", "room_pair", "multiple_rooms"]:
        assert rt.dispatch.call_args_list.count(call(kind)) == 1
    events = d["book"]["events"]
    uid = f"1-{T + 1800}"
    assert events[uid]["paired"] and events[uid]["peak"] == 68
    assert events[uid]["below"] == T + 3600
    modify(d, {"action": "annotate", "uid": uid, "label": "Dust", "note": "x" * 400}, t)
    assert len(events[uid]["note"]) == 240
    rt.hass.states = {}
    await rt.check_alerts(t + 1801, True)
    rt.dispatch.assert_any_call("monitor_lost")
    assert d["book"]["events"][f"0-{T + 900}"]["gap"]
    assert not d["book"]["active"]
    assert "room_return" not in [a.args[0] for a in rt.dispatch.call_args_list]
    rt.hass.services.async_call.assert_not_called()


async def test_mask_keeps_raw_points_and_agency():
    rt = prepared()
    rt.opt.update(phones=[])
    d = rt.data
    d["points"][0].update(lat=10, lon=100)
    modify(d, {"action": "mask", "uid": "", "area": [10, 100, 1], "delay": 1}, T)
    await rt.check_alerts(T, True)
    d["points"].append(dict(d["points"][0], id="b", t=T + 60))
    d["reports"] = [item()]
    await rt.check_alerts(T + 60, True)
    assert d["exposure"]["facts"]["heat"] and len(d["points"]) == 2
    rt.dispatch.assert_any_call("zone_entry")
    for t in [T + 3600, T + 3660]:
        await rt.check_alerts(t, True)
    assert rt.dispatch.call_args_list.count(call("suppression_expired")) == 1
    assert call("nearby") not in rt.dispatch.call_args_list
    assert not d["masks"]


@pytest.mark.parametrize(
    "area", [[10, 100, 0], [10, 100, 11], [11, 100, 1], [10, 100, float("nan")], []]
)
def test_bounds(area):
    with pytest.raises(ValueError):
        modify(prepared().data, {"action": "mask", "uid": "", "area": area, "delay": 24}, T)


async def test_outdoor_grading_freezes_and_trims():
    rt = prepared()
    await rt.check_alerts(T, True)
    d = rt.data
    d["predictions"] = [
        {"saved": T - 3600, "t": T, "pm": 50, "wind": 12},
        {"saved": T + 1, "t": T + 3600, "pm": 15},
    ]
    d["measurements"]["outdoor"] = [[T + 10, 28], [T + 1400, 32], [T + 3650, 8]]
    journal(d, T + 7200)
    assert d["book"]["scores"] == {str(T): [20, 12, 2]}
    d["predictions"][0]["pm"] = 99
    journal(d, T + 10800)
    assert d["book"]["scores"][str(T)][0] == 20
    for days in range(1, 750):
        journal(d, T + 86400 * days)
    assert len(d["book"]["days"]) == 30 and not d["book"]["scores"]


async def test_support_and_held():
    rt = prepared()
    rt.opt.update(phones=[], hold_minutes=5)
    d = rt.data
    d["points"][0]["group"] = "abc"
    d["reports"] = [dict(item(edge=2), matches=["abc"])]
    evidence.change(d, "watch", "US:0", T)
    await rt.check_alerts(T, True)
    d["reports"][0]["edge"] = 1
    d["points"].append(dict(d["points"][0], source="NOAA-20", id="b"))
    for i in range(1, 8):
        await rt.check_alerts(T + 60 * i, False)
    for k in ["watch_support", "boundary_closer", "priority_held"]:
        assert rt.dispatch.call_args_list.count(call(k)) == 1


@pytest.mark.parametrize("allowed", [True, False])
async def test_extra_stage_keeps_target_controls(allowed):
    rt = prepared()
    rt.opt.update(stage_sat=True, exclude_intelligence=[] if allowed else ["mobile_app_test"])
    d = rt.data
    d["points"][0]["group"] = "abc"
    await rt.check_alerts(T, True)
    d["points"].append(dict(d["points"][0], source="NOAA-20", id="b", km=25))
    await rt.check_alerts(T + 60, True)
    await rt.check_alerts(T + 120, True)
    assert rt.hass.services.async_call.await_count == int(allowed)
    if allowed:
        assert "unconfirmed" in rt.hass.services.async_call.call_args.args[2]["message"]
        assert "push" not in rt.hass.services.async_call.call_args.args[2].get("data", {})


@pytest.mark.parametrize("version", ["0.9.1", "1.0.0", "1.1.0"])
async def test_restore_legacy_shapes(version):
    rt = prepared()
    await rt.check_alerts(T, True)
    saved = json.loads(json.dumps(rt.store.async_save.call_args.args[0]))
    if version != "1.1.0":
        for k in ["book", "masks", "analysis_options"]:
            saved.pop(k)
        saved["state"].pop("insights")
    if version == "0.9.1":
        for k in ["lifecycles", "feed_streak", "brief_settings"]:
            saved.pop(k)
        saved["state"].pop("focus")
    r = prepared()
    r.hass.async_add_executor_job = AsyncMock(side_effect=lambda fn, *a: fn(*a))
    r.store.async_load.return_value = saved
    await r.restore()
    await r.check_alerts(T + 60, True)
    assert r.data["book"]["days"] and not r.data["masks"]
    r.hass.services.async_call.assert_not_called()
    with pytest.raises(TypeError):
        validate_history(dict(saved, book=[]))
