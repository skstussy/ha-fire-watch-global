"""Provider, playback and place-level control regression cases."""

import json
from datetime import UTC, datetime
from types import SimpleNamespace as NS

import pytest

from custom_components.ha_fire_watch_global import evidence as e
from custom_components.ha_fire_watch_global.monitoring import snapshot
from custom_components.ha_fire_watch_global.regional import routes

T = 1800000000
LOC = {"latitude": -30, "longitude": 115}
META = {"at": T, "stamp": T, "error": "", "interval": 3600}
RING = [[114, -31], [116, -31], [116, -29], [114, -29], [114, -31]]


def test_catalogue():
    event = {
        "id": "EONET_1",
        "categories": [{"id": "wildfires"}],
        "title": "Test fire",
        "geometry": [
            {
                "date": datetime.fromtimestamp(T, UTC).isoformat(),
                "type": "Point",
                "coordinates": [115, -30],
            }
        ],
        "sources": [{"id": "test"}],
    }
    sample = json.dumps(
        {
            "events": [
                event,
                dict(event, closed="yes"),
                dict(event, title="Prescribed fire"),
                dict(event, title="Test RX"),
                dict(event, id="malformed"),
            ]
        }
    )
    data = e.catalogue(sample, T)
    assert data["partial"] and len(data["rows"]) == 1
    assert e.locate({"location": LOC, "radius": 10}, "EONET", data)[0]["km"] == 0


def test_wa():
    xml = b"""<d:EDXLDistribution xmlns:d="urn:test"><alert xmlns="urn:alert"><status>Actual</status><scope>Public</scope><sent>2027-01-01T00:00:00Z</sent><msgType>Alert</msgType><info><event>Bushfire</event><web>https://emergency.wa.gov.au/warnings/aa</web><area><polygon>-31,114 -31,116 -29,116 -29,114 -31,114</polygon></area></info></alert></d:EDXLDistribution>"""
    sample = e.wa(xml, T)
    assert len(e.locate({"location": LOC, "radius": 1}, "WA", sample)) == 1
    assert not e.wa(xml.replace(b"Actual", b"Test"), T)
    assert not e.wa(xml.replace(b"Bushfire", b"Storm"), T)
    assert not e.wa(xml.replace(b"emergency.wa.gov.au", b"example.com"), T)
    with pytest.raises(ValueError):
        e.wa(b"<!DOCTYPE html>", T)


def test_scope():
    o = {"location": LOC, "radius": 40, "country": "AU"}
    assert routes(o, T) == {}
    assert set(routes({**o, "wa": True, "eonet": True}, T)) == {"WA", "EONET"}
    assert not routes({**o, "country": "CA", "wa": True}, T)


def test_frames():
    report = {"id": "x", "rings": [RING], "edge": 3}
    d = {"reports": [report], "retention": 1}
    d["frames"] = e.archive_edges(d, T)
    assert d["frames"][0]["shapes"]
    d["reports"] = [dict(report, missing=True)]
    d["frames"] = e.archive_edges(d, T + 3600)
    assert not d["frames"][-1]["shapes"] and d["frames"][0]["shapes"]
    d["reports"] = [dict(report, rings=[RING] * 500)]
    last = e.archive_edges(d, T + 100000)
    assert len(last) == 1 and last[0]["limited"] and not last[0]["shapes"]


def test_watch_ack_and_reminders():
    report = {
        "id": "x",
        "status": "A",
        "out": False,
        "name": "One",
        "edge": 4,
        "level": "Low",
        "agency": "BC",
        "missing": False,
    }
    d = {"reports": [report], "watch": {}, "health": {"BC": META}}
    e.change(d, "watch", "x", T)
    d["watch"]["x"]["at"] = T - 3610
    assert e.review(d, {"remind": 1}, T) == ([], ["One"])
    e.change(d, "ack", "x", T, e.revision(report))
    assert e.review(d, {}, T) == ([], [])
    report["missing"] = True
    report["status"] = "B"
    assert e.review(d, {}, T) == ([], [])
    report["missing"] = False
    assert e.review(d, {}, T) == (["One · B"], [])
    assert not d["watch"]["x"]["ack"]
    assert e.review(d, {}, T) == ([], [])
    e.change(d, "pause", "", T)
    assert d["paused"] == T + 3600
    e.change(d, "remove", "x", T)
    assert not d["watch"]
    with pytest.raises(ValueError):
        e.change(d, "watch", "missing", T)


def test_air_samples():
    log = [[T - i * 900, 5] for i in range(8, 3, -1)] + [[T - 1800, 40], [T - 900, 42], [T, 57]]
    t = e.air_trend(log, T, 35)
    assert t["rapid"] and t["sustained"] and t["baseline"] == 5
    assert not e.air_trend(log, T + 2000, 35)
    assert e.air_trend(log[:-2] + [[T + 100, 70]], T + 100, 35)["sustained"] is None
    obj = NS(
        state="20",
        attributes={"device_class": "pm25", "unit_of_measurement": "µg/m³"},
        last_reported=datetime.fromtimestamp(T, UTC),
    )
    assert snapshot({"outdoor": "sensor.a"}, {"sensor.a": obj}, T)[0]["value"] == 20
    obj.attributes["unit_of_measurement"] = "ppm"
    assert snapshot({"outdoor": "sensor.a"}, {"sensor.a": obj}, T)[0]["value"] is None


def test_upcoming_turn():
    d = {
        "health": {"Weather": META, "US": META},
        "Weather": [
            {"t": T + i * 3600, "wind_speed_10m": 10, "wind_direction_10m": angle}
            for i, angle in enumerate([350, 10, 180])
        ],
        "outlook": [{"aligned": x} for x in [False, False, True]],
        "edges": [{"id": "1", "feed": "US", "edge": 3}],
        "room": [],
    }
    assert e.future_turn(d, T)["t"] == T + 7200
    state = {}
    assert set(e.extra_events(d, T, {"extra": {"turn": None, "edges": {"1": 8}}}, state, {})) == {
        "forecast_turn",
        "perimeter_change",
    }
    assert not e.extra_events(d, T, state, {}, {})
    d["Weather"][1]["wind_speed_10m"] = 1
    assert not e.future_turn(d, T)
