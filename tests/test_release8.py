"""Global history, monitoring and optional bridges. No external services."""

import json
from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock

from test_patch71 import T, item, prepared

from custom_components.ha_fire_watch_global import (
    alerts,
    analysis,
    command,
    international,
    monitoring,
)
from custom_components.ha_fire_watch_global.core import DAY


def stamp(t):
    return datetime.fromtimestamp(t, UTC).isoformat()


def test_year_rollover_and_coverage():
    d = prepared().data
    d["extended"] = True
    for i in range(380):
        now = T + i * DAY
        for m in d["health"].values():
            m.update(stamp=now, at=now)
        d["days"] = monitoring.context(d, [{"t": now, "lat": 10, "lon": 100}], now)
        d["days"][-1]["hours"] = list(range(24))
    assert len(d["days"]) == 365 and not d["days"][0]["sites"]
    assert sum(bool(a["sites"]) for a in d["days"]) == 30
    summary = analysis.calendar(d["days"], now, True)
    assert summary["week"] == summary["median"] == 7 and summary["weeks"] == 12
    d["days"][-2]["partial"] = True
    assert analysis.calendar(d["days"], now, True)["week"] is None
    short = analysis.calendar(d["days"], now, False)
    assert len(short["days"]) == 30 and short["median"] is None


async def test_migration_and_bounded_history():
    rt = prepared()
    await rt.check_alerts(T, True)
    previous = rt.store.async_save.call_args.args[0]
    for k in ["decisions", "control_screens"]:
        previous.pop(k)
    other = prepared()
    other.hass.async_add_executor_job = AsyncMock(side_effect=lambda fn, *args: fn(*args))
    other.store.async_load.return_value = previous
    await other.restore()
    assert other.data["decisions"] == []
    for i in range(300):
        alerts.trace(other, T + i, "demo", "Quiet hours")
    assert len(other.data["decisions"]) == 200
    assert other.data["decisions"][0]["t"] == T + 100


def test_measured_lag_gap_and_duration():
    d = {
        "threshold": 35,
        "measurements": {
            "outdoor": [[T, 3], [T + 900, 40], [T + 1800, 50]],
            "indoor": [[T, 10], [T + 900, 15], [T + 1800, 40]],
        },
    }
    res = analysis.particles(d, 35)
    assert res["outdoor"]["seconds"] == 900 and res["indoor"]["seconds"] == 0
    assert res["pairs"] == [{"t": T + 1800, "lag": 900}]
    d["measurements"]["indoor"][-1][0] = T + 4000
    assert not analysis.particles(d, 35)["pairs"]


def test_unaligned_freeze():
    d = prepared().data
    d["outlook"] = [{}, {"t": T + 3600, "aligned": False}]
    command.performance(d, T)
    d["outlook"][1]["aligned"] = True
    command.performance(d, T)
    assert not d["screens"]
    d["measurements"]["outdoor"] = [[T, 10], [T + 900, 8], [T + 3600, 50], [T + 4500, 40]]
    command.performance(d, T + 7200)
    assert d["control"] == {"eligible": 1, "paired": 1, "rises": 1}


def test_station_candidates():
    opt = {
        "location": {"latitude": 10.123, "longitude": 100.567},
        "radius": 30,
        "openaq_key": "example",
        "discover": True,
    }
    url = international.context_urls(opt, T)["Discovery"]
    assert "example" not in url and "10.12,100.57" in url and "radius=25000" in url
    row = {
        "id": 19,
        "name": "Mock",
        "coordinates": opt["location"],
        "provider": {"name": "Demo"},
        "licenses": [{"name": "CC BY"}],
        "datetimeLast": {"utc": stamp(T)},
        "isMobile": False,
        "sensors": [{"parameter": {"name": "pm25", "units": "µg/m³"}}],
    }
    assert (
        len(
            international.discover(
                opt,
                [
                    row,
                    dict(row, isMobile=True),
                    {},
                    dict(row, datetimeLast={"utc": stamp(T - 10 * DAY)}),
                ],
                T,
            )
        )
        == 1
    )


def test_fwi_and_meteoalarm():
    obj = SimpleNamespace(
        attributes={"forecast": [{"datetime": stamp(T + 3600), "fwi": 12.5}]},
        last_updated=datetime.fromtimestamp(T, UTC),
        state="on",
    )
    states = {"forecast": obj}
    assert analysis.forecast(states, "forecast", T)["rows"] == [[T + 3600, 12.5]]
    for bad in ["nan", -1, True]:
        obj.attributes["forecast"][0]["fwi"] = bad
        assert analysis.forecast(states, "forecast", T) == {"rows": []}
    obj.attributes = {
        "attribution": "Information provided by MeteoAlarm",
        "awareness_type": "8; forest-fire",
        "effective": stamp(T),
        "expires": stamp(T + 600),
        "headline": "Demo",
    }
    assert analysis.regional_warning(states, "forecast", T)["headline"] == "Demo"
    for attr in (
        {"status": "Test"},
        {"expires": stamp(T)},
        {"effective": "2026-12-12"},
        {"awareness_type": "2; snow"},
    ):
        edited = SimpleNamespace(state="on", attributes={**obj.attributes, **attr})
        assert "headline" not in analysis.regional_warning({"id": edited}, "id", T)


async def test_per_zone_watch_and_reasons():
    rt = prepared()
    target = rt.opt["phones"][0]
    rt.opt.update(watched_only=[target], cooldown_inner=10)
    await rt.check_alerts(T, True)
    rt.data["reports"] = [item(4)]
    await rt.check_alerts(T + 60, True)
    assert rt.data["decisions"][-1]["result"] == "Unwatched incident"
    rt.hass.services.async_call.assert_not_called()
    key = "zone:0:US:4"
    sent = {target: {key: T}}
    assert alerts.decision(rt.opt, key, sent, target, T + 599, ["US:4"]) == "Cooldown"
    assert not alerts.decision(rt.opt, key, sent, target, T + 600, ["US:4"])
    rt.opt["exclude_inner"] = [target]
    assert alerts.decision(rt.opt, key, sent, target, T + 600, ["US:4"]) == "Zone excluded"
    assert target not in str(rt.data["decisions"])


def test_locales():
    def keys(d):
        return {k: keys(v) for k, v in d.items()} if isinstance(d, dict) else True

    path = Path("custom_components/ha_fire_watch_global")
    original = keys(json.loads((path / "strings.json").read_text(encoding="utf8")))
    for lang in ["en", "es", "pt-BR"]:
        assert (
            keys(json.loads((path / f"translations/{lang}.json").read_text(encoding="utf8")))
            == original
        )


def test_private_incident_priority():
    import pytest

    phones = ["mobile_app_a", "mobile_app_b"]
    watch = {"US:4": {}}
    alerts.route_watch(watch, "US:4", phones, [1], 0, 15)
    assert (
        alerts.decision({}, "zone:1:US:4", {}, phones[0], T, watch) == "Outside incident priority"
    )
    assert alerts.decision({}, "zone:0:US:4", {}, phones[1], T, watch) == "Incident excluded"
    summary = alerts.visible_watch({"watch": watch, "targets": phones[::-1]})
    assert "mobile_app" not in str(summary) and summary["US:4"]["route"]["numbers"] == [2]
    with pytest.raises(ValueError):
        alerts.route_watch(watch, "US:4", phones, [0], 0, 0)
