"""Regression cases from the v1.7.0 review. No real devices or services."""

from types import SimpleNamespace

import pytest
from test_lens import T, heat, lens, sample, setup

from custom_components.ha_fire_watch_global import pulse


async def prepared():
    r = setup()
    await r.check_alerts(T, True)
    d = r.data
    d["Weather"] = [sample(T + i * 3600) for i in range(6)]
    return r, d


async def test_late_and_provisional():
    r, d = await prepared()
    d["points"] = [dict(heat(1), group="frozen")]
    d["room_quality"] = [{"key": "outdoor", "at": T, "status": "current", "value": 4}]
    pulse.evaluate(r, T, d)
    h = d["book"]["review17"]
    end = h["pending"][1]
    d["lens"]["full"] = False
    d["health"]["Weather"]["error"] = "Timeout"
    pulse.evaluate(r, end - 80, d)
    d["room_quality"][0].update(value=20, at=end)
    assert "window_rise" in pulse.evaluate(r, end + 5, d)
    event = d["event_fields"]["window_rise"]
    assert event["previous"] == 4 and event["provisional"] and event["sample_at"] == end
    assert event["frozen"]["origin"] == "frozen" and "Wind" in event["gaps"]
    assert "window_rise" not in pulse.evaluate(r, end + 10, d)
    assert len(h["checks"]) == 1 and "pending" not in h


async def test_lead_overflow():
    r, d = await prepared()
    d["points"] = [dict(heat(1), group=f"g{i:02d}") for i in range(12)]
    pulse.evaluate(r, T, d)
    d["points"].append(dict(heat(1), group="g12"))
    assert "source_near" in pulse.evaluate(r, T + 60, d)
    f = d["event_fields"]["source_near"]
    assert "g12" in f["current"] and f["added"] == ["g12"]
    assert (f["total"], f["omitted"]) == (13, 1)


@pytest.mark.parametrize("status", ["current", "missing"])
async def test_room_continuity(status):
    r, d = await prepared()
    d["lens"]["rooms"] = [{"index": 0, "stats": [[10, 6]]}]
    d["room_quality"] = [{"key": "room", "value": 6, "at": T, "status": status}]
    d["evolution"]["bad"] = ["fan 2"]
    pulse.evaluate(r, T, d)
    d["room_quality"][0].update(value=30, at=T + 60, status="current")
    assert ("room_above" in pulse.evaluate(r, T + 60, d)) == (status == "current")


async def test_satellite_only():
    r, d = await prepared()
    d["health"].pop("Weather")
    d.update(Weather=[], models=False, points=[])
    pulse.evaluate(r, T, d)
    d["points"] = [heat()]
    assert "assessment_up" in pulse.evaluate(r, T + 60, d)
    assert d["pulse"]["wind_status"] == "disabled"
    d.update(models=True, points=[])
    assert "assessment_down" not in pulse.evaluate(r, T + 120, d)
    assert d["pulse"]["wind_status"] == "unconfigured"


def test_measurement_hour():
    h = {}
    v = {"channel": "pm25", "value": 5, "quality": "Reporting", "at": T - 5, "unit": "µg/m³"}
    d = {"evolution": {"channels": [{"slot": 1, "values": [v]}]}, "studio": {"bad": []}}
    for now, count in [(T - 5, 1), (T + 5, 1), (T + 167 * 3600, 0)]:
        assert pulse.channels(d, h, now)[0][0]["hours"] == count


@pytest.mark.parametrize("gap", ["unknown", "off", "restored", "unavailable"])
def test_interrupted_speed(gap):
    h = {}
    fan = SimpleNamespace(state="on", attributes={"percentage": 30})
    d = {"evolution": {"sessions": [{"start": T, "end": T + 180, "fan": 0, "index": 0, "pct": 15}]}}
    for i, s in enumerate(["on", gap, "on", "on"]):
        fan.state = s if s != "restored" else "on"
        fan.attributes["restored"] = s == "restored"
        out = pulse.lab(d, h, {"fan": fan}, {"purifiers": ["fan"]}, T + 60 * i)
    assert out[0][2] == 0 and h["speed"]["0"][-1][0] == T + 120


async def test_source_identity():
    r, d = await prepared()
    d["angle"] = 60
    pts = [dict(heat(k), group="A", deg=58) for k in [11.04, 11.01]] + [dict(heat(12), group="B")]
    assert pulse.paths(d, pts, T) == pulse.paths(d, pts[::-1], T)
    assert lens.arrival(d, pts, T, True)["origin"] == "A"
    d.update(
        points=pts, room_quality=[{"key": "outdoor", "status": "current", "value": 4, "at": T}]
    )
    pulse.evaluate(r, T, d)
    assert d["pulse"]["score"]["source"]["origin"] == "B"
