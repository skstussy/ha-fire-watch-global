"""Exercise the 1.3 visual automation transitions with local fixtures only."""

from unittest.mock import call
from zoneinfo import ZoneInfo

import pytest
from test_stable import T, item, prepared, reading
from test_watch_recovery import setup_watch

from custom_components.ha_fire_watch_global.evidence import review
from custom_components.ha_fire_watch_global.monitoring import snapshot
from custom_components.ha_fire_watch_global.perspective import accuracy
from custom_components.ha_fire_watch_global.review import household


def setup():
    r = prepared()
    r.opt.update(
        phones=[], station_speed="sensor.speed", station_from="sensor.from", outdoor="sensor.air"
    )
    r.hass.states = {
        "sensor.speed": reading(T, 14, "wind_speed", "km/h"),
        "sensor.from": reading(T, 0, "wind_direction", "°"),
        "sensor.air": reading(T, 9),
    }
    d = r.data
    d["Weather"] = [
        dict(d["Weather"][0], t=T + h * 3600, wind_direction_10m=90 if h >= 37 else 0)
        for h in range(48)
    ]
    d["health"]["Air"] = dict(d["health"]["Weather"])
    d["Air"] = [{"t": T + h * 3600, "pm2_5": h + 10} for h in range(48)]
    d["predictions"] = [{"t": T, "saved": T - 3600, "pm": 9, "wind": 0}]
    return r


async def test_two_days_and_wind():
    r = setup()
    d = r.data
    await r.check_alerts(T, True)
    s = d["review"]["screen"]
    assert len(s["hours"]) == 48 and s["windows"][0]["at"] == T + 47 * 3600
    assert d["insight13"]["quality"]["grade"] == 3
    d["Weather"][36]["wind_direction_10m"] = 90
    await r.check_alerts(T + 60, False)
    d["Weather"][0]["wind_direction_10m"] = 90
    r.hass.states["sensor.air"] = reading(T + 120, 25)
    await r.check_alerts(T + 120, False)
    await r.check_alerts(T + 180, False)
    for key in [
        "window_earlier",
        "wind_turns",
        "wind_disagreement",
        "quality_fell",
        "forecast_exceeded",
    ]:
        assert r.dispatch.call_args_list.count(call(key)) == 1, key
    r.hass.services.async_call.assert_not_called()


async def test_new_heat_is_not_a_wind_change():
    r = setup()
    await r.check_alerts(T, True)
    for p in r.data["points"]:
        p.update(received=T + 60)
    r.data["Weather"][0]["wind_direction_10m"] = 90
    await r.check_alerts(T + 60, True)
    assert call("wind_turns") not in r.dispatch.call_args_list


async def test_detector_and_shared():
    a, b = setup(), setup()
    b.client = a.client
    a.opt.update(alarms=["binary_sensor.hall"])
    a.hass.states["binary_sensor.hall"] = reading(T, "off", "smoke", None)
    for r in [a, b]:
        r.data["reports"] = [item()]
        await r.check_alerts(T, True)
    del a.hass.states["binary_sensor.hall"]
    await a.check_alerts(T + 60, False)
    a.dispatch.assert_any_call("shared_report")
    a.dispatch.assert_any_call("detector_gap")
    b.data["reports"][0]["out"] = True
    await b.check_alerts(T + 120, False)
    await a.check_alerts(T + 120, False)
    assert not a.data["insight13"]["shared"]
    a.hass.services.async_call.assert_not_called()


async def test_session_and_earliest():
    r = setup()
    r.opt.update(purifiers=["fan.room"], rooms=["sensor.pm", "sensor.den"])
    for t in [T - i * 86400 for i in range(5, 0, -1)] + list(range(T, T + 3901, 60)):
        dt = t - T
        r.hass.states.update(
            {
                "sensor.air": reading(t, 40 if dt >= 900 else 5),
                "sensor.pm": reading(t, 50 if dt >= 1800 else 5),
                "sensor.den": reading(t, 60 if dt >= 1800 else 4),
                "fan.room": reading(t, "on" if 120 <= dt < 360 else "off", "fan", None),
            }
        )
        await r.check_alerts(t, True)
    for k in ("fan_measured", "timed_entry", "rooms_unusual"):
        assert r.dispatch.call_args_list.count(call(k)) == 1, k
    assert r.data["insight13"]["rooms"][0]["lag"] == 900
    assert r.data["review"]["devices"][0]["summary"][0]["runtime"] == 240


def test_individual_schedule():
    r = setup_watch(2)
    r.data["watch"]["US:1"]["hours"] = 0
    assert review(r.data, r.opt, T)[1] == ["Incident 0"]
    r.data["watch"]["US:1"]["hours"] = 1
    assert review(r.data, r.opt, T)[1] == ["Incident 1"]


@pytest.mark.parametrize(
    "kind,unit,expected",
    [("aqi", None, 64), ("aqi", "AQI", 64), ("pm25", None, None), ("aqi", "ppm", None)],
)
def test_monitor_mapping(kind, unit, expected):
    assert (
        snapshot({"aqi": "sensor.a"}, {"sensor.a": reading(T, 64, kind, unit)}, T)[0]["value"]
        == expected
    )


def test_quarterly_soak():
    r = setup()
    d = r.data
    d.update(extended=True, room_quality=[{"status": "current", "key": "room", "value": 10}])
    z = ZoneInfo("Asia/Kathmandu")
    for h in range(91 * 24):
        t = T + 3600 * h
        d["room_quality"][0]["at"] = t
        metrics, _ = household(d, {"rooms": ["sensor.extra"]}, {}, t, z)
        d["book"].setdefault("scores", {})[str(t)] = [-3 if h % 2 else 3, 90, 1]
    assert len(d["book"]["profiles"]["0"]) == 2160
    assert metrics[0]["stats"][-1][1] == 10
    assert [a["n"] for a in accuracy(d, t)] == [168, 720, 2160]
    assert all(a["mae"] == 3 and a["bias"] == 0 for a in accuracy(d, t))


async def test_digest_journal_and_phone_limits():
    r = setup_watch(2)
    r.opt.update(remind=0, group_alerts=True)
    await r.check_alerts(T, True)
    for record in r.data["reports"]:
        record.update(status="Review", date=T + 60, seen=T + 60)
    await r.check_alerts(T + 60, True)
    results = {
        v["event"] for v in r.data["decisions"] if v["result"] == "Digest · Service accepted"
    }
    assert results == {"official · US:0", "official · US:1"}
    assert len(r.hass.services.async_call.call_args_list) == 1


async def test_no_new_events_after_restart_or_long_gap():
    r = setup()
    await r.check_alerts(T, True)
    r.hass.states["sensor.air"] = reading(T + 301, 55)
    await r.check_alerts(T + 301, True)
    assert call("forecast_exceeded") not in r.dispatch.call_args_list
    r.last_snapshot13 = {}
    r.data["health"]["Air"]["error"] = "offline"
    await r.check_alerts(T + 361, True)
    assert call("quality_fell") not in r.dispatch.call_args_list
    assert r.data["insight13"]["quality"]["grade"] == 0
    assert r.data["review"]["screen"]["windows"][0]["highest"] is None
    r.hass.services.async_call.assert_not_called()
