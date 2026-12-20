"""Regression cases for the six v0.9.1 fixes using fake HA services."""

import json
from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import AsyncMock, call

import pytest
from test_patch71 import T, item, prepared

from custom_components.ha_fire_watch_global.readiness import replay, room_stats


async def test_deferred_inward():
    rt = prepared()
    rt.opt.update(closer_only=rt.opt["phones"], notify_inner=True)
    d = rt.data
    d["reports"] = [dict(item(), km=30)]
    await rt.check_alerts(T, True)
    rt.store.async_save.side_effect = [OSError(), None, None]
    d["reports"][0]["km"] = 2
    await rt.check_alerts(T + 60, True)
    rt.hass.services.async_call.assert_not_called()
    await rt.check_alerts(T + 120, False)
    rt.hass.services.async_call.assert_awaited_once()
    assert replay(d["route_log"], rt.opt, {}, UTC, rt.device_numbers)[0]["reason"] == "Would advise"
    assert not rt.data["storage_error"]


async def test_mute_separates_map_and_trigger():
    rt = prepared()
    d = rt.data
    rt.opt.update(muted=["10.01,100.02"])
    d["points"][0].update(group="A", lat=10.01, lon=100.02)
    await rt.check_alerts(T, True)
    d["points"].append(dict(d["points"][0], source="NOAA-20", id="b"))
    await rt.check_alerts(T + 60, True)
    assert d["brief"]["multiple"] == 1
    assert call("multi_satellite") not in rt.dispatch.call_args_list
    rt.hass.services.async_call.assert_not_called()


def test_hour_is_not_a_sample():
    rows = [[T - i * 86400 + j * 3600, 5 + 15 * j] for i in [3, 2, 1] for j in [0, 1]]
    rows += [[T + 300, 45], [T + 1200, 18], [T + 2100, 18], [T + 3000, 18]]
    for t in [3500, 3600]:
        assert not room_stats(rows, 18, T + t, UTC, 35)["returned"]


def set_room(rt, t, value):
    rt.opt["rooms"] = ["sensor.bedroom"]
    rt.hass.states = (
        {
            "sensor.bedroom": SimpleNamespace(
                state=str(value),
                last_reported=datetime.fromtimestamp(t, UTC),
                attributes={"device_class": "pm25", "unit_of_measurement": "µg/m³"},
            )
        }
        if value is not None
        else {}
    )


async def test_reconnect_same_episode():
    rt = prepared()
    rt.data["room_samples"]["sensor.bedroom"] = [[T - i * 86400, 5] for i in [3, 2, 1]] + [
        [T + 300, 45],
        [T + 1200, 6],
        [T + 2100, 5],
    ]
    for step, v in [(2500, 5), (3000, 6), (3050, None), (3100, 6), (3150, 7)]:
        set_room(rt, T + step, v)
        await rt.check_alerts(T + step, True)
    assert rt.dispatch.call_args_list.count(call("air_return")) == 1


async def restart(rt):
    other = prepared()
    other.opt.update(rt.opt)
    other.hass.async_add_executor_job = AsyncMock(side_effect=lambda fn, *args: fn(*args))
    other.store.async_load.return_value = rt.snapshot
    await other.restore()
    return other


def capture(rt):
    async def write(doc):
        rt.snapshot = json.loads(json.dumps(doc))

    rt.store.async_save.side_effect = write


async def test_room_saved_between_refreshes():
    rt = prepared()
    capture(rt)
    set_room(rt, T, 5)
    await rt.check_alerts(T, True)
    set_room(rt, T + 1000, 9)
    await rt.check_alerts(T + 1000, False)
    other = await restart(rt)
    assert other.data["room_samples"]["sensor.bedroom"] == [[T, 5], [T + 1000, 9]]


@pytest.mark.parametrize("failed", [False, True])
async def test_outcome_saved(failed):
    rt = prepared()
    capture(rt)
    await rt.check_alerts(T, True)
    if failed:
        rt.hass.services.async_call.side_effect = RuntimeError()
    rt.data["points"].append(dict(rt.data["points"][0], id="b", t=T + 60))
    await rt.check_alerts(T + 60, True)
    other = await restart(rt)
    assert other.data["device_health"]["1"]["failed" if failed else "accepted"] == 1
