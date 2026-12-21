"""Local fixtures only. No live locations, devices or external requests."""

from datetime import UTC
from unittest.mock import call
from zoneinfo import ZoneInfo

import pytest
from test_perspective import T, item, reading, setup
from test_watch_recovery import setup_watch

from custom_components.ha_fire_watch_global import evidence
from custom_components.ha_fire_watch_global import field as f
from custom_components.ha_fire_watch_global.alerts import deliver

ZONE = [[99.9, 9.9], [100.1, 9.9], [100.1, 10.1], [99.9, 10.1]]
LOCATION = {"latitude": 10, "longitude": 100}


@pytest.mark.parametrize(
    "ring",
    [
        [],
        [[0]],
        ZONE[:2],
        ZONE + ZONE[:1],
        ZONE * 17,
        [ZONE[i] for i in (0, 2, 1, 3)],
        [[100, 10], [100, 10.2], [100, 10.1]],
        [[200, 10], *ZONE[1:]],
        [[100, 96], *ZONE[1:]],
        [[float("nan"), 10], *ZONE[1:]],
        [[100, 10, 1], *ZONE[1:]],
        [[101, 10], *ZONE[1:]],
    ],
)
def test_invalid_polygon(ring):
    with pytest.raises(ValueError):
        f.valid_zone(ring, LOCATION, 50)


@pytest.mark.parametrize(
    "x,y,inside",
    [
        (100, 10, True),
        (99.95, 10, True),
        (99.8, 10, False),
        (100, 10.11, False),
        (100, 9.89, False),
        (100.01, 9.91, True),
    ],
)
def test_zones_and_exclusions(x, y, inside):
    ring = f.valid_zone(ZONE, LOCATION, 50)
    zones = {"one": {"ring": ring, "limit": 1}, "two": {"ring": ring, "limit": 3}}
    p = [{"id": "a", "lat": y, "lon": x, "t": T}]
    assert f.polygon_counts(zones, p, T) == {"one": ["a"] * inside, "two": ["a"] * inside}
    zones["mask"] = {"ring": ring, "limit": 0}
    assert not f.polygon_counts(zones, p, T)["one"]


def test_dateline():
    ring = [[179.9, -0.1], [-179.9, -0.1], [-179.9, 0.1], [179.9, 0.1]]
    f.valid_zone(ring, {"longitude": 179.99, "latitude": 0}, 30)
    assert f.polygon_counts(
        {"date": {"ring": ring, "limit": 1}}, [{"id": "a", "lat": 0, "lon": -179.99, "t": T}], T
    )["date"] == ["a"]


async def test_zone_entry_and_reconnect():
    r = setup()
    await r.check_alerts(T, True)
    d = r.data
    d["points"][0].update(lat=10, lon=100)
    f.edit_field(d, {"uid": "Home", "vertices": ZONE, "action": "polygon", "delay": 2}, T)
    await r.check_alerts(T + 60, False)
    d["points"].append(dict(d["points"][0], id="new", t=T + 120))
    await r.check_alerts(T + 120, False)
    assert r.dispatch.call_args_list.count(call("polygon_entry")) == 1
    d["limited"] = True
    await r.check_alerts(T + 180, False)
    d["limited"] = False
    await r.check_alerts(T + 240, False)
    assert r.dispatch.call_args_list.count(call("polygon_entry")) == 1
    f.edit_field(d, {"uid": "Home", "action": "remove_polygon"}, T + 240)
    assert not d["book"]["field"]["zones"]


@pytest.mark.parametrize(
    "name,n", [("", 1), ("a" * 61, 1), ("ok", -1), ("ok", 101), ("no", None), ("a", True)]
)
def test_reject_zone_fields(name, n):
    with pytest.raises(ValueError):
        f.edit_field(
            setup().data, {"action": "polygon", "uid": name, "delay": n, "vertices": ZONE}, T
        )


@pytest.mark.parametrize("direction", [-1, 0, 1])
def test_local_link_isolated(direction):
    r = setup()
    d = r.data
    d["points"][0].update(group="demo", lon=100, lat=10)
    record = dict(item(), matches=["demo"], rings=[ZONE])
    d["reports"] = [record]
    f.edit_field(
        d, {"action": "associate", "uid": record["id"], "label": "demo", "delay": direction}, T
    )
    h = d["book"]["field"]
    f.associations(d, h, T)
    link = h["associations"][0]
    assert link[2] == {-1: "Dismissed", 0: "Multiple cues", 1: "Linked locally"}[direction]
    assert link[3] and not record["out"] and record["status"] == "Reported"
    record["missing"] = True
    f.associations(d, h, T + 60)
    assert not h["associations"] and not record["out"]


@pytest.mark.parametrize(
    "kind,value,unit,expected",
    [
        ("co2", 500, "ppm", "Reporting"),
        ("pm25", 30000, "µg/m³", "Check range"),
        ("aqi", 2000, None, "Check range"),
        ("battery", None, "%", "Unavailable"),
        ("temp", 85, "°C", "Reporting"),
        ("temp", 90, "°C", "Check range"),
        ("temp", 91, "°F", "Reporting"),
        ("dust", 20000, "µg/m³", "Check range"),
    ],
)
def test_device_health(kind, value, unit, expected):
    v = {"channel": kind, "value": value, "unit": unit, "at": T}
    f.monitor_health({"channels": [{"slot": 1, "values": [v]}], "pairs": []}, {}, T)
    assert v["quality"] == expected


def test_flatline_and_dispute():
    h = {}
    v = {"channel": "pm25", "value": 6, "unit": "µg/m³", "at": T}
    info = {
        "channels": [{"slot": 1, "values": [v]}],
        "pairs": [{"pair": "1-2", "delta": 22, "same": False, "disagree": True}],
    }
    for n in range(10):
        v["at"] = T + n * 600
        bad = f.monitor_health(info, h, v["at"])
    assert bad == ["1.1", "1-2"] and len(h["disputes"]) == 2
    assert v["cadence"] == 600
    v.update(at=T + 6100, value=8)
    assert f.monitor_health(info, h, T + 6100) == ["1-2"]


@pytest.mark.parametrize(
    "area",
    [
        "UTC",
        "America/New_York",
        "Europe/London",
        "Asia/Kathmandu",
        "Pacific/Auckland",
        "Australia/Lord_Howe",
        "Pacific/Kiritimati",
        "Africa/Johannesburg",
    ],
)
def test_calendar_365_days(area):
    z = ZoneInfo(area)
    d = setup().data
    h = {}
    d.update(extended=True, room_quality=[], focus={"gaps": [], "agency_count": 1})
    for i in range(370):
        t = T + i * 86400
        for s in (0, 60, 120, 420):
            day = f.daily(d, h, t + s, z, {"Wind aligned": True})
        assert day["minutes"] == 2 and day["gap"] >= 300
    assert len(h["days"]) == 365
    d["extended"] = False
    f.daily(d, h, t + 480, z, {"Wind aligned": False})
    assert len(h["days"]) == 30


@pytest.mark.parametrize("lag", [3600, 4200, 7140, 3540, 7200])
def test_direction_at_cut(lag):
    d = setup().data
    d["Air"] = [{"t": T + lag, "pm2_5": 3}]
    d["Weather"] = [{"t": T + lag, "wind_direction_10m": 350}]
    d["book"]["journey"] = {"errors": {str(T + lag): {"1": 4}}}
    rows = f.calibration(d, {}, UTC, T)
    assert ("N" in rows) == (3600 <= lag < 7200)


async def test_support_and_duration():
    r = setup()
    r.opt.update(duration15=5)
    await r.check_alerts(T, True)
    r.data["Weather"][0]["wind_direction_10m"] = 90
    for i in range(1, 8):
        await r.check_alerts(T + 60 * i, False)
    r.data["Weather"][0]["wind_direction_10m"] = 0
    await r.check_alerts(T + 480, False)
    for key in ("support_gained", "support_lost", "duration_reached"):
        assert r.dispatch.call_args_list.count(call(key)) == 1, key
    r.hass.services.async_call.assert_not_called()


async def test_twenty_locations():
    entries = [setup() for _ in range(20)]
    for i, r in enumerate(entries):
        r.client = entries[0].client
        r.data["reports"] = [dict(item(), km=i + 1)]
        r.place_id = str(i)
    for i in range(5):
        for r in entries[: [1, 2, 2, 20, 20][i]]:
            await r.check_alerts(T + i * 60, True)
    assert entries[0].dispatch.call_args_list.count(call("property_joined")) == 1
    for i, r in enumerate(entries):
        assert r.data["reports"][0]["km"] == i + 1
        r.hass.services.async_call.assert_not_called()


@pytest.mark.parametrize("status", ["missing", "stale", "current"])
def test_source_timing(status):
    outside = {"key": "outdoor", "status": status, "limit": 25, "spark": [[T, 5], [T + 1000, 7]]}
    d = {
        "room_quality": [
            outside,
            {
                "key": "indoor",
                "status": "current",
                "event": {"start": T, "end": T + 1000},
                "history": [{"bounded": True}],
            },
        ],
        "focus": {"possible": []},
    }
    assert bool(f.source_order(d)) == (status == "current")
    if status == "current":
        assert f.source_order(d)[0][1] == "Indoor rise only"
        d["focus"]["possible"] = [{"index": 1, "lag": 1200}]
        assert f.source_order(d)[0][1] == "Outside first"


async def test_second_stage_ends():
    r = setup_watch()
    r.opt["stage15"] = 10
    w = r.data["watch"]["US:0"]
    w.update(escalate=15, due=T + 900, hours=0)
    assert evidence.review(r.data, r.opt, T + 900)[1]
    assert w["due"] == T + 1500 and not evidence.review(r.data, r.opt, T + 1400)[1]
    assert evidence.review(r.data, r.opt, T + 1500)[1]
    assert w["due"] == 0 and not evidence.review(r.data, r.opt, T + 2500)[1]


@pytest.mark.parametrize("combine", [True, False])
async def test_bulletins(combine):
    a, b = setup_watch(), setup_watch()
    b.client = a.client
    for i, r in enumerate((a, b)):
        r.opt.update(combine15=combine)
        r.place_id = str(i)
        await deliver(
            r,
            "Update",
            ("official", i),
            T,
            parts={"official": "Update"},
            report=r.data["reports"][0],
            subjects=["US:0"],
        )
    assert a.hass.services.async_call.call_count == 1
    assert b.hass.services.async_call.call_count == int(not combine)


def test_tariff_and_trend():
    r = setup()
    r.opt.update(meter2="sensor.energy", tariff=2.5)
    d = r.data
    d["review"] = {"devices": [{}, {}]}
    rows = [
        {
            "fan": 1,
            "index": 0,
            "start": T - 4000 + i * 1000,
            "end": T - 3100 + i * 1000,
            "pct": 45 if i < 3 else 15,
            "outdoor": 20,
            "wh": None,
        }
        for i in range(4)
    ]
    d["evolution"] = {"sessions": rows}
    h = {"meters": {"1": {"id": "sensor.energy", "rows": [[T - 1000, 1000]]}}}
    r.hass.states["sensor.energy"] = reading(T - 100, 1.2, "energy", "kWh")
    f.fans(r, h, T)
    assert f.fans(r, h, T + 1800)[0][2:4] == [45, 15]
    assert rows[-1]["wh"] == 200 and rows[-1]["cost"] == 0.5


def test_unique_triggers():
    import json
    from pathlib import Path

    folder = Path("custom_components/ha_fire_watch_global")
    names = [
        k[:-1]
        for k in (folder / "triggers.yaml").read_text().splitlines()
        if not k.startswith(" ") and k.endswith(":")
    ]
    assert len(names) == len(set(names)) == 100
    for p in (folder / "translations").glob("*.json"):
        assert set(names) == set(json.loads(p.read_text())["triggers"])


@pytest.mark.parametrize(
    "bad",
    [
        {"samples": {"1.1": [[0, None]]}},
        {"journal": [[1]]},
        {"context": {"123": 8}},
        {"meters": {"4": []}},
        {"days": {"2024-01-01": {"heat": 4}}},
        {"zones": {"home": {"limit": 2, "ring": []}}},
        {"zone_state": {"x": 0}},
        {"associations": ["bad"]},
    ],
)
def test_bad_saved_field(bad):
    with pytest.raises((ValueError, TypeError)):
        f.validate_field(bad, [0, 0, 100])


def test_minute_reports_and_reconnect():
    h = {}
    v = {"channel": "pm25", "value": 6, "unit": "µg/m³", "at": T}
    roll = {"channels": [{"slot": 1, "values": [v]}], "pairs": []}
    for i in range(62):
        v["at"] = T + i * 60
        f.monitor_health(roll, h, v["at"])
    assert v["quality"] == "Check constant"
    v["at"] += 3600
    assert not f.monitor_health(roll, h, v["at"])
    assert v["cadence"] is None
    f.validate_field(h, [0, 0, 100])


def test_sparse_calendar_expires():
    d = setup().data
    d.update(extended=False, room_quality=[], focus={"gaps": [], "agency_count": 0})
    h = {}
    for t in (T, T + 86400 * 90):
        f.daily(d, h, t, UTC, {"Wind aligned": False})
    assert len(h["days"]) == 1
    f.validate_field(h, [0, 0, 100])


def test_boundary_hole():
    d = setup().data
    d["points"][0].update(group="abc", lon=1, lat=1)
    d["reports"] = [
        dict(
            item(),
            matches=["abc"],
            rings=[
                [[0, 0], [4, 0], [4, 4], [0, 4]],
                [[0.5, 0.5], [1.5, 0.5], [1.5, 1.5], [0.5, 1.5]],
            ],
        )
    ]
    h = {}
    f.associations(d, h, T)
    assert not h["associations"][0][3]
    f.validate_field(h, [0, 0, 100])
