"""Regression scenarios for 1.2.1. All devices are synthetic."""

from unittest.mock import call
from zoneinfo import ZoneInfo

import pytest
from test_stable import T, prepared, reading
from test_watch_recovery import setup_watch

from custom_components.ha_fire_watch_global.runtime import validate_history


async def test_window_pulled_forward_once():
    r = prepared()
    for i, h in enumerate([None, 2, 1, 1]):
        for k, row in enumerate(r.data["Weather"]):
            row["wind_direction_10m"] = 90 if h == k else 0
        await r.check_alerts(T + i * 60, True)
    assert r.dispatch.call_args_list.count(call("approaching_window")) == 2


async def test_bridge_in_same_batch():
    r = prepared()
    p = r.data["points"][0]
    p.update(group="abc", t=T - 21600)
    await r.check_alerts(T, True)
    r.data["points"].extend([dict(p, t=T - 10800, id="b"), dict(p, t=T + 60, id="c")])
    await r.check_alerts(T + 60, True)
    assert call("group_return") not in r.dispatch.call_args_list


async def test_room_identity():
    r = prepared()
    r.opt.update(rooms=["sensor.a", "sensor.b"])
    for t in [T - i * 86400 for i in range(5, 0, -1)] + [T + 900 * i for i in range(4)]:
        r.hass.states = {"sensor.a": reading(t, 50 if t == T else 5), "sensor.b": reading(t, 6)}
        for a in r.hass.states.values():
            a.attributes["friendly_name"] = "Bedroom"
        await r.check_alerts(t, True)
    f = r.data["event_fields"]
    assert f["room_return"]["indices"] == [0]
    assert f["typical_indoor"]["rooms"] == ["Bedroom"]


async def test_digest_scope():
    r = setup_watch(2)
    r.opt.update(group_alerts=True, remind=0, dashboard_path="/lovelace/test")
    await r.check_alerts(T, True)
    for row in r.data["reports"]:
        row.update(status="Watch", seen=T + 60, date=T + 60)
    await r.check_alerts(T + 60, True)
    packet = r.hass.services.async_call.call_args.args[2]
    assert all("Incident " + str(i) in packet["message"] for i in range(2))
    assert {"group", "actions"}.isdisjoint(packet.get("data", {}))


async def test_duplicate_tick():
    r = prepared()
    for t in [T, T + 60, T + 60]:
        r.data["health"]["NOAA-20"]["error"] = "offline" if t == T else ""
        await r.check_alerts(t, True)
    assert call("essential_restored") not in r.dispatch.call_args_list
    await r.check_alerts(T + 120, True)
    r.dispatch.assert_any_call("essential_restored")


async def test_short_fan_session():
    r = prepared()
    r.opt.update(rooms=["sensor.a"], purifiers=["fan.a"])
    for i, v in enumerate(["off", "on", "off"]):
        t = T + 60 * i
        r.hass.states = {"sensor.a": reading(t, 30 - i * 10), "fan.a": reading(t, v, "fan", None)}
        await r.check_alerts(t, True)
    assert r.data["review"]["devices"][0]["periods"][0][2] == [[0, 30, 20, 10]]


async def test_kathmandu():
    r = prepared()
    r.opt.update(rooms=["sensor.a"])
    r.zone = ZoneInfo("Asia/Kathmandu")
    for offset in [0, 1200, 3600]:
        r.hass.states = {"sensor.a": reading(T + offset, 10)}
        await r.check_alerts(T + offset, True)
    assert [v[2] for v in r.data["book"]["profiles"]["0"]] == [13, 14]


@pytest.mark.parametrize(
    "doc", [{"book": {"tracks": {"abc": 0}}}, {"state": {"analysis12": {"rank": 1}}}]
)
def test_bad_storage(doc):
    with pytest.raises(TypeError):
        validate_history(doc)
