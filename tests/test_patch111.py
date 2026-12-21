"""Regression cases for the eight issues reproduced with Global 1.1."""

import json
from unittest.mock import AsyncMock, call

import pytest
from test_stable import T, item, prepared, reading

from custom_components.ha_fire_watch_global import evidence
from custom_components.ha_fire_watch_global.investigation import journal, modify


async def test_multi_reconnect():
    r = prepared()
    r.opt.update(phones=[], rooms=["sensor.a", "sensor.b"])
    for i, v in enumerate([5, 45, None, 45, 5, 45]):
        r.hass.states = (
            {k: reading(T + 60 * (1 if i == 3 else i), v) for k in r.opt["rooms"]} if v else {}
        )
        await r.check_alerts(T + 60 * i, True)
        if i == 3:
            assert r.dispatch.call_args_list.count(call("multiple_rooms")) == 1
    assert r.dispatch.call_args_list.count(call("multiple_rooms")) == 2


async def test_idle_expiry():
    r = prepared()
    r.opt.update(phones=[])
    modify(r.data, {"action": "mask", "uid": "", "area": [10, 100, 1], "delay": 1}, T - 3540)
    await r.check_alerts(T, True)
    for i in [1, 2]:
        await r.check_alerts(T + i * 60, False)
    assert r.dispatch.call_args_list.count(call("suppression_expired")) == 1
    assert not r.store.async_save.call_args.args[0]["masks"]


@pytest.mark.parametrize("valid", [True, False])
async def test_delayed_support(valid):
    r = prepared()
    r.opt.update(stage_sat=True)
    p = r.data["points"][0]
    p.update(group="abc")
    await r.check_alerts(T, True)
    r.store.async_save.side_effect = [RuntimeError(), None, None]
    r.data["points"].append(dict(p, source="NOAA-20", id="b", km=25))
    await r.check_alerts(T + 60, True)
    assert r.deferred
    if not valid:
        r.data["points"].pop()
    await r.check_alerts(T + 120, True)
    assert r.hass.services.async_call.await_count == int(valid)


async def test_fast_outdoor():
    r = prepared()
    r.opt.update(phones=[], outdoor="sensor.garden")
    for i, v in enumerate([5, 60, 61, 62]):
        r.hass.states = {"sensor.garden": reading(T + 60 * i, v)}
        await r.check_alerts(T + 60 * i, False)
    assert r.dispatch.call_args_list.count(call("outdoor_jump")) == 1


async def test_boundary_gap():
    r = prepared()
    r.opt.update(phones=[])
    r.data["reports"] = [item(edge=3)]
    for i, v in enumerate([3, None, 1, 1]):
        r.data["reports"][0]["edge"] = v
        await r.check_alerts(T + i * 60, True)
    assert r.dispatch.call_args_list.count(call("boundary_closer")) == 1


async def test_second_group():
    r = prepared()
    r.opt.update(phones=[])
    d = r.data
    p = d["points"][0]
    p.update(group="abc")
    d["reports"] = [dict(item(edge=2), matches=["abc", "def"])]
    evidence.change(d, "watch", "US:0", T)
    d["points"].append(dict(p, id="b", group="def"))
    await r.check_alerts(T, True)
    for i, g in enumerate(["abc", "def"], 1):
        d["points"].append(dict(p, id="x" + str(i), group=g, source="NOAA-20"))
        await r.check_alerts(T + i * 60, True)
    assert r.dispatch.call_args_list.count(call("watch_support")) == 2


async def test_replaced_sensor():
    r = prepared()
    r.opt.update(phones=[], rooms=["sensor.a"])
    r.hass.states = {"sensor.a": reading(T, 50)}
    await r.check_alerts(T, True)
    backup = json.loads(json.dumps(r.store.async_save.call_args.args[0]))
    n = prepared()
    n.opt.update(phones=[], rooms=["sensor.b"])
    n.hass.async_add_executor_job = AsyncMock(side_effect=lambda fn, *a: fn(*a))
    n.store.async_load.return_value = backup
    await n.restore()
    n.hass.states = {"sensor.b": reading(T, 70)}
    await n.check_alerts(T + 60, True)
    b = n.data["book"]
    assert len(b["events"]) == 2
    assert b["events"][b["active"]["0"]]["name"] == "sensor.b"


@pytest.mark.parametrize("extended", [False, True])
async def test_complete_hours(extended):
    n = 90 if extended else 30
    r = prepared()
    await r.check_alerts(T, True)
    d = r.data
    d["extended"] = extended
    d["book"]["scores"] = {str(T - i * 3600): [1.0, 0, 2] for i in range(24 * n + 1)}
    journal(d, T + 3660)
    assert len(d["book"]["scores"]) == n * 24
