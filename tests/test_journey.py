"""Accelerated, isolated Global 1.4 regressions with no live network or phones."""

from datetime import datetime
from unittest.mock import call
from zoneinfo import ZoneInfo

import pytest
from test_perspective import T, item, reading, setup

from custom_components.ha_fire_watch_global import journey as j
from custom_components.ha_fire_watch_global.runtime import validate_history

H = 3600
DAY = 24 * H


async def test_persistent_forecast_identity():
    r = setup()
    await r.check_alerts(T, True)
    d = r.data
    uid = d["evolution"]["active"][0]["id"]
    for i, n in enumerate((1, 2, 2, 0), 1):
        for k in (2, 3):
            d["Weather"][k]["wind_direction_10m"] = 90 if k < 2 + n else 0
        await r.check_alerts(T + i * 60, False)
        assert d["evolution"]["active"][-1]["id"] == uid
    for key in ("period_new", "period_extended", "period_withdrawn", "wind_variable"):
        assert r.dispatch.call_args_list.count(call(key)) == 1, key
    log = d["book"]["journey"]
    j.validate(log)
    assert log["display"]["active"] == log["alert"]["active"]
    assert len({v["id"] for v in log["display"]["changes"]}) == 2
    r.hass.services.async_call.assert_not_called()


@pytest.mark.parametrize("reason", ["gap", "expired", "missing", "restart"])
async def test_source_gaps_do_not_withdraw(reason):
    r = setup()
    await r.check_alerts(T, True)
    d = r.data
    if reason == "expired":
        d["points"] = []
    elif reason == "gap":
        d["limited"] = True
    elif reason == "missing":
        d["Weather"].pop(5)
    else:
        del r.last14
    for w in d["Weather"]:
        w["wind_direction_10m"] = 0
    await r.check_alerts(T + 60, False)
    d["limited"] = False
    await r.check_alerts(T + 120, False)
    assert call("period_withdrawn") not in r.dispatch.call_args_list


async def test_monitors_and_coincidence():
    r = setup()
    r.opt.update(
        channels1=["sensor.a", "sensor.co"],
        channels2=["sensor.b"],
        compare1=" Room",
        compare2="room",
        channels3=["sensor.extra"],
        channels4=["sensor.battery"],
    )
    r.hass.states.update(
        {
            "sensor.co": reading(T, 120, "carbon_monoxide", "ppm"),
            "sensor.extra": reading(T, 5, "pm25", "ppm"),
            "sensor.battery": reading(T, 90, "battery", "%"),
        }
    )
    for i in range(11):
        t = T + i * 60
        for key in ("a", "b"):
            r.hass.states["sensor." + key] = reading(t, i + (20 if i <= 3 and key == "b" else 0))
        await r.check_alerts(t, i == 0)
    e = r.data["evolution"]
    assert len(e["channels"]) == 4
    assert e["channels"][0]["values"][1]["channel"] == "co"
    assert e["channels"][2]["values"][0]["value"] is None
    assert e["channels"][3]["values"][0]["value"] == 90
    assert e["pairs"][0]["same"]
    assert r.dispatch.call_args_list.count(call("monitors_disagree")) == 1
    del r.hass.states["sensor.a"]
    await r.check_alerts(t + 60, False)
    assert not r.data["evolution"]["pairs"]
    assert "monitor 1" in r.data["evolution"]["bad"]
    r.dispatch.assert_any_call("equipment_degraded")
    r.hass.services.async_call.assert_not_called()


def test_leads_no_hindsight_or_substitution():
    d = setup().data
    t = T + 48 * H
    h = {}
    for lead in j.LEADS:
        when = t - H * lead
        d["Air"] = [{"t": t, "pm2_5": lead + 10}]
        d["health"]["Air"].update(at=when, stamp=when)
        j.lead_scores(d, h, when)
    d["measurements"]["outdoor"] = [[t, 10], [t + 60, 14]]
    assert all(n == 0 for _, n, *_ in j.lead_scores(d, h, t + 600))
    for lead, n, mae, bias in j.lead_scores(d, h, t + H):
        assert n == 1 and mae == abs(lead - 2) and bias == lead - 2
    j.validate(h)


def test_accelerated_180_days():
    d = setup().data
    d.update(extended=True)
    h = {}
    for day in range(180):
        t = T + day * DAY
        d["health"]["Air"].update(at=t, stamp=t, error="gap" if day % 13 == 0 else "")
        d["Air"] = [{"t": t + lead * H, "pm2_5": lead + day} for lead in j.LEADS]
        d["measurements"]["outdoor"] = [[t - DAY * 2 + lead * H, day + 3] for lead in j.LEADS]
        j.lead_scores(d, h, t)
    assert 0 < len(h["errors"]) <= 6 * 90
    assert all(int(k) >= t - 90 * DAY for k in h["errors"])
    assert len(h["forecasts"]) <= 6 * (d["retention"] + 2)
    j.validate(h)


async def test_ten_locations_and_zones():
    zones = [
        "UTC",
        "Asia/Tokyo",
        "America/New_York",
        "Pacific/Auckland",
        "Europe/Paris",
        "Australia/Sydney",
        "Africa/Johannesburg",
        "Asia/Kathmandu",
        "Pacific/Honolulu",
        "America/Vancouver",
    ]
    clients = [setup() for _ in zones]
    for i, r in enumerate(clients):
        r.client = clients[0].client
        r.zone = ZoneInfo(zones[i])
        r.data["reports"] = [dict(item(), km=i * 3, deg=i * 30)]
        await r.check_alerts(T, True)
    for seconds in [60, 120]:
        for r in clients:
            await r.check_alerts(T + seconds, False)
    for i, r in enumerate(clients):
        assert r.data["reports"][0]["km"] == i * 3
        assert r.data["insight13"]["shared"] == ["US:0"]
        assert r.dispatch.call_args_list.count(call("additional_place")) == int(i == 0)
        r.hass.services.async_call.assert_not_called()


def test_energy_reset_and_adjacent_fans():
    d = setup().data
    session = {
        "summary": [{"index": 0, "sessions": [[T, T + 900]]}],
        "periods": [[T, T + 900, [[0, 20, 12, 9]]]],
    }
    d["review"] = {"devices": [session, session]}
    d["measurements"]["outdoor"] = [[T, 32]]
    book = {"energy": [[T, 1300]]}
    opt = {"fan_energy": "sensor.energy"}

    def run(end):
        return j.household(
            d, opt, book, {"sensor.energy": reading(T + 900, end, "energy", "kWh")}, T + 900
        )

    a, b = run(1.325)
    assert a["wh"] == 25 and a["pct"] == 55 and a["outdoor"] == 32 and b["wh"] is None
    book["energy"].pop()
    assert run(0.1)[0]["wh"] is None


def test_dry_run_and_rollover():
    r = setup()
    r.opt.update(daily14=True, revision14=True)
    r.data["evolution"] = {"active": [], "uncertain": True, "bad": []}
    state = {}
    assert not j.briefs(r, T, state, [], 8)
    assert "incomplete" in r.data["evolution"]["preview"]
    r.state = state
    r.opt["phones"] = ["fake"]
    assert not j.briefs(r, T + 60, state, [], 8)
    assert "incomplete" in j.briefs(r, T + DAY, state, [], 8)
    assert "Withdrawn" in j.briefs(r, T + DAY + 60, state, ["period_withdrawn"], 8)
    r.hass.services.async_call.assert_not_called()


def test_seasonal_baseline():
    zone = ZoneInfo("UTC")
    stamp = int(datetime(2026, 2, 15, 7, tzinfo=zone).timestamp())
    day = datetime.fromtimestamp(stamp, zone).date().toordinal()
    samples = [[stamp - i * DAY, 9, 7, day - i] for i in range(1, 6)]
    d = {
        "room_quality": [{"key": "outdoor", "status": "current", "at": stamp, "value": 22}],
        "book": {"profiles": {"0": samples + [[stamp, 500, 7, day], [stamp, 80, 4, day - 2]]}},
    }
    assert j.baseline(d, stamp, zone) == {"value": 9, "n": 5, "high": True}


def test_associations_without_inferred_clearance():
    a = {"t": T, "id": "1", "lat": 2, "lon": 3, "group": "a"}
    b = dict(a, id="2", group="b")
    h = {}
    d = {"points": [a, b], "focus": {"gaps": []}, "limited": False}
    j.lineage(h, d, T)
    b.update(id="3", lat=2.5)
    j.lineage(h, d, T + 60)
    d["points"].clear()
    j.lineage(h, d, T + 120)
    assert [v[-1] for v in h["relations"]] == ["linked", "separated"]


@pytest.mark.parametrize(
    "bad",
    [
        {"display": {"active": [{}]}},
        {"pairs": {"a": [[]]}},
        {"forecasts": {"a": {}}},
        {"history": [[T, 2, 3]]},
        {"errors": {"1": {"3": float("nan")}}},
        {"links": ["bad"]},
    ],
)
def test_corrupt_history(bad):
    with pytest.raises(TypeError):
        validate_history({"book": {"journey": bad}})


def test_act_sanitised_schema():
    from pathlib import Path

    from tools.feed_review import assess

    sample = Path("tests/fixtures/act_dispatch.xml").read_text()
    for k in ("Alert", "Update", "Cancel"):
        assert assess(sample.replace(">Alert<", ">" + k + "<"))[0][1:] == (k, "Units On Route", "")
    for before, after in [
        ("Public", "Private"),
        ("Bushfire", "Smoke"),
        ("Actual", "Test"),
        ("Yes", "No"),
        ("cap:1.2", "cap:1.0"),
    ]:
        assert not assess(sample.replace(before, after))
    for bad in [sample.replace("-35.3", "-101"), sample.replace("+10:00", "")]:
        with pytest.raises(ValueError):
            assess(bad)


def test_ack_or_gap_cannot_resolve_report():
    from test_watch_recovery import setup_watch

    from custom_components.ha_fire_watch_global.evidence import change, review, revision

    r = setup_watch()
    d = r.data
    record = d["reports"][0]
    uid = record["id"]
    watch = d["watch"][uid]
    watch.update(escalate=15, due=T + 900, hours=0)
    record["missing"] = True
    assert review(d, r.opt, T + 900) == ([], [])
    record["missing"] = False
    assert review(d, r.opt, T + 960)[1] == ["Awaiting acknowledgement · Incident 0"]
    assert review(d, r.opt, T + 1020) == ([], [])
    record["status"] = "New bulletin"
    assert review(d, r.opt, T + 1080)[0]
    assert watch["due"] == T + 1980
    change(d, "ack", uid, T + 1100, revision(record))
    assert not watch["due"]
    assert not record["out"]
    draft = dict(d)
    j.watch_history(draft, uid, "ack", T + 1100)
    assert draft["decisions"][-1]["result"] == "Acknowledged"
    assert draft["decisions"] != d["decisions"]
    assert review(d, r.opt, T + 2000) == ([], [])


@pytest.mark.parametrize("policy", ["enabled", "quiet", "snoozed", "monitor", "disabled"])
async def test_advisory_policy(policy):
    r = setup()
    hour = datetime.fromtimestamp(T, r.zone).hour
    r.opt.update(phones=["mobile_app_fake"], digest_hour=hour, daily14=True)
    await r.check_alerts(T, True)
    r.hass.services.async_call.assert_not_called()
    r.state.pop("brief14", None)
    if policy == "quiet":
        r.opt.update(quiet_start=hour, quiet_end=(hour + 1) % 24)
    if policy == "snoozed":
        r.data["paused"] = T + 800
    if policy == "monitor":
        r.opt.update(mode="monitor")
    if policy == "disabled":
        r.opt.update(daily14=False)
    for n in (60, 120):
        await r.check_alerts(T + n, False)
    assert r.hass.services.async_call.call_count == int(policy == "enabled")


async def test_household_transitions_and_lag():
    r = setup()
    await r.check_alerts(T, True)
    d = r.data
    dt = datetime.fromtimestamp(T, r.zone)
    day = dt.date().toordinal()
    d["book"]["profiles"]["0"] = [
        [T - k * DAY, 8, dt.hour, day - k, False] for k in range(5, 0, -1)
    ]
    d["room_quality"][0].update(value=8)
    d["room_quality"].append({"key": "indoor", "name": "Bedroom", "status": "current", "limit": 15})
    d["book"]["events"] = {
        f"1-{i}": {
            "start": T - 2000 - i * 3000,
            "below": T - 1400 - i * 3000,
            "name": "Bedroom",
            "limit": 15,
        }
        for i in range(3)
    }
    j.summarise(r, T + 60, d, {})
    d["room_quality"][0].update(value=65)
    d["room_quality"][1]["event"] = {"start": T - 1700, "end": T + 120}
    d["review"]["devices"] = [
        {
            "summary": [{"index": 1, "sessions": [[T - 3900, T - 2100]]}],
            "periods": [[T - 3900, T - 2100, [[1, 20, 12, 9]]]],
            "status": "off",
        }
    ]
    for n in (120, 180):
        events = j.summarise(r, T + n, d, {})
        for key in ("fan_reduction", "slow_return", "outside_unusual"):
            assert (key in events) == (n == 120)
