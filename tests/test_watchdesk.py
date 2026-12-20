"""Regression cases for the 0.4 dashboard and automation boundaries."""

import json
from datetime import UTC, datetime
from types import SimpleNamespace as NS
from unittest.mock import AsyncMock, Mock

import pytest

from custom_components.ha_fire_watch_global.alerts import deliver
from custom_components.ha_fire_watch_global.intelligence import outlook
from custom_components.ha_fire_watch_global.regional import parse_incidents, regional, routes
from custom_components.ha_fire_watch_global.watchdesk import (
    comparisons,
    events,
    perimeter,
    timeline,
    warnings,
)

T = 1800000000
LOC = {"latitude": -24, "longitude": 149}


def test_nearest_segment():
    assert perimeter(0, 0, []) is None
    assert perimeter(0, 180, [[[179, 1], [-179, 1], [-179, 3]]]) == pytest.approx(111.2, abs=0.1)
    assert perimeter(0, 0, [[[0, 0], [0, 0], [0, 1]]]) == 0


def test_incident_history():
    old = {}
    for n in range(30):
        old["history"] = timeline(old, str(n), "", n)
    assert len(old["history"]) == 16 and old["history"][0][0] == 0
    assert timeline(old, "29", "", 42) == old["history"]


def test_edge_in_radius():
    item = {
        "point": [149.6, -24],
        "id": "BC:1",
        "status": "active",
        "out": False,
        "level": "a",
        "rings": [[[149, -24.01], [149.2, -24.01], [149, -24.04]]],
    }
    data = {"location": LOC, "radius": 10}
    regional(data, {}, {"BC": {"rows": [item]}}, T)
    assert data["reports"][0]["edge"] < 2 < data["reports"][0]["km"]


def iso(t):
    return datetime.fromtimestamp(t, UTC).isoformat()


@pytest.mark.parametrize(
    "level,title,n",
    [
        ("Information", "Information - test", 1),
        ("Advice", "Smoke", 0),
        ("Information", "Permitted burn", 0),
    ],
)
def test_qld(level, title, n):
    props = {
        "GroupedType": "FIRE VEGETATION",
        "WarningLevel": level,
        "EventType": "Fire",
        "UniqueID": "QF1",
        "WarningTitle": title,
        "ItemDateTimeLocal_ISO": iso(T),
        "ItemExpiryDateTimeLocal_ISO": iso(T + 60),
    }
    p = parse_incidents(
        json.dumps(
            {
                "type": "FeatureCollection",
                "features": [
                    {"properties": props, "geometry": {"type": "Point", "coordinates": [149, -24]}}
                ],
            }
        ),
        "QLD",
    )
    data = {"location": LOC, "radius": 20, "country": "AU", "authorities": True}
    assert "QLD" in routes(data, T)
    regional(data, {}, {"QLD": p}, T)
    assert len(data["reports"]) == n
    regional(data, {}, {"QLD": p}, T + 61)
    assert not data["reports"]


def test_warning():
    p = {
        "event": "Red Flag Warning",
        "effective": iso(T),
        "expires": iso(T + 100),
        "status": "Actual",
    }
    frame = {"type": "FeatureCollection", "features": [{"properties": p}]}
    assert len(warnings(frame, T)) == 1 and not warnings(frame, T + 100)
    p["status"] = "Test"
    assert not warnings(frame, T)
    d = {"country": "US", "location": {"latitude": 35, "longitude": -111}, "radius": 20}
    assert not routes(d, T)
    assert set(routes({**d, "nws": True}, T)) == {"NWS"}


def scene():
    return {
        "location": LOC,
        "limited": False,
        "wind_min": 5,
        "models": True,
        "health": {
            key: {"at": T, "stamp": T, "interval": 3600, "error": ""}
            for key in ("Weather", "Air", "US", "MODIS", "NOAA-20", "NOAA-21")
        },
        "Weather": [
            {"t": T + n * 3600, "wind_speed_10m": 12, "wind_direction_10m": 180 if n else 0}
            for n in range(48)
        ],
        "Air": [{"t": T + n * 3600, "pm2_5": n} for n in range(48)],
        "points": [
            {
                "id": str(i),
                "group": str(i // 2),
                "t": T,
                "km": 1 + i,
                "lat": -24,
                "lon": 149 + i * 0.01,
                "deg": 0,
                "source": "MODIS",
            }
            for i in range(10)
        ],
    }


def test_groups_and_extended_forecast():
    d = scene()
    assert [v[0]["km"] for v in comparisons(d, T).values()] == [1, 3, 5]
    assert outlook(d, T)[47]["pm"] == 47
    d["health"]["MODIS"]["error"] = "missing"
    assert not comparisons(d, T)


def test_visual_edges():
    state = {}
    d = scene()
    opt = {"alarms": ["binary_sensor.test"]}
    states = {
        "binary_sensor.test": NS(
            state="off",
            attributes={"device_class": "gas"},
            last_reported=datetime.fromtimestamp(T, UTC),
        )
    }
    d["room"] = [{"key": "indoor", "value": 7}]
    assert not events(d, opt, T, {}, state, states)
    d["health"]["MODIS"]["error"] = "missing"
    d["reports"] = [{"edge": 2, "agency": "US", "out": False, "missing": False}]
    d["room"][0]["value"] = 45
    next_state = {}
    assert set(events(d, opt, T + 3600, state, next_state, {})) == {
        "edge_near",
        "reversal",
        "coverage",
        "detector_lost",
        "room_rise",
    }
    assert not events(d, opt, T + 3601, next_state, {}, {})


async def test_destinations():
    a, b = "mobile_app_a", "mobile_app_b"
    opt = {
        "phones": [a, b],
        "name": "Test",
        "exclude_advisory": [a],
        "exclude_official": [b],
        "exclude_alarm": [b],
        "standard_only": [a],
        "sound": True,
    }
    call = AsyncMock()
    rt = NS(opt=opt, client=Mock(), hass=NS(services=NS(async_call=call)), data={})
    await deliver(rt, "all", "messages", T, parts={"official": "agency", "advisory": "heat"})
    sent = {c.args[1]: c.args[2] for c in call.await_args_list}
    assert sent[a]["message"] == "agency" and "data" not in sent[a]
    assert sent[b]["message"] == "heat" and "data" in sent[b]
    call.reset_mock()
    await deliver(rt, "sensor", "alarm", T, True)
    assert call.await_count == 1 and call.await_args.args[1] == a


def frame():
    d = scene()
    d.update(radius=90, reports=[], baselines=["US"])
    d["health"]["US boundary"] = d["health"]["US"]
    return d


def update(d, rows, polys=None, partial=False):
    p = {"US": {"rows": rows, "partial": partial}}
    if polys is not None:
        p["US boundary"] = {"rows": polys, "partial": partial}
    return regional(d, {r["id"]: r for r in d["reports"]}, p, T)


def point(n=0):
    return {
        "point": [149.1, -24],
        "id": f"US:{n}",
        "agency": "US",
        "status": "Active",
        "out": False,
        "level": "",
        "rings": [],
        "date": T,
    }


def outline():
    return {"id": "US:101", "rings": [[[149, -24.01], [149.2, -24.01], [149, -24.04]]]}


def test_overflow_edge():
    d = frame()
    prev = {}
    update(d, [], [])
    events(d, {}, T, {}, prev, {})
    update(d, [point(i) for i in range(102)], [outline()])
    assert len(d["reports"]) == 100
    assert "edge_near" in events(d, {}, T, prev, {}, {})


def test_unmatched():
    d = frame()
    update(d, [], [outline()])
    assert not d["reports"] and d["unlinked"][0]["edge"] < 2


def test_edge_rearm():
    d = frame()
    prev = {}

    def check(rows, partial=False):
        update(d, [], rows, partial)
        return events(d, {}, T, prev, prev, {})

    assert not check([])
    assert check([outline()]) == ["edge_near"]
    assert not check([], True)
    assert not check([outline()])
    assert not check([])
    assert check([outline()]) == ["edge_near"]


def test_status_regression():
    d = frame()
    update(d, [point()])
    assert not update(d, [dict(point(), date=T - 1, status="Old")])
    assert d["reports"][0]["status"] == "Active" and d["reports"][0]["missing"]


async def test_independent_places():
    call = AsyncMock()
    rt = NS(
        opt={"name": "place", "phones": ["mobile_app_demo"]},
        client=Mock(),
        hass=NS(services=NS(async_call=call)),
        data={},
    )
    for place in ["a", "a", "b"]:
        rt.place_id = place
        await deliver(rt, "test", ("heat", "same"), T)
    assert call.await_count == 2


def test_recent_sample():
    from custom_components.ha_fire_watch_global.monitoring import indoor_log

    assert indoor_log(
        {"indoor_log": [[T, 1]]}, [{"t": T + 60, "key": "indoor", "value": 45}], T + 60
    ) == [[T + 60, 45]]


def test_sparse_hours():
    from custom_components.ha_fire_watch_global.providers import extended

    h = {"time": [T + 3600 * i for i in range(51)], "pm2_5": [10] * 51, "pm10": [12] * 51}
    h["pm2_5"][28] = None
    hours = extended({"hourly": h}, "Air", T, 51)
    assert len(hours) == 50 and hours[28]["t"] == T + 29 * 3600
