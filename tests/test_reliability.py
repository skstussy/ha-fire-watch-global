"""Reproduce the five v0.1.1 failures with synthetic feeds and fake services."""

from datetime import UTC
from unittest.mock import AsyncMock, Mock, patch

from custom_components.ha_fire_watch_global.core import LIMIT, SAT, evaluate, notice
from custom_components.ha_fire_watch_global.runtime import Watch

T = 1800000000


def watch():
    opt = {
        "name": "Test",
        "location": {"latitude": 10, "longitude": 100},
        "radius": 50,
        "zone": "UTC",
        "phones": ["mobile_app_test"],
        "sound": False,
        "quiet_start": 0,
        "quiet_end": 0,
        "alert_radius": 20,
        "models": True,
        "interval": 180,
    }
    hass = Mock()
    hass.services.async_call = AsyncMock()
    rt = Watch(hass, AsyncMock(), AsyncMock(), opt)
    rt.zone = UTC
    rt.next = T + 10800
    rt.data.update(
        health={
            key: {"at": T, "stamp": T, "error": "", "interval": 10800} for key in [*SAT, "Weather"]
        },
        points=[{"id": "a", "t": T, "source": "MODIS", "km": 9, "deg": 90}],
        Weather=[
            {"t": T + i * 3600, "wind_speed_10m": 20, "wind_direction_10m": angle}
            for i, angle in enumerate([0, 90, 0])
        ],
    )
    return rt


async def test_cached_hour_transition():
    rt = watch()
    with patch(
        "custom_components.ha_fire_watch_global.runtime.time",
        side_effect=[T, T, T + 3600, T + 3600, T + 3660, T + 3660],
    ):
        await rt.update()
        await rt.update()
        await rt.update()
    rt.client.fetch.assert_not_called()
    rt.hass.services.async_call.assert_awaited_once()
    assert rt.store.async_save.await_count == 2
    assert "Wind" in rt.hass.services.async_call.call_args.args[2]["message"]


def test_limit():
    rt = watch()
    d = rt.data
    d["limited"] = True
    d["points"] = [dict(d["points"][0], id=str(i)) for i in range(LIMIT)]
    state, msg = notice(d, {}, T, 0, rt.opt)
    assert state["ready"] and not msg and not evaluate(d, T)["coverage"]
    d["points"][0]["id"] = "different"
    assert notice(d, state, T + 60, 0, rt.opt)[1]


def test_cached_weather_error():
    rt = watch()
    rt.data["health"]["Weather"]["error"] = "HTTP 429"
    for t in (T, T + 3600):
        assert evaluate(rt.data, t)["smoke"] is None
        assert evaluate(rt.data, t)["wind"] is None


async def test_recovery():
    rt = watch()
    rt.opt["phones"].append("mobile_app_second")
    rt.hass.services.async_call.side_effect = [RuntimeError(), None, None, None]
    await rt.check_alerts(T, True)
    for i, status in enumerate(["Service error", "Service called"]):
        rt.data["points"][0]["id"] = str(i)
        await rt.check_alerts(T + 60 * (i + 1), True)
        assert rt.data["delivery"] == status
