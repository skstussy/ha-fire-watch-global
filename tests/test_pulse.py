"""Prospective observations, local-only paths, monitor quality and opt-in routing."""

import json
from datetime import UTC, datetime
from types import SimpleNamespace
from zoneinfo import ZoneInfo

import pytest
from test_lens import T, heat, reading, sample, setup
from test_watch_recovery import T as WATCH
from test_watch_recovery import setup_watch

from custom_components.ha_fire_watch_global import evidence, pulse
from custom_components.ha_fire_watch_global.alerts import quiet_block
from custom_components.ha_fire_watch_global.readiness import replay


def iso(t):
    return datetime.fromtimestamp(t, UTC).isoformat()


@pytest.mark.parametrize("offset", [-3600, 0, 1, 60, 3600, 7200, 36000, 86400, 172800, 172801])
def test_pass_window(offset):
    s = reading(T, 1)
    a = {"at": iso(T + offset), "satellite": "NOAA"}
    s.attributes.update(latitude=1, longitude=2, passes=[a, a])
    assert pulse.timetable(s, T, [1, 2]) == ([(T + offset, "NOAA")] if 0 < offset <= 172800 else [])


@pytest.mark.parametrize(
    "overrides",
    [
        {"latitude": True, "longitude": 1},
        {"latitude": float("nan")},
        {"restored": True},
        {"latitude": 3},
        {"longitude": 90},
        {"passes": {}},
        {"passes": [{}]},
        {"passes": None},
        {"passes": [{"at": "2029-01-01", "satellite": "A"}]},
        {"passes": [{"at": iso(T + 1), "satellite": None}]},
    ],
)
def test_bad_schedule(overrides):
    s = reading(T, 1)
    s.attributes.update(latitude=1, longitude=2, passes=[{"at": iso(T + 1), "satellite": "N"}])
    s.attributes.update(overrides)
    assert not pulse.timetable(s, T, [1, 2])


@pytest.mark.parametrize("age", [-1, 86401, 90000])
def test_stale_schedule(age):
    s = reading(T - age, 1)
    s.attributes.update(latitude=1, longitude=2, passes=[{"at": iso(T + 90), "satellite": "N"}])
    assert not pulse.timetable(s, T, [1, 2])


@pytest.mark.parametrize("n", [1, 2, 4, 8, 9, 12, 25, 48, 80, 120, 240, 500, 1500])
def test_group_ranking(n):
    d = setup().data
    d["lens"] = {"full": True}
    d["Weather"] = [sample(T + i * 3600) for i in range(6)]
    pts = [dict(heat(2 + i % 40), group=str(i)) for i in reversed(range(n))]
    paths = pulse.paths(d, pts + [dict(heat(1), group="0")], T)
    assert len(paths) == n and paths[0]["km"] == 1
    assert [r["start"] for r in paths] == sorted(r["start"] for r in paths)
    d["lens"]["full"] = False
    assert not pulse.paths(d, pts, T)


@pytest.mark.parametrize(
    "values", [[], [25], [11, 11], [14, 14], [15, 15], [15, 16, 10], [9, 16], [10, 15, 20, 25]]
)
def test_frozen_window(values):
    h = {}
    w = [{"start": T + 100, "end": T + 600}]
    pulse.verify(h, T, w, [T, 10], True)
    edges = []
    for i, x in enumerate(values):
        now = T + 100 + i * 60
        for _ in range(2):
            s, r = pulse.verify(h, now, [{"start": T + 300, "end": T + 900}], [now, x], True)
            edges.append(r)
    s, r = pulse.verify(h, T + 601, [], [T + 601, 999], True)
    assert s["excluded"] == int(len(values) < 2)
    assert s["n"] == int(len(values) >= 2)
    assert s["higher"] == int(len(values) >= 2 and max(values) >= 15)
    assert sum(edges) == int(any(x >= 15 for x in values))
    pulse.validate(json.loads(json.dumps(h)))


@pytest.mark.parametrize(
    "doc",
    [
        None,
        3,
        [],
        {"pending": [1]},
        {"checks": [[1, 2, 3, 4, float("nan")]]},
        {"speed": {"1": [["", 0, 1]]}},
        {"meters": {"1": {}}},
        {"log": [1]},
        {"labels": {"x": "invalid"}},
        {"checks": [[0] * 5] * 61},
        {"pending": [None] * 6},
    ],
)
def test_storage(doc):
    with pytest.raises(TypeError):
        pulse.validate(doc)


@pytest.mark.parametrize("night", [False, True])
@pytest.mark.parametrize("target", ["a", "b"])
@pytest.mark.parametrize("idx", [0, 1, 2])
def test_replay_parity(night, target, idx):
    opt = {
        "phones": [target],
        "night17": ["a"],
        "quiet_start": 0,
        "quiet_end": 23 if night else 0,
        "intelligent": True,
        "notify_inner": True,
        "notify_middle": True,
        "notify_outer": True,
    }
    t = T // 86400 * 86400 + 3600
    key = f"zone:{idx}:A"
    why = replay([{"t": t, "key": key, "paused": False}], opt, {}, UTC, {target: 1})[0]["reason"]
    assert (
        (why == "Quiet hours")
        == quiet_block(opt, key, target, night)
        == (night and (target != "a" or idx != 0))
    )


@pytest.mark.parametrize("cap", [1, 2, 3, 4, 6, 12])
def test_repeat_limit(cap):
    r = setup_watch()
    d = r.data
    r.opt["repeat17"] = cap
    for i in range(1, cap + 3):
        t = WATCH + i * 3600
        d["health"]["US"].update(at=t, stamp=t)
        assert bool(evidence.review(d, r.opt, t)[1]) == (i <= cap)
    report = d["reports"][0]
    report["status"] = "Changed"
    assert evidence.review(d, r.opt, t)[0]
    assert "repeated" not in d["watch"]["US:0"]
    evidence.change(d, "ack", "US:0", t, evidence.revision(report))
    assert not evidence.review(d, r.opt, t + 3600)[1]


@pytest.mark.parametrize(
    "channel,delta,flag",
    [
        ("co2", 999, False),
        ("co2", 1200, True),
        ("pm25", 101, True),
        ("pm25", 6, False),
        ("rh", 40, True),
        ("temp", 17, True),
        ("co", 1, False),
    ],
)
def test_monitor_spikes(channel, delta, flag):
    h = {}
    v = {"value": 4, "quality": "Reporting", "unit": "u", "channel": channel, "at": T}
    d = {"evolution": {"channels": [{"slot": 1, "values": [v]}]}, "studio": {"bad": []}}
    pulse.channels(d, h, T)
    v.update(value=4 + delta, at=T + 10)
    results, faults = pulse.channels(d, h, T + 10)
    assert bool(faults) == flag
    assert bool(results[0]["change"]) == (channel == "pm25")
    assert results[0]["hours"] == 1
    pulse.validate(h)


@pytest.mark.parametrize("pct", [None, 0, -1, 1, 50, 99, 100, 101, False, float("nan")])
def test_speed(pct):
    h = {}
    env = {"fan.demo": SimpleNamespace(state="on", attributes={"percentage": pct})}
    d = {
        "evolution": {
            "sessions": [{"start": T, "end": T + 120, "fan": 0, "index": 0, "pct": 10, "wh": 5}]
        }
    }
    for t in [T, T + 60, T + 120]:
        a = pulse.lab(d, h, env, {"purifiers": ["fan.demo"]}, t)
    assert a[0][2] == (pct if pct in [1, 50, 99, 100] else 0)
    assert a[0][-1] == 2
    pulse.validate(h)


async def test_many_properties():
    places = [setup() for _ in range(100)]
    for i, r in enumerate(places):
        r.place_id = str(i)
        r.client = places[0].client
        r.data["points"] = [heat(1 + i % 90)]
        await r.check_alerts(T, True)
        assert r.data["pulse"]["nearest"] == 1 + i % 90
        assert len(json.dumps(r.data["pulse"])) < 10000
        r.hass.services.async_call.assert_not_called()
    assert len({id(r.data["book"]["review17"]) for r in places}) == 100


@pytest.mark.parametrize(
    "name",
    [
        "UTC",
        "Europe/Berlin",
        "America/New_York",
        "Australia/Lord_Howe",
        "Asia/Kathmandu",
        "Pacific/Apia",
        "Africa/Johannesburg",
    ],
)
async def test_three_years(name):
    r = setup()
    r.zone = ZoneInfo(name)
    await r.check_alerts(T, True)
    h = r.data["book"]["review17"]
    for i in range(1095):
        t = T + 86400 * i
        pulse.verify(h, t, [{"start": t + 60, "end": t + 3600}], [t, 5], True)
        pulse.verify(h, t + 60, [], [t + 60, 6], True)
        pulse.verify(h, t + 180, [], [t + 180, 16], True)
        pulse.evaluate(r, t + 3601, r.data)
    assert len(h["checks"]) == 60 and len(h["log"]) <= 80
    assert r.data["pulse"]["date"] == datetime.fromtimestamp(t + 3601, r.zone).date().toordinal()
    pulse.validate(h)
    assert len(json.dumps(h)) < 12000
    r.hass.services.async_call.assert_not_called()


async def test_actual_night_filters():
    from custom_components.ha_fire_watch_global.alerts import deliver

    r = setup()
    r.opt.update(
        phones=["mobile_app_a", "mobile_app_b"],
        night17=["mobile_app_b"],
        intelligent=True,
        quiet_start=0,
        quiet_end=23,
    )
    r.zone = UTC
    await r.check_alerts(T, True)
    r.hass.services.async_call.reset_mock()
    r.device_numbers = {"mobile_app_a": 1, "mobile_app_b": 2}
    await deliver(
        r,
        "trial",
        ("inner",),
        T // 86400 * 86400 + 3600,
        parts={"intelligence": {"zone:0:demo": "in", "zone:1:demo": "out"}},
    )
    assert r.hass.services.async_call.call_count == 1
    args = r.hass.services.async_call.call_args.args
    assert args[1] == "mobile_app_b" and args[2]["message"] == "in"


async def test_changes_and_gaps():
    rt = setup()
    await rt.check_alerts(T, True)
    d = rt.data
    d.update(baselines=[], reports=[], points=[], room_quality=[])
    d["lens"].update(full=True, rooms=[], lead=120)
    d["Weather"] = [sample(T + i * 3600) for i in range(6)]
    rt.last17 = None
    assert not pulse.evaluate(rt, T, d)
    d["points"] = [dict(heat(k), group=str(k)) for k in (5, 12)]
    assert {"assessment_up", "aligned_sources", "source_near"} <= set(pulse.evaluate(rt, T + 60, d))
    assert not pulse.evaluate(rt, T + 120, d)
    d["lens"]["full"] = False
    assert "assessment_down" not in pulse.evaluate(rt, T + 180, d)
    d["lens"]["full"] = True
    assert "assessment_up" not in pulse.evaluate(rt, T + 240, d)
    d["points"] = []
    assert "assessment_down" in pulse.evaluate(rt, T + 300, d)
    d["points"] = [heat()]
    assert not pulse.evaluate(rt, T + 700, d)


async def test_house_events():
    rt = setup()
    await rt.check_alerts(T, True)
    d = rt.data
    room = {"key": "room", "status": "current", "value": 4, "at": T}
    d.update(room_quality=[room])
    d["lens"]["rooms"] = [{"index": 0, "stats": [[8, 5]]}]
    rt.last17 = None
    pulse.evaluate(rt, T, d)
    room["value"] = 18
    d["studio"]["bad"] = ["1.1"]
    d["evolution"]["late"] = [0]
    d["lens"]["devices"] = [{"fan": 0, "room": 0, "history": [40, 43, 41, 22]}]
    assert {"room_above", "room_slow", "fan_low", "sensor_conflict", "readiness_drop"} <= set(
        pulse.evaluate(rt, T + 60, d)
    )
    assert not pulse.evaluate(rt, T + 120, d)
    d["book"]["review17"]["pending"] = [T + 130, T + 360, T + 60, 4, 0, 0]
    room.update(key="outdoor", at=T + 140)
    assert "window_rise" in pulse.evaluate(rt, T + 180, d)
    assert "window_rise" not in pulse.evaluate(rt, T + 240, d)


@pytest.mark.parametrize("label", ["Industrial", "Agricultural", "Other", "Unreviewed"])
def test_label_cannot_suppress(label):
    h = {}
    d = {
        "book": {
            "lens": {"density": {str(i): [i, 1, 1.2, 3.4, 1] for i in range(3)}},
            "review17": h,
        },
        "masks": {},
    }
    d["pulse"] = {"sites": pulse.sites(d, h)}
    pulse.classify(d, "1.2,3.4", label)
    assert not d["masks"] and pulse.sites(d, h)[0][-1] == label
    with pytest.raises(ValueError):
        pulse.classify(d, "1.2,3.4", "Confirmed")
