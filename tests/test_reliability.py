"""Reproduce the five v0.1.1 failures with synthetic feeds and fake services."""

from datetime import UTC
from unittest.mock import AsyncMock, Mock, call, patch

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
    assert rt.store.async_save.await_count == 3  # baseline, pre-send and outcome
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


async def test_independent_baselines():
    rt = watch()
    d = rt.data
    d["health"]["NOAA-20"]["error"] = "offline"
    d["health"]["Air"] = dict(d["health"]["Weather"])
    d["Air"] = [{"t": T + 3600 * i, "pm2_5": 6} for i in range(24)]
    rt.dispatch = Mock()
    await rt.check_alerts(T, True)
    d["points"][0]["id"] = "new"
    d["Air"][1]["pm2_5"] = 70
    await rt.check_alerts(T + 120, True)
    rt.dispatch.assert_any_call("nearby")
    rt.dispatch.assert_any_call("particles")
    rt.dispatch.reset_mock()
    d["health"]["NOAA-20"]["error"] = ""
    d["points"].append(dict(d["points"][0], id="old", source="NOAA-20"))
    await rt.check_alerts(T + 180, True)
    assert rt.dispatch.call_args_list == [call("coverage"), call("source_recovered")]


async def test_automation_during_store_failure():
    rt = watch()
    await rt.check_alerts(T, True)
    rt.dispatch = Mock()
    rt.store.async_save.side_effect = [OSError(), None, None]
    rt.data["points"][0]["id"] = "new"
    await rt.check_alerts(T + 60, True)
    rt.dispatch.assert_called_once_with("nearby")
    await rt.check_alerts(T + 120, False)
    assert not rt.data["storage_error"]
    assert rt.dispatch.call_args_list == [call("nearby"), call("storage_recovered")]
    rt.hass.services.async_call.assert_awaited_once()
    assert "delayed" in rt.hass.services.async_call.call_args.args[2]["message"]


async def test_rearm_with_full_history():
    rt = watch()
    rt.dispatch = Mock()
    rt.data["limited"] = True
    rt.opt.update(activity=2, inner=10)
    rt.data["points"].append(dict(rt.data["points"][0], id="second"))
    await rt.check_alerts(T, True)
    points = rt.data["points"]
    rt.data["points"] = []
    await rt.check_alerts(T + 60, True)
    rt.data["points"] = points
    await rt.check_alerts(T + 120, True)
    rt.dispatch.assert_any_call("activity")
    rt.dispatch.assert_any_call("proximity")


async def test_cached_satellite_excluded():
    rt = watch()
    rt.data["health"]["MODIS"]["error"] = "timeout"
    await rt.check_alerts(T, True)
    assert rt.data["outlook"][1]["aligned"] is None
    assert evaluate(rt.data, T + 3600)["smoke"] is None
    assert rt.data["history_health"][0]["feeds"] == 2


async def test_hour_revision():
    rt = watch()
    await rt.check_alerts(T, True)
    rev = rt.revision
    await rt.check_alerts(T + 3600, False)
    assert rt.revision > rev


async def test_quiet_advisories_do_not_disable_local_triggers():
    rt = watch()
    rt.data["paused"] = T + 600
    await rt.check_alerts(T, True)
    rt.dispatch = Mock()
    rt.data["points"][0]["id"] = "new"
    await rt.check_alerts(T + 60, True)
    rt.dispatch.assert_any_call("nearby")
    rt.hass.services.async_call.assert_not_called()
    assert rt.store.async_save.call_args.args[0]["paused"] == T + 600


async def test_invalid_history_not_overwritten():
    import pytest

    rt = watch()
    rt.hass.async_add_executor_job = AsyncMock(return_value=UTC)
    rt.store.async_load.return_value = {
        "identity": rt.identity,
        "state": {},
        "points": [],
        "limited": False,
        "frames": "corrupt",
    }
    with pytest.raises(TypeError):
        await rt.restore()
    rt.store.async_save.assert_not_called()
