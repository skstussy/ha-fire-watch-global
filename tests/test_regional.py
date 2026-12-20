"""All regional fixtures are synthetic. No phone or public API calls."""

import json
import struct
from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, patch

import pytest

from custom_components.ha_fire_watch_global import alerts as a
from custom_components.ha_fire_watch_global import monitoring as m
from custom_components.ha_fire_watch_global import regional as r

T = 1800000000
LOC = {"latitude": 50, "longitude": -120}


def packet(attrs, kind="Point", coords=None):
    return json.dumps(
        {
            "type": "FeatureCollection",
            "features": [
                {
                    "geometry": {"type": kind, "coordinates": coords or [-120, 50]},
                    "properties": attrs,
                }
            ],
        }
    ).encode()


def bc(state):
    return r.parse_incidents(
        packet(
            {
                "FIRE_NUMBER": "123",
                "FIRE_YEAR": 2026,
                "FIRE_STATUS": state,
                "IGNITION_DATE": "2026-09-05Z",
            }
        ),
        "BC",
    )


@pytest.mark.parametrize(
    "country,y,x,expected",
    [
        ("AU", -34, 151, "NSW"),
        ("US", 34, -118, "US"),
        ("CA", 51, -115, "BC"),
        ("ZA", -34, 18, None),
        ("AU", -32, 115, None),
    ],
)
def test_region(country, y, x, expected):
    o = {"country": country, "location": {"latitude": y, "longitude": x}, "radius": 60}
    assert not r.routes(o, T)
    endpoints = r.routes({**o, "authorities": True}, T)
    assert (expected in endpoints) if expected else not endpoints


def test_nsw_filters():
    item = {
        "title": "Sample",
        "guid": "test/123",
        "category": "Advice",
        "description": "STATUS: Under control <br />TYPE: Bush Fire <br />FIRE: Yes <br />UPDATED: 20 Dec 2026 15:35",
    }
    report = r.parse_incidents(packet(item), "NSW")["rows"][0]
    assert not report["out"] and report["date"] == int(
        datetime(2026, 12, 20, 4, 35, tzinfo=UTC).timestamp()
    )
    item["description"] = item["description"].replace("Bush Fire", "Burn off")
    assert not r.parse_incidents(packet(item), "NSW")["rows"]


def test_no_auto_resolution():
    d = {"location": LOC, "radius": 50, "reports": []}

    def apply(feeds):
        return r.regional(d, {item["id"]: item for item in d["reports"]}, feeds, T)

    assert not apply({"BC": bc("Being Held")})
    assert not apply({})
    assert d["reports"][0]["missing"] and not d["reports"][0]["out"]
    assert apply({"BC": bc("Under Control")}) == {"revised"}
    assert apply({"BC": bc("Out")}) == {"resolved"}
    assert not apply({"BC": bc("Out")})


def test_us_boundaries():
    raw = packet(
        {
            "IrwinID": "Test",
            "IncidentTypeCategory": "WF",
            "IncidentName": "Example",
            "PercentContained": 100,
            "ModifiedOnDateTime_dt": T * 1000,
        }
    )
    rows = r.parse_incidents(raw, "US")
    poly = r.parse_incidents(
        packet(
            {"poly_IRWINID": "TEST"}, "Polygon", [[[-120, 50], [-120, 51], [-121, 51], [-120, 50]]]
        ),
        "US boundary",
    )
    d = {
        "location": LOC,
        "radius": 50,
        "baselines": ["US"],
        "points": [{"group": "g", "lat": 50, "lon": -120, "t": T, "source": "MODIS"}],
        "health": {"MODIS": {"at": T, "interval": 3600, "stamp": T, "error": ""}},
    }
    assert r.regional(d, {}, {"US": rows, "US boundary": poly}, T) == {"official"}
    r.associate(d, T)
    report = d["reports"][0]
    assert report["rings"] and not report["out"] and report["matches"] == ["g"]
    d["health"]["MODIS"]["error"] = "failed"
    r.associate(d, T)
    assert report["matches"] == []


@pytest.mark.parametrize(
    "malformed",
    [b"{}", b"<html>Server error</html>", packet({"FIRE_YEAR": 2026}, "Point", [601, 400])],
)
def test_validation(malformed):
    with pytest.raises(ValueError):
        r.parse_incidents(malformed, "BC")


def test_overhead():
    smoke = b"<kml><Placemark><description>End Time: 2026352 2000UTC Density: Light</description><outerBoundaryIs><coordinates>0,1 2,3 4,5</coordinates></outerBoundaryIs></Placemark></kml>"
    assert r.parse_hms(smoke)[0]["density"] == "Light"
    with pytest.raises(ValueError):
        r.parse_hms(b"<!DOCTYPE kml>" + smoke)


def test_wind():
    rows = [{"t": i, "aligned": i in (0, 3600, 10800)} for i in range(0, 14400, 3600)]
    assert m.windows(rows) == [{"start": 0, "end": 7200}, {"start": 10800, "end": 14400}]
    h = {"at": T, "stamp": T, "interval": 3600, "error": ""}
    d = {
        "points": [
            {"source": "MODIS", "lat": 50, "lon": -120.1, "km": 10, "id": "x", "deg": 0, "t": T}
        ],
        "health": {"MODIS": h, "Route": dict(h)},
        "wind_min": 5,
        "angle": 30,
        "location": LOC,
        "models": True,
    }
    p, url = m.pathway(d, T)
    assert "120.05" in url
    series = m.path_hours(
        [
            {
                "hourly": {
                    "time": [T + i * 3600 for i in range(27)],
                    "wind_speed_10m": [10] * 27,
                    "wind_direction_10m": [a] * 27,
                }
            }
            for a in [350, 45, 10]
        ],
        T,
    )
    d["path"] = {**p, "series": series}
    assert m.route_view(d, T)["agree"] == 2
    d["health"]["Route"]["error"] = "timeout"
    assert m.route_view(d, T) is None


def test_repeat_summary():
    d = {"health": {}, "limited": False}
    points = [{"t": T - i * r.DAY, "lat": 51, "lon": 1} for i in [0, 1, 2, 31]]
    d["days"] = m.context(d, points, T)
    d["days"] = m.context(d, points, T)
    profile = m.profile(d)
    assert len(profile["days"]) == 3 and max(profile["repeat"].values()) == 3
    assert sum(x["count"] for x in profile["days"]) == 3


def test_indoor():
    obj = SimpleNamespace(
        state="7",
        attributes={"device_class": "pm25", "unit_of_measurement": "µg/m³"},
        last_reported=datetime.fromtimestamp(T, UTC),
    )
    values = m.snapshot(
        {"indoor": "sensor.indoor", "co": "sensor.indoor"}, {"sensor.indoor": obj}, T
    )
    assert values[0]["value"] == 7 and values[1]["value"] is None
    assert (
        m.snapshot({"indoor": "sensor.indoor"}, {"sensor.indoor": obj}, T + 1801)[0]["value"]
        is None
    )
    assert m.indoor_log({}, values, T) == [[T, 7]]


def test_sound():
    wav = Path("custom_components/ha_fire_watch_global/www/FireWatch.wav").read_bytes()
    assert wav[:4] == b"RIFF" and struct.unpack_from("<HHI", wav, 20) == (3, 1, 48000)
    assert struct.unpack_from("<H", wav, 34) == (32,)
    opt = {"name": "place", "ios": ["a"], "android": ["b"], "custom_sound": True}
    assert "data" not in a.payload(opt, "a", "test")
    assert a.payload(opt, "a", "test", True)["data"]["push"]["sound"]["critical"] == 1
    assert a.payload(opt, "b", "test", True)["data"]["channel"] == "alarm_stream"


async def test_alarm_dedup():
    h = Mock()
    h.services.async_call = AsyncMock()
    rt = SimpleNamespace(
        client=Mock(),
        hass=h,
        opt={
            "phones": ["mobile_app_fake"],
            "alarms": ["binary_sensor.fake"],
            "name": "Test",
            "quiet_start": 0,
            "quiet_end": 0,
        },
        zone=UTC,
        listeners=[],
        data={},
    )
    after = SimpleNamespace(
        state="on",
        last_updated=datetime.fromtimestamp(T, UTC),
        entity_id="binary_sensor.fake",
        attributes={"device_class": "smoke"},
    )
    event = SimpleNamespace(data={"new_state": after, "old_state": SimpleNamespace(state="off")})
    with patch("custom_components.ha_fire_watch_global.alerts.time", return_value=T):
        await a.detector(rt, event)
        h.services.async_call.assert_not_called()
        rt.opt["alarm_notify"] = True
        await a.detector(rt, event)
        await a.detector(rt, event)
        event.data["old_state"] = None
        await a.detector(rt, event)
        h.services.async_call.assert_awaited_once()


async def test_same_second_detector():
    after = SimpleNamespace(
        state="on",
        last_updated=datetime.fromtimestamp(T + 0.65, UTC),
        entity_id="binary_sensor.smoke",
        attributes={"device_class": "smoke"},
    )
    rt = SimpleNamespace(
        opt={"alarms": [after.entity_id], "alarm_notify": True, "quiet_start": 0, "quiet_end": 0},
        zone=UTC,
        data={},
        listeners=[],
    )
    event = SimpleNamespace(data={"old_state": SimpleNamespace(state="off"), "new_state": after})
    with (
        patch.object(a, "time", side_effect=[T + 0.68, T + 0.4, T + 61]),
        patch.object(a, "deliver", new_callable=AsyncMock) as send,
    ):
        await a.detector(rt, event)
        send.assert_awaited_once()
        await a.detector(rt, event)
        await a.detector(rt, event)
        send.assert_awaited_once()


async def test_independent_phones():
    import asyncio

    second = asyncio.Event()

    async def call(_, name, *args, **kwargs):
        if name == "mobile_app_slow":
            await asyncio.wait_for(second.wait(), 1)
        else:
            second.set()

    rt = SimpleNamespace(
        hass=SimpleNamespace(services=SimpleNamespace(async_call=call)),
        client=Mock(),
        data={},
        opt={"name": "Test", "phones": ["mobile_app_slow", "mobile_app_next"]},
    )
    await a.deliver(rt, "test", "test", T)
    assert rt.data["delivery"] == "Service called" and len(rt.data["journal"]) == 2


@pytest.mark.parametrize("count,partial", [(1, True), (101, False)])
def test_incident_ledger(count, partial):
    d = {"location": LOC, "radius": 90, "baselines": ["BC"]}
    row = bc("Being Held")["rows"][0]
    feed = {
        "BC": {"rows": [dict(row, id=f"BC:{i}") for i in range(count)]},
        "BC boundary": {"rows": [], "partial": partial},
    }
    assert r.regional(d, {}, feed, T) == {"official"}
    assert d["reports_limited"]
    previous = {v["id"]: v for v in d["reports"]}
    assert not r.regional(d, previous, feed, T + 60)
    feed["BC"]["rows"].append(dict(row, id="BC:extra"))
    assert r.regional(d, previous, feed, T + 90) == {"official"}


def test_coverage_summary():
    d = {
        "days": [],
        "health": {
            key: {"at": T, "stamp": T, "interval": 3600, "error": ""}
            for key in ("MODIS", "NOAA-20", "NOAA-21")
        },
        "limited": False,
    }
    d["days"] = m.context(d, [{"t": T - r.DAY, "lat": 1, "lon": 1}], T)
    assert all(row["partial"] for row in m.profile(d)["days"])
    d["days"][0]["hours"] = list(range(24))
    assert not m.profile(d)["days"][0]["partial"]


def test_match_expiry():
    report = {"point": [-120, 50], "missing": False, "out": False, "seen": T}
    d = {
        "reports": [report],
        "health": {"MODIS": {"at": T, "stamp": T, "error": "", "interval": 3600}},
        "points": [{"t": T - r.DAY + 20, "lat": 50, "lon": -120, "source": "MODIS", "group": "a"}],
    }
    r.associate(d, T)
    assert report["match_until"] == {"a": T + 20}
