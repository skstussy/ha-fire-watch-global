"""Regression coverage for local observations, replay, routing and recovery."""

from datetime import UTC, datetime
from types import SimpleNamespace

import pytest
from test_reliability import T, watch
from test_watch_recovery import item, setup_watch

from custom_components.ha_fire_watch_global.alerts import actions, previews, valid_path
from custom_components.ha_fire_watch_global.core import DAY
from custom_components.ha_fire_watch_global.evidence import archive_edges
from custom_components.ha_fire_watch_global.insight import (
    arrivals,
    capture,
    exposure,
    inspect_place,
    reference,
    station,
)


def wind(v, u, t=T):
    return SimpleNamespace(
        state=str(v),
        attributes={"unit_of_measurement": u},
        last_reported=datetime.fromtimestamp(t, UTC),
    )


@pytest.mark.parametrize(
    ("v", "unit", "expected"),
    [(10, "m/s", 36), (10, "mph", 16.09), (25, "km/h", 25), (4, "kn", 7.41)],
)
def test_station(v, unit, expected):
    opt = {"station_speed": "speed", "station_from": "bearing"}
    values = {"speed": wind(v, unit), "bearing": wind(360, "°")}
    assert station(opt, values, T) == {"at": T, "from": 0, "speed": expected}
    assert not station(opt, values, T + 901)
    for bad in (wind(10, "mph"), wind(361, "°"), wind(12, "°", T - 400), wind("nan", "°")):
        assert not station(opt, {**values, "bearing": bad}, T)


def test_transport():
    d = watch().data
    d["points"] = [dict(d["points"][0], t=T, deg=359, km=15)]
    d["Weather"] = [
        {"t": T + i * 3600, "wind_direction_10m": 1, "wind_speed_10m": 10} for i in range(2)
    ]
    assert arrivals(d, T) == [{"t": T + 3600, "count": 1}]
    d["Weather"][1]["wind_direction_10m"] = 140
    assert not arrivals(d, T)
    d["Weather"].pop()
    assert not arrivals(d, T)
    d["points"][0]["km"] = 4
    assert arrivals(d, T)
    d["health"]["Weather"]["error"] = "Failure"
    assert not arrivals(d, T)


def test_exposure_ignores_gaps():
    assert exposure([[T - 4500, 80], [T - 3600, 75], [T - 30, 80], [T, 5]], 35, T) == {
        "covered": 930,
        "above": 900,
        "threshold": 35,
    }


def test_frozen_outlook():
    d = watch().data
    d.update(outlook=[{"t": T + 3600, "pm": 13}])
    capture(d, {}, T)
    d.update(
        outlook=[{"t": T + 3600, "pm": 40}], room=[{"key": "outdoor", "value": 10, "t": T + 3700}]
    )
    capture(d, {}, T + 3700)
    assert d["verification"]["mae"] == 3
    assert d["verification"]["latest"]["saved"] == T
    assert d["verification"]["n"] == 1


def test_accelerated_replay_and_outages():
    d = watch().data
    d.update(
        retention=7,
        outlook=[],
        reports=[dict(item(), edge=2, rings=[[[100, 10], [100, 11], [101, 11]]], published=T)],
    )
    d["health"]["US boundary"] = d["health"]["Weather"].copy()
    for i in range(8 * 96):
        t = T + i * 900
        d["room"] = [{"key": "indoor", "value": 23, "t": t}]
        capture(d, {}, t)
        if i % 4 == 0:
            d["health"]["US boundary"].update(at=t, stamp=t, error="Outage" if i % 12 == 0 else "")
            d["frames"] = archive_edges(d, t)
    assert len(d["measurements"]["indoor"]) == 673
    assert len(d["frames"]) == 168
    assert any(f["limited"] for f in d["frames"])
    assert not d["frames"][-1]["limited"]
    assert d["frames"][0]["t"] == T + DAY


def test_signals_and_missing_edge():
    d = watch().data
    d.update(
        outlook=[{"aligned": False, "t": T, "pm": None}],
        edges=[{"feed": "Weather", "edge": 2.5}],
        room=[{"key": "outdoor", "t": T, "value": 42}],
    )
    state = {}
    assert not inspect_place(d, {}, {}, T, {}, state)
    assert d["nearest_edge"] == 2.5
    d["health"]["Weather"]["error"] = "offline"
    d["outlook"][0]["aligned"] = None
    next_state = {}
    assert not inspect_place(d, {}, {}, T, state, next_state)
    assert d["nearest_edge"] is None
    d["outlook"][0]["aligned"] = True
    assert inspect_place(d, {}, {}, T, next_state, {}) == ["wind_window", "particle_overlap"]


def test_paths_and_privacy():
    for path in ["https://example.org", "//example.org", "/foo?token", "/foo/../bar", "/foo#1"]:
        assert not valid_path(path)
    r = item()
    assert reference(r, "place") != reference(r, "other")
    assert reference(r) != reference(dict(r, edge=2))
    assert not actions({}, r)
    preview = previews(
        {
            "name": "A",
            "phones": ["mobile_app_private"],
            "ios": ["mobile_app_private"],
            "custom_sound": True,
            "exclude_official": ["mobile_app_private"],
        }
    )
    assert "private" not in str(preview)
    assert "official" in preview[0]["excluded"]
    assert preview[0]["alarm"]["push"]["sound"]["name"] == "FireWatch.wav"


async def test_notification_uri():
    rt = setup_watch()
    rt.opt.update(dashboard_path="/lovelace/fires")
    rt.data["reports"][0]["status"] = "Updated"
    await rt.check_alerts(T, True)
    msg = rt.hass.services.async_call.call_args.args[2]
    links = msg["data"]["actions"]
    assert len(links) == 3
    assert all(
        link["action"] == "URI" and link["uri"].startswith("/lovelace/fires?fwg=") for link in links
    )
    assert "US:0" not in str(links)
    assert links[-1]["uri"].endswith("view=review")
    assert not rt.data["watch"]["US:0"]["ack"]


async def test_storage_failure():
    rt = setup_watch()
    rt.store.async_save.side_effect = OSError()
    await rt.check_alerts(T, True)
    rt.hass.services.async_call.assert_not_called()
    assert rt.data["save_failures"] == 1
    assert rt.data["journal"][0]["kind"] == "Storage"


def test_forecast_shift_survives_gap():
    d = watch().data
    d["outlook"] = [{"aligned": i == 1, "pm": None, "t": T + 3600 * i} for i in range(3)]
    old = {}
    assert not inspect_place(d, {}, {}, T, {}, old)
    d["outlook"][1]["aligned"] = None
    temp = {}
    assert not inspect_place(d, {}, {}, T, old, temp)
    d["outlook"][1]["aligned"] = False
    d["outlook"][2]["aligned"] = True
    assert inspect_place(d, {}, {}, T, temp, {}) == ["window_shift"]
