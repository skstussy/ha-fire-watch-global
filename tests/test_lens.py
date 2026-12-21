"""Synthetic, offline Global 1.6 tests."""

from datetime import UTC, datetime
from unittest.mock import call
from zoneinfo import ZoneInfo

import pytest
from test_field import LOCATION, ZONE, T, item, reading, setup

from custom_components.ha_fire_watch_global import field, lens
from custom_components.ha_fire_watch_global.alerts import deliver


def sample(t=T, angle=0, speed=20):
    return {"t": t, "wind_speed_10m": speed, "wind_direction_10m": angle}


def heat(dist=15):
    return {
        "id": "a",
        "source": "MODIS",
        "t": T,
        "km": dist,
        "deg": 0,
        "lat": 10,
        "lon": 100,
        "sat": "T",
    }


@pytest.mark.parametrize("speed", [5, 6, 10, 15, 18, 20, 25, 35, 40, 60, 80, 120])
def test_transport(speed):
    w = {T + i * 3600: sample(T + i * 3600, 359, speed) for i in range(48)}
    r = lens.wind_path(heat(), w, T, 30, 5)
    assert r["start"] < T + 15 / speed * 3600 < r["end"]
    assert r["source"] == "MODIS"


@pytest.mark.parametrize(
    "bearing,speed",
    [(31, 10), (90, 35), (180, 200), (310, 8), (None, 25), (2, None), (0, 2), (0, 251)],
)
def test_reject_wind(bearing, speed):
    assert lens.wind_path(heat(), {T: sample(T, bearing, speed)}, T, 30, 5) is None


@pytest.mark.parametrize("dist", [0, 101, 120, 150, -1])
def test_radius(dist):
    assert not lens.wind_path(heat(dist), {T: sample()}, T, 30, 5)


def test_break_and_partial_hour():
    assert not lens.wind_path(heat(), {T: sample()}, T + 3200, 30, 5)
    assert not lens.wind_path(
        heat(), {T: sample(), T + 3600: sample(T + 3600, 180)}, T + 3200, 30, 5
    )
    assert (
        lens.wind_path(heat(10), {T: sample(), T + 3600: sample(T + 3600)}, T + 3200, 30, 5)[
            "start"
        ]
        == T + 4640
    )


@pytest.mark.parametrize(
    "count,expected",
    [(2, "Decreasing"), (4, "Recurring"), (5, "Recurring"), (6, "Increasing"), (16, "Increasing")],
)
def test_complete_days(count, expected):
    d = setup().data
    t = T // 86400 * 86400
    d["history_health"] = [
        {"feeds": 3, "limited": False, "hour": t // 3600 - i} for i in range(1, 49)
    ]
    d["points"] = [
        dict(heat(), t=t - 86400 * k + i) for k, n in [(1, count), (2, 4)] for i in range(n)
    ]
    assert lens.activity(d, T)["label"] == expected
    d["history_health"][2]["limited"] = True
    assert not lens.activity(d, T)["matched"]
    d["history_health"][2]["limited"] = False
    d["points"][0]["sat"] = "N21"
    assert not lens.activity(d, T)["matched"]


@pytest.mark.parametrize(
    "zone",
    [
        "UTC",
        "Pacific/Kiritimati",
        "Europe/London",
        "America/New_York",
        "Asia/Kathmandu",
        "Australia/Lord_Howe",
        "Africa/Johannesburg",
        "Pacific/Auckland",
    ],
)
def test_long_run(zone):
    z = ZoneInfo(zone)
    h = {}
    d = {"points": [], "extended": True}
    for n in range(730):
        t = T + n * 86400
        d["points"] = [dict(heat(), t=t)]
        lens.density(h, d, t, z)
        v = lens.seasonal(h, 0, {"status": "current", "value": n, "at": t}, z, t, True)
    assert len(h["density"]) == 365 and len(h["baseline"]["0"]) == 365
    hour = datetime.fromtimestamp(t, z).hour
    expected = sum(
        datetime.fromtimestamp(t - delta * 86400, z).hour == hour for delta in range(1, 365)
    )
    assert v[0][0] == expected and v[1][1] and v[2][1]
    lens.validate(h)
    d["extended"] = False
    lens.density(h, d, t + 3600, z)
    assert len(h["density"]) <= 30


@pytest.mark.parametrize(
    "kind", ["density", "baseline", "lags", "service", "shared", "zones", "trail", "onsets"]
)
def test_invalid(kind):
    with pytest.raises(TypeError):
        lens.validate({kind: 3})


@pytest.mark.parametrize(
    "status,typ,delta,active",
    [
        ("Actual", "Alert", 1, True),
        ("Actual", "Update", 300, True),
        ("Actual", "Cancel", 60, False),
        ("Test", "Alert", 10, False),
        ("Actual", "Alert", 0, False),
        ("Actual", "Alert", -100, False),
        ("Actual", "Error", 180, False),
    ],
)
def test_cap(status, typ, delta, active):
    r = reading(T, 1)
    r.state = "on"
    r.attributes.update(
        status=status,
        msgType=typ,
        event="Advisory",
        effective=datetime.fromtimestamp(T - 120, UTC).isoformat(),
        expires=datetime.fromtimestamp(T + delta, UTC).isoformat(),
    )
    assert (lens.bulletins({"x": r}, ["x"], T)[0][1] == "Active warning") == active
    r.attributes["restored"] = True
    assert lens.bulletins({"x": r}, ["x"], T)[0][1] == "Unavailable"


@pytest.mark.parametrize(
    "kind,unit,valid",
    [
        ("pm25", "µg/m³", True),
        ("carbon_monoxide", "ppm", True),
        ("carbon_dioxide", "ppm", True),
        ("pm10", "ppm", False),
        ("temperature", "°C", True),
        ("humidity", "%", True),
        ("battery", "%", True),
        ("battery", "V", False),
        ("volatile_organic_compounds", "mg/m³", True),
        ("formaldehyde", "ppb", True),
    ],
)
def test_mapping(kind, unit, valid):
    s = reading(T, 14, kind, unit)
    name = "sensor." + kind
    assert bool(lens.suggest({name: s}, [name], T)) == valid
    s.state = "unknown"
    assert not lens.suggest({name: s}, [name], T)


def test_holes():
    d = setup().data
    ring = [[100 + (a - 100) / 2, 10 + (b - 10) / 2] for a, b in ZONE]
    field.edit_field(
        d, {"uid": "A", "action": "polygon", "delay": 1, "vertices": ZONE, "holes": [ring]}, T
    )
    z = d["book"]["field"]["zones"]
    assert field.polygon_counts(z, [heat()], T) == {"A": []}
    assert field.polygon_counts(z, [dict(heat(), lon=100.075)], T) == {"A": ["a"]}
    for h in [[ring, ring], [ZONE], [[[100.4, 10], [100.15, 10.01], [100.05, 10.05]]], [ring] * 5]:
        with pytest.raises(ValueError):
            field.valid_holes(ZONE, h, LOCATION, 50)


@pytest.mark.parametrize("hold", [0, 1, 2, 10, 90])
def test_zone_hold(hold):
    d = {"studio": {"zones": {"x": {"limit": 1, "count": 2, "route": [1], "hold": hold}}}}
    h = {}
    assert lens.polygon_policy(d, h, T, ["x"], True) == (["x"] if not hold else [])
    assert lens.polygon_policy(d, h, T + hold * 60, [], True) == (["x"] if hold else [])
    assert not lens.polygon_policy(d, h, T + hold * 60 + 60, [], True)
    lens.polygon_policy(d, h, T + 7200, ["x"], True)
    d["studio"]["zones"]["x"]["count"] = None
    assert not lens.polygon_policy(d, h, T + 7201, [], True)
    assert h["zones"] == {}


async def test_device_route():
    r = setup()
    r.opt.update(phones=["mobile_app_a", "mobile_app_b"], intelligent=True)
    await r.check_alerts(T, True)
    r.hass.services.async_call.reset_mock()
    r.device_numbers = {"mobile_app_a": 1, "mobile_app_b": 2}
    r.data["studio"]["zones"] = {"x": {"route": [2]}}
    await deliver(r, "mock", ("area",), T + 60, parts={"intelligence": {"area16:x": "Test"}})
    assert (
        r.hass.services.async_call.call_count == 1
        and r.hass.services.async_call.call_args.args[1] == "mobile_app_b"
    )


async def test_fifty_places():
    places = [setup() for _ in range(50)]
    for i, r in enumerate(places):
        r.place_id = str(i)
        r.client = places[0].client
        await r.check_alerts(T, True)
    for step, n in enumerate([2, 2, 50, 50], 1):
        for i, r in enumerate(places[:n]):
            r.data["reports"] = [dict(item(), km=i + 1)]
        for r in places[:n]:
            await r.check_alerts(T + step * 60, False)
            r.hass.services.async_call.assert_not_called()
    assert len(places[0].data["lens"]["shared"]["US:0"]) == 49
    assert places[0].dispatch.call_args_list.count(call("shared_expanded")) == 1


async def test_gap_and_recovery():
    r = setup()
    await r.check_alerts(T, True)
    r.data["points"] = [heat()]
    field.edit_field(r.data, {"action": "polygon", "uid": "A", "delay": 1, "vertices": ZONE}, T)
    for i, v in enumerate([True, True, False, False]):
        r.data["limited"] = v
        await r.check_alerts(T + 60 * (i + 1), False)
        if v:
            assert r.data["lens"]["arrival"] is None
    for k in ("coverage_declined", "zone_coverage_restored"):
        assert r.dispatch.call_args_list.count(call(k)) == 1
    r.hass.services.async_call.assert_not_called()


async def test_arrival_edges():
    r = setup()
    d = r.data
    p = heat(18)
    d["points"] = [p]
    r.opt.update(revision_min=10, arrival_notice=True)
    for n, speed in enumerate([0, 20, 10, 10, 10]):
        d["Weather"] = [sample(T + i * 3600, 0, speed) for i in range(4)]
        await r.check_alerts(T + 60 * n, False)
        if n == 1:
            assert "arrival16" in r.notices16
    for key in ("arrival_soon", "arrival_changed"):
        assert r.dispatch.call_args_list.count(call(key)) == 1
    r.hass.services.async_call.assert_not_called()


async def test_channels_recovered():
    r = setup()
    r.opt.update(channels1=["sensor.room"])
    await r.check_alerts(T, True)
    r.hass.states["sensor.room"] = reading(T + 60, 11)
    await r.check_alerts(T + 60, False)
    await r.check_alerts(T + 120, False)
    assert r.dispatch.call_args_list.count(call("channel_restored")) == 1


async def test_new_transitions():
    r = setup()
    await r.check_alerts(T, True)
    d = r.data
    d["room_quality"] = [
        {"key": "room", "value": v, "status": "current", "at": T + 60} for v in [40, 50]
    ]
    d["studio"]["order"] = [[0, "Outside first", 650, T + 30]]
    d["focus"]["sustained"] = [0, 1]
    d["review"]["devices"] = [{}]
    d["studio"]["trends"] = [[0, 0, 55, 12, T - 2000]]
    d["evolution"]["sessions"] = []
    lens.service(d, "0", T + 10)
    with pytest.raises(ValueError):
        lens.service(d, "0", T + 30)
    d["studio"]["trends"] = [[0, 0, 55, 52, T + 50]]
    d["evolution"]["sessions"] = [{"fan": 0, "index": 0, "end": T + 50, "start": T + 20, "pct": 52}]
    events = lens.inspect(r, T + 60, d, [])
    for k in ("rooms_elevated", "service_recovery", "ingress_review"):
        assert k in events
        assert k not in lens.inspect(r, T + 120, d, [])
    assert d["lens"]["rooms"][0]["lag"] == 650
    lens.validate(d["book"]["lens"])


async def test_increasing_transition():
    r = setup()
    await r.check_alerts(T, True)
    d = r.data
    t = T // 86400 * 86400
    d["history_health"] = [
        {"feeds": 3, "limited": False, "hour": t // 3600 - i} for i in range(1, 49)
    ]
    d["points"] = [
        dict(heat(), t=t - 86400 * k + i) for k, n in [(1, 10), (2, 4)] for i in range(n)
    ]
    r.last16["trend"]["date"] = t - 86400
    assert "activity_rising" in lens.inspect(r, T + 60, d, [])
    assert "activity_rising" not in lens.inspect(r, T + 120, d, [])


def test_denial_invalid_recipients():
    d = setup().data
    with pytest.raises(ValueError):
        field.edit_field(
            d,
            {"uid": "Area", "action": "polygon", "delay": 1, "vertices": ZONE, "numbers": [12345]},
            T,
        )
