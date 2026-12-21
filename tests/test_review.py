"""Synthetic multi-place, archive and transition scenarios for the 1.2 dashboard."""

import json
from datetime import datetime
from unittest.mock import call
from zoneinfo import ZoneInfo

import pytest
from test_stable import T, item, prepared, reading

from custom_components.ha_fire_watch_global import evidence
from custom_components.ha_fire_watch_global.alerts import deliver
from custom_components.ha_fire_watch_global.core import DAY
from custom_components.ha_fire_watch_global.review import exposure, history, typical


async def test_screening_and_missing_weather():
    r = prepared()
    r.opt.update(phones=[])
    d = r.data
    d["Weather"][1]["wind_direction_10m"] = 0
    await r.check_alerts(T, True)
    d["Weather"][1]["wind_direction_10m"] = 90
    await r.check_alerts(T + 60, False)
    r.dispatch.assert_any_call("approaching_window")
    d["Weather"][0]["wind_direction_10m"] = 90
    await r.check_alerts(T + 120, False)
    r.dispatch.assert_any_call("exposure_up")
    d["station"] = {"speed": 30, "from": 180}
    assert exposure(d, T + 120, d)["conflict"]
    d["Weather"][0]["wind_direction_10m"] = 0
    await r.check_alerts(T + 180, False)
    r.dispatch.assert_any_call("exposure_down")
    d["health"]["Weather"]["error"] = "offline"
    await r.check_alerts(T + 240, True)
    assert d["review"]["screen"]["rank"] is None
    assert r.dispatch.call_args_list.count(call("exposure_down")) == 1
    r.hass.services.async_call.assert_not_called()


async def test_recovery_needs_second_check():
    r = prepared()
    d = r.data
    d["health"]["NOAA-20"]["error"] = "missing"
    await r.check_alerts(T, True)
    d["health"]["NOAA-20"]["error"] = ""
    await r.check_alerts(T + 60, False)
    assert call("essential_restored") not in r.dispatch.call_args_list
    await r.check_alerts(T + 120, False)
    r.dispatch.assert_any_call("essential_restored")


async def test_room_quality_fan_history():
    r = prepared()
    r.opt.update(phones=[], purifiers=["fan.study"], indoor="sensor.pm")
    for i, (pm, v) in enumerate([(35, "off"), (40, "on"), (24, "on"), (12, "off"), (10, "off")]):
        t = T + i * 900
        if i:
            for tick in range(t - 840, t, 60):
                await r.check_alerts(tick, False)
        r.hass.states = {"fan.study": reading(t, v, "fan", None), "sensor.pm": reading(t, pm)}
        await r.check_alerts(t, True)
    assert r.data["review"]["devices"][0]["periods"][0][2] == [[0, 35, 32, 11]]
    r.hass.states["sensor.pm"] = reading(t + 60, 25, unit="x")
    await r.check_alerts(t + 60, False)
    r.dispatch.assert_any_call("monitor_unreliable")
    r.hass.services.async_call.assert_not_called()


async def test_multi_room_and_personal_recovery():
    r = prepared()
    r.opt.update(phones=[], outdoor="sensor.garden", rooms=["sensor.a", "sensor.b"])
    d = r.data
    d["Weather"][0]["wind_direction_10m"] = 90
    for i in range(5, 0, -1):
        t = T - i * DAY
        r.hass.states = {k: reading(t, 5) for k in ["sensor.garden", "sensor.a", "sensor.b"]}
        await r.check_alerts(t, True)
    for i in range(6):
        t = T + i * 900
        r.hass.states = {
            k: reading(t, 50 if i >= (1 if k == "sensor.garden" else 2) else 5)
            for k in ["sensor.garden", "sensor.a", "sensor.b"]
        }
        await r.check_alerts(t, True)
    r.dispatch.assert_any_call("paired_context")
    r.dispatch.assert_any_call("rooms_sustained")
    assert d["review"]["metrics"][1]["unusual"] is False
    r.hass.services.async_call.assert_not_called()


async def test_indoor_baseline_edge():
    r = prepared()
    r.opt.update(phones=[], rooms=["sensor.a"])
    for i in range(5, 0, -1):
        t = T - i * DAY
        r.hass.states = {"sensor.a": reading(t, 5)}
        await r.check_alerts(t, True)
    for i in range(4):
        t = T + i * 900
        r.hass.states = {"sensor.a": reading(t, 50 if i == 0 else 5)}
        await r.check_alerts(t, True)
        if i == 0:
            assert r.data["review"]["metrics"][0]["unusual"]
    r.dispatch.assert_any_call("typical_indoor")


async def test_reappearance_and_combined():
    r = prepared()
    r.opt.update(phones=[])
    d = r.data
    p = d["points"][0]
    p.update(group="abc", t=T - 21600)
    d["reports"] = [dict(item(edge=2), matches=["abc"])]
    evidence.change(d, "watch", "US:0", T)
    await r.check_alerts(T, True)
    d["points"].extend([dict(p, t=T + 60, id="b"), dict(p, t=T + 60, id="c", source="NOAA-20")])
    await r.check_alerts(T + 60, True)
    await r.check_alerts(T + 120, False)
    for k in ["watch_combined", "group_return"]:
        assert r.dispatch.call_args_list.count(call(k)) == 1
    assert d["book"]["tracks"]["abc"]["reports"] == ["US:0"]
    assert d["book"]["tracks"]["abc"]["first"] == T - 21600


@pytest.mark.parametrize(
    "zone", ["America/New_York", "Asia/Kathmandu", "Australia/Lord_Howe", "Pacific/Auckland"]
)
def test_baseline_dates(zone):
    z = ZoneInfo(zone)
    ts = int(datetime(2026, 11, 2, 1, tzinfo=z).timestamp())
    day = datetime.fromtimestamp(ts, z)
    samples = [[ts - i * DAY, i, 1, day.date().toordinal() - i, False] for i in range(1, 95)]
    samples.append([ts, 10000, 1, day.date().toordinal(), False])
    assert typical(samples, ts, z) == [[7, 4, 7], [30, 15.5, 30], [90, 45.5, 90]]


@pytest.mark.parametrize("group", [False, True])
async def test_grouping_and_physical_isolation(group):
    r = prepared()
    r.opt.update(group_alerts=group, agency_alerts=True)
    event = item()
    await deliver(r, "Update", ("one",), T, parts={"official": "Update"}, report=event)
    packet = r.hass.services.async_call.call_args.args[2]
    assert ("group" in packet.get("data", {})) == group
    await deliver(r, "Alarm", ("alarm",), T, alarm=True)
    assert "group" not in r.hass.services.async_call.call_args.args[2].get("data", {})
    assert "mobile_app" not in json.dumps(r.data["decisions"])


async def test_large_tracking_is_bounded():
    r = prepared()
    r.opt.update(phones=[])
    await r.check_alerts(T, True)
    d = r.data
    d["points"] = [dict(d["points"][0], group=str(i), id=str(i)) for i in range(1500)]
    for _ in range(4):
        history(d, T, d)
        assert len(d["book"]["tracks"]) == 300
