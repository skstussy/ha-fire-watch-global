"""Tracking, model separation, global aggregation, escalating alerts and history."""

import json
from copy import deepcopy
from datetime import UTC
from pathlib import Path
from unittest.mock import AsyncMock, Mock

import pytest

from custom_components.ha_fire_watch_global.core import DAY, SAT, forecast, notice
from custom_components.ha_fire_watch_global.intelligence import (
    changes,
    outlook,
    tracks,
    weather_log,
    world_cells,
)
from custom_components.ha_fire_watch_global.runtime import Watch

T = 1800000000


def point(n, t=T, lat=0, lon=179.999, source="MODIS"):
    return {"t": t, "lat": lat, "lon": lon, "source": source, "id": str(n), "deg": 350, "km": 3}


def scene():
    return {
        "limited": False,
        "health": {
            k: {"at": T, "stamp": T, "interval": 3600, "error": ""}
            for k in [*SAT, "Weather", "Air"]
        },
        "Weather": [
            {"t": T + 3600 * i, "wind_direction_10m": 10 if i == 2 else 100, "wind_speed_10m": 12}
            for i in range(24)
        ],
        "Air": [{"t": T + 3600 * i, "pm2_5": 45 if i == 1 else 8} for i in range(24)],
        "points": [point(1)],
    }


def test_anchor_date_line_restart():
    rows = tracks([point(2, T + 60, lon=-179.999, source="NOAA-21"), point(1)])
    assert rows[0]["group"] == rows[1]["group"]
    restored = json.loads(json.dumps(rows))
    rows = tracks([point(3, T + 120), *restored])
    assert rows[0]["group"] == restored[0]["group"]
    assert tracks([point(4, T + 45000), *rows])[0]["group"] != rows[0]["group"]
    assert tracks([point(5, T + 120, lat=1), *rows])[0]["group"] != rows[0]["group"]


def test_world_bins():
    assert world_cells(
        [(T, 90, 180), (T, -90, -180), (T, 89, 179), (T - DAY, 0, 1), (T + 10, 1, 2)], T
    ) == [[89, 179, 2], [-89, -179, 1]]


def test_polar_groups():
    rows = tracks([point(2, T + 3600, 89.999, 45), point(1, T, 89.999, -45)])
    assert rows[0]["group"] == rows[1]["group"]


def test_conditional_hourly():
    data = scene()
    rows = outlook(data, T)
    assert len(rows) == 48 and rows[2]["aligned"] and not rows[1]["aligned"]
    assert rows[1]["pm"] == 45 and rows[2]["pm"] == 8
    data["Weather"][2]["wind_speed_10m"] = 2
    assert not outlook(data, T)[2]["aligned"]
    data["health"]["Weather"]["error"] = "invalid"
    assert all(r["aligned"] is None for r in outlook(data, T))
    assert outlook(data, T)[1]["pm"] == 45


def test_history():
    data = scene()
    data["archive"] = [{"t": T - 7 * DAY - 1}, {"t": T - 3600}]
    archive = weather_log(data, T)
    assert [r["t"] for r in archive] == [T - 3600, T]
    data["health"]["Weather"]["error"] = "failed"
    data["archive"] = archive
    assert weather_log(data, T) == archive


def test_threshold_edges():
    d = scene()
    d["outlook"] = outlook(d, T)
    cfg = {"alert_radius": 20, "quiet_start": 0, "quiet_end": 0, "activity": 2}
    baseline = {
        "ready": True,
        "flags": {
            k: False for k in ["activity", "particles", "proximity", "outlook", "gap", "alignment"]
        },
    }
    d["points"].append(point(2))
    state, _ = notice(d, baseline, T, 12, cfg)
    fired = changes(d, T, cfg, baseline, state)
    assert set(fired) == {"activity", "proximity", "nearby", "particles", "outlook"}
    state2, _ = notice(d, state, T, 12, cfg)
    assert changes(d, T, cfg, state, state2) == []
    d["health"]["MODIS"]["error"] = "timeout"
    assert "gap" in changes(d, T, cfg, state, deepcopy(state))


def test_model_window():
    h = {"time": [T + 3600 * i for i in range(72)], "pm2_5": [8] * 72, "pm10": [11] * 72}
    assert len(forecast({"hourly": h}, "Air", T + 23 * 3600, 27)) == 27
    h["time"][46] += 10
    with pytest.raises(ValueError):
        forecast({"hourly": h}, "Air", T + 23 * 3600, 27)


def test_user_interface_keys():
    root = Path("custom_components/ha_fire_watch_global")
    en, es = [
        json.loads((root / f"translations/{lang}.json").read_text(encoding="utf8"))
        for lang in ["en", "es"]
    ]
    assert (
        en["config"]["step"]["user"]["data"].keys() == es["config"]["step"]["user"]["data"].keys()
    )
    assert len(en["triggers"]) == 120 and en["triggers"].keys() == es["triggers"].keys()


async def test_dispatch_quiet_hours():
    h = Mock()
    h.services.async_call = AsyncMock()
    opt = {
        "location": {"latitude": 0, "longitude": 179.9},
        "zone": "UTC",
        "name": "Test",
        "radius": 50,
        "models": True,
        "alert_radius": 20,
        "phones": ["mobile_app_test"],
        "escalation": True,
        "quiet_start": 0,
        "quiet_end": 23,
        "sound": False,
    }
    rt = Watch(h, Mock(), AsyncMock(), opt)
    rt.zone = UTC
    rt.dispatch = Mock()
    rt.data.update(scene())
    rt.data["points"] = []
    await rt.check_alerts(T, True)
    rt.data["points"] = [point(1)]
    await rt.check_alerts(T + 120, True)
    rt.dispatch.assert_any_call("outlook")
    h.services.async_call.assert_not_called()


def test_user_wind_thresholds():
    d = scene()
    d["angle"] = 10
    assert outlook(d, T)[2]["aligned"] is False
    d.update(angle=25, wind_min=15)
    assert outlook(d, T)[2]["aligned"] is False
    d["wind_min"] = 5
    assert outlook(d, T)[2]["aligned"] is True
