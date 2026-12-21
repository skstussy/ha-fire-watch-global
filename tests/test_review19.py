"""Controlled property histories. No provider requests or real services."""

import json
from datetime import UTC
from types import SimpleNamespace

from test_lens import heat, sample
from test_patch171 import T, prepared

from custom_components.ha_fire_watch_global import alerts, pulse
from custom_components.ha_fire_watch_global import review19 as r


def test_hourly_breaks():
    p = heat()
    met = {T: sample(T, 25, 10), T + 3600: sample(T + 3600, 40, 12)}
    assert r.wind_support(p, met, T, 30, 5) == [1, "direction outside sector"]
    assert r.wind_support(p, met, T, 30, 5, -10) == [2, "forecast gap"]
    assert r.wind_support(p, met, T, 30, 5, 10)[0] == 0
    assert r.wind_support(p, met, T, 30, 10, 0, 0.9) == [0, "speed outside limits"]


async def test_window_explanation():
    rt, d = await prepared()
    d["points"] = [heat(15)]
    d["angle"] = 30
    pulse.evaluate(rt, T, d)
    assert len(d["review19"]["support"]["a"]) == 5
    d["Weather"][0]["wind_speed_10m"] = 12
    pulse.evaluate(rt, T + 60, d)
    assert "wind speed changed" in d["review19"]["shift"]["reasons"]
    d["health"]["Weather"]["error"] = "delayed"
    pulse.evaluate(rt, T + 120, d)
    shift = d["review19"]["shift"]
    assert not shift["next"] and "coverage" in shift["reasons"][0]
    assert not rt.hass.services.async_call.called


def test_dropout_and_battery_history():
    h = {}
    d = {
        "brief18": {"detectors": [{"status": "offline", "at": T}]},
        "focus": {"equipment": [{}, {"value": 82, "status": "reporting", "at": T}]},
    }
    opt = {"alarms": ["a"], "batteries": ["b"]}
    r.log_equipment(d, h, opt, T)
    d["brief18"]["detectors"][0].update(status="restored", at=T + 60)
    d["focus"]["equipment"][1].update(value=79, at=T + 60)
    r.log_equipment(d, h, opt, T + 60)
    assert [x[1] for x in h["equipment"]["batteries0"]["rows"]] == [82, 79]
    assert [x[1] for x in h["equipment"]["alarms0"]["rows"]] == ["offline", "restored"]
    r.log_equipment(d, h, {**opt, "alarms": ["new"]}, T + 100)
    assert len(h["equipment"]["alarms0"]["rows"]) == 1


def test_routing_record():
    rt = SimpleNamespace(
        data={"pulse": {"gaps": ["Wind"]}},
        zone=UTC,
        opt={
            "phones": ["mobile_app_private"],
            "radius": 25,
            "alert_radius": 5,
            "quiet_start": 23,
            "quiet_end": 6,
        },
    )
    alerts.trace(rt, T // 86400 * 86400, "heat", "Duplicate", 1)
    assert rt.data["decisions"][0]["context19"] == [25, 5, True, 1, ["Wind"]]
    assert "private" not in json.dumps(rt.data)


async def test_eight_days_twenty_properties():
    places = [await prepared() for _ in range(20)]
    for i, (rt, d) in enumerate(places):
        h = {}
        for k in range(193):
            now = T + k * 3600
            for meta in d["health"].values():
                meta.update(at=now, stamp=now, error="missing" if k == i + 24 else "")
            r.record(d, rt.opt, h, now, [])
        hours = h["review19"]["hours"]
        assert len(hours) == 168
        assert hours[str(T // 3600 + 192)] & 1
        if i:
            assert not hours[str(T // 3600 + 24 + i)] & 1
        assert not rt.hass.services.async_call.called
