"""Global v0.7 provider and decision regressions. No external calls."""

import json
from datetime import UTC, datetime
from unittest.mock import Mock

import pytest
from test_watch_recovery import T, setup_watch

from custom_components.ha_fire_watch_global import command as cmd
from custom_components.ha_fire_watch_global import international as f
from custom_components.ha_fire_watch_global.alerts import deliver
from custom_components.ha_fire_watch_global.core import DAY, geo, region
from custom_components.ha_fire_watch_global.providers import urls
from custom_components.ha_fire_watch_global.regional import routes


def test_cross_border():
    opt = {
        "country": "US",
        "location": {"latitude": 48.94, "longitude": -120},
        "radius": 50,
        "national": True,
        "authorities": True,
    }
    assert set(routes(opt, T)) == {"US", "US boundary"}
    assert set(routes(dict(opt, cross_border=True), T)) == {
        "CA",
        "BC",
        "BC boundary",
        "US",
        "US boundary",
    }
    assert not routes(dict(opt, authorities=False), T)
    assert region(-15, 179.98, 100) == "Global"
    assert geo(-15, 179.98, -15, -179.98)[0] < 5


def test_canada():
    row = {
        "national_fire_id": "1",
        "agency_fire_id": "A",
        "agency_code": "AB",
        "status_date": "2026-11-01T10:30:00",
        "stage_of_control": "being_held",
        "latitude": 50,
        "longitude": -100,
    }
    result = f.national(json.dumps([row, dict(row, fire_was_prescribed=1), {}]), T)
    assert result["partial"] and len(result["rows"]) == 1
    assert result["rows"][0]["status"] == "Being held"
    assert not result["rows"][0]["out"]
    with pytest.raises(TypeError):
        f.national("{}", T)
    with pytest.raises(ValueError):
        f.national('[{"not_a_record":true}]', T)


def test_south():
    iso = datetime.fromtimestamp(T, UTC).isoformat()
    body = f"""<feed xmlns="http://www.w3.org/2005/Atom"><updated>{iso}</updated>
    <entry><content><alert xmlns="urn:oasis:names:tc:emergency:cap:1.2">
    <status>Actual</status><scope>Public</scope><msgType>Alert</msgType><sent>{iso}</sent>
    <incidents>F-260101-001 South</incidents><info><event>Grass Fire</event>
    <parameter><valueName>IncidentName</valueName><value>South</value></parameter>
    <parameter><valueName>Status</valueName><value>Controlled</value></parameter>
    <area><circle>-35,138 0.0</circle></area></info></alert></content></entry></feed>""".encode()
    assert not f.south(body, T)["rows"][0]["out"]
    for src, dst in [(b"Actual", b"Test"), (b"Grass Fire", b"Rubbish"), (b"Alert", b"Cancel")]:
        assert not f.south(body.replace(src, dst), T)["rows"]
    with pytest.raises(ValueError):
        f.south(body, T + 11000)


def test_inpe_archived():
    day = datetime.fromtimestamp(T - DAY, UTC).strftime("%Y-%m-%d")
    opt = {
        "location": {"latitude": -10, "longitude": -60},
        "radius": 50,
        "inpe": True,
        "models": True,
    }
    assert day.replace("-", "") in f.context_urls(opt, T)["INPE"]
    raw = f"lat,lon,data_hora_gmt,satelite\n-10,-60,{day} 09:00:00,GOES-19\n-10,-60,{day} 10:00:00,NOAA-20"
    assert f.local_inpe(opt, f.inpe(raw.encode(), T))["count"] == 1
    assert "dust" not in urls("Global", opt)["Air"]
    assert "dust" in urls("Global", dict(opt, aerosols=True))["Air"]


def test_optional_station():
    opt = {
        "openaq_station": "13",
        "openaq_key": "fake",
        "location": {"latitude": 4, "longitude": 1},
        "radius": 30,
    }
    info = {
        "id": 13,
        "name": "Lab",
        "isMobile": False,
        "coordinates": opt["location"],
        "owner": {"name": "Owner"},
        "provider": {"name": "Agency"},
        "licenses": [{"name": "CC BY 4.0"}],
        "sensors": [{"id": 1, "parameter": {"name": "pm25", "units": "µg/m³"}}],
    }
    latest = [
        {
            "sensorsId": 1,
            "locationsId": 13,
            "value": 0,
            "datetime": {"utc": datetime.fromtimestamp(T, UTC).isoformat()},
        }
    ]
    assert "fake" not in str(f.context_urls(opt, T))
    assert f.station_report(opt, [info], latest, T)["value"] == 0
    for change in [
        {"isMobile": True},
        {"licenses": []},
        {"id": 14},
        {"coordinates": {"latitude": 5, "longitude": 1}},
        {"licenses": [{"name": "CC BY 4.0", "dateTo": "2000-01-01"}]},
    ]:
        with pytest.raises(ValueError):
            f.station_report(opt, [{**info, **change}], latest, T)
    with pytest.raises(ValueError):
        f.station_report(opt, [info], latest, T + 7201)


def test_activity():
    d = setup_watch().data
    d.update(
        history_health=[
            {"hour": T // 3600 - i, "limited": False, "feeds": 3} for i in range(1, 13)
        ],
        points=[
            {"source": "MODIS", "frp": power, "t": T - offset}
            for power, offset in [(10, 1), (20, 25000), (15, 400)]
        ],
    )
    result = cmd.comparisons(d, T)
    assert result["covered"]
    assert result["rows"][-1]["recent"] == {"count": 2, "peak": 15, "passes": 2}
    d["history_health"][0]["limited"] = True
    assert not cmd.comparisons(d, T)["covered"]


def test_review_label():
    d = {"summary": {"repeat": {"1,2": 5}}}
    cmd.set_label(d, "1,2", "Industrial")
    assert d["labels"] == {"1,2": "Industrial"}
    with pytest.raises(ValueError):
        cmd.set_label(d, "1,2", "Confirmed")
    cmd.set_label(d, "1,2", "")
    assert d["labels"] == {}


async def test_bands():
    rt = setup_watch()
    rt.opt.update(phones=[], remind=0)
    d = rt.data
    rt.dispatch = Mock()
    d.update(baselines=["US"], edges=[{"id": "US:0", "edge": 25, "feed": "US"}], edge_feeds=["US"])
    r = d["reports"][0]
    r.update(km=40, edge=25)
    await rt.check_alerts(T, True)
    assert d["zone_counts"] == [0, 0, 1]
    rt.dispatch.reset_mock()
    r["edge"] = 4
    d["edges"][0]["edge"] = 4
    await rt.check_alerts(T + 60, True)
    rt.dispatch.assert_any_call("edge_crossing")
    rt.dispatch.assert_any_call("zone_entry")
    assert d["zone_counts"] == [1, 0, 0]
    r["out"] = True
    await rt.check_alerts(T + 120, True)
    rt.dispatch.assert_any_call("watch_resolved")


async def test_exclusions_and_failed_call():
    rt = setup_watch()
    rt.opt.update(exclude_intelligence=rt.opt["phones"])
    await deliver(rt, "Event", ("a",), T, parts={"intelligence": "Event"})
    rt.hass.services.async_call.assert_not_awaited()
    rt.dispatch = Mock()
    rt.hass.services.async_call.side_effect = RuntimeError()
    await deliver(rt, "Alert", ("b",), T)
    rt.dispatch.assert_called_once_with("delivery_failed")


def test_cooldown():
    from custom_components.ha_fire_watch_global.alerts import advisory

    sent = {"device": {"zone:0:one": T}}
    notices = {"zone:0:one": "first"}
    assert not advisory({}, notices, sent, "device", T + 20)
    assert advisory({}, notices, sent, "device", T + 3600)
    assert advisory({}, notices, sent, "other", T + 20)
    assert advisory({}, {"zone:1:one": "second"}, sent, "device", T + 20)


def test_screen_performance():
    d = setup_watch().data
    d["outlook"] = [{}, {"t": T + 3600, "aligned": True}]
    cmd.performance(d, T)
    assert len(d["screens"]) == 1
    d["measurements"]["outdoor"] = [[T, 2], [T + 900, 4], [T + 3600, 30], [T + 4500, 28]]
    cmd.performance(d, T + 7200)
    assert d["coincidence"] == {"eligible": 1, "paired": 1, "rises": 1}


async def test_thirty_day_recovery():
    rt = setup_watch()
    rt.opt.update(phones=[], remind=0)
    rt.dispatch = Mock()
    for i in range(30 * 24):
        t = T + 3600 * i
        for key, meta in rt.data["health"].items():
            meta.update(at=t, stamp=t, error="Timeout" if key == "MODIS" and i % 24 == 1 else "")
        await rt.check_alerts(t, True)
    assert rt.data["failures"]["MODIS"]["count"] == 30
    assert len(rt.data["history_health"]) <= 169 and len(rt.data["journal"]) <= 40
    rt.dispatch.assert_any_call("source_lost")
    rt.dispatch.assert_any_call("source_recovered")
    rt.hass.services.async_call.assert_not_called()


def test_evidence_alerts_and_timing():
    rt = setup_watch()
    d = rt.data
    d["reports"] = []
    d.update(
        trend={}, room=[], outlook=[{"aligned": True}], measurements={"indoor": [], "outdoor": []}
    )
    baseline = {}
    cmd.transitions(d, rt.opt, T, {}, baseline, d)
    d.update(room=[{"key": "outdoor", "value": 48, "t": T + 50}])
    d["measurements"]["outdoor"] = [[T - 1750, 42], [T - 850, 44], [T + 50, 48]]
    state = {}
    assert {"outside_high", "evidence_overlap"} <= set(
        cmd.transitions(d, rt.opt, T + 60, baseline, state, d)
    )
    d["trend"] = {"t": T + 120, "rapid": True}
    assert cmd.transitions(d, rt.opt, T + 120, state, {}, d) == ["inside_after"]
