"""Synthetic v1 upgrade, household, advisory and failure scenarios."""

import json
from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import AsyncMock, call

import pytest
from test_patch71 import T, item, prepared

from custom_components.ha_fire_watch_global import alerts, focus, readiness
from custom_components.ha_fire_watch_global.runtime import validate_history


def reading(t, value, kind="pm25", unit="µg/m³", restored=False):
    return SimpleNamespace(
        state=str(value),
        attributes={"device_class": kind, "unit_of_measurement": unit, "restored": restored},
        last_reported=datetime.fromtimestamp(t, UTC),
    )


async def test_ordered_exposure_and_room():
    rt = prepared()
    rt.opt.update(outdoor="sensor.garden", rooms=["sensor.den"])
    for minute, a, b in [(0, 5, 6), (15, 44, 6), (30, 47, 38), (45, 41, 39), (60, 41, 39)]:
        t = T + minute * 60
        rt.hass.states = {"sensor.garden": reading(t, a), "sensor.den": reading(t, b)}
        await rt.check_alerts(t, True)
        if minute <= 30:
            assert not rt.data["focus"]["possible"]
    assert rt.data["focus"]["possible"] == [{"index": 1, "lag": 900, "at": T + 1800}]
    assert rt.data["focus"]["attention"] == "priority"
    assert rt.data["room_quality"][1]["coverage"] == 3600
    assert rt.data["room_quality"][1]["elevated"] == 1800
    assert rt.dispatch.call_args_list.count(call("sustained_room")) == 2  # outside then inside
    for k in ("possible_infiltration", "room_elevated"):
        assert rt.dispatch.call_args_list.count(call(k)) == 1
    await rt.check_alerts(t + 1801, True)
    assert not rt.data["focus"]["possible"]


@pytest.mark.parametrize("gap,reverse", [(True, False), (False, True)])
def test_gaps_and_reversed_order(gap, reverse):
    d = prepared().data
    d["room_quality"] = [
        {"key": k, "status": "current", "value": 50} for k in ("outdoor", "indoor")
    ]
    a = [[T, 5], [T + 900, 50], [T + 1800, 50], [T + 2700, 50], [T + 3600, 50], [T + 4500, 50]]
    b = [[T, 5], [T + 900, 6], [T + 1800, 6], [T + 2700, 6], [T + 3600, 50], [T + 4500, 50]]
    if gap:
        del b[2:4]
    d["measurements"] = {"indoor": a if reverse else b, "outdoor": b if reverse else a}
    assert not focus.exposure(d, {}, T + 4500)[2]


async def test_equipment_priority_and_gaps():
    rt = prepared()
    rt.opt.update(alarms=["binary_sensor.test"], batteries=["sensor.battery"])
    rt.hass.states = {
        "binary_sensor.test": reading(T, "on", "smoke", None, True),
        "sensor.battery": reading(T, 10, "battery", "%"),
    }
    await rt.check_alerts(T, True)
    assert rt.data["focus"]["attention"] != "alarm"
    rt.hass.states["binary_sensor.test"] = reading(T + 30, "on", "gas", None)
    rt.data["health"]["MODIS"]["error"] = "offline"
    for delta in range(30, 4001, 60):
        await rt.check_alerts(T + delta, True)
    f = rt.data["focus"]
    assert f["equipment"][1]["status"] == "low"
    assert f["attention"] == "alarm" and f["gaps"] == ["MODIS"]
    for k in ("persistent_gap", "provider_degraded"):
        assert rt.dispatch.call_args_list.count(call(k)) == 1
    rt.hass.services.async_call.assert_not_called()


async def test_agency_lifecycle_missing_and_explicit_resolution():
    rt = prepared()
    r = dict(item(), edge=4)
    rt.data["reports"] = [r]
    for i, (edge, absent, resolved) in enumerate(
        [(4, False, False), (2, False, False), (None, True, False), (None, False, True)]
    ):
        r.update(
            edge=edge,
            missing=absent,
            out=resolved,
            seen=T + 60 * i,
            status="Reported" if not resolved else "Out",
        )
        await rt.check_alerts(T + i * 60, True)
        record = rt.data["lifecycles"][r["id"]]
        assert record["resolved"] == resolved
    assert record["closest"] == 2 and len(record["changes"]) == 4


@pytest.mark.parametrize(
    "mode,enabled",
    [
        ("home", True),
        ("away", True),
        ("monitor", False),
        ("holiday", False),
        ("sleep", False),
        ("high", True),
    ],
)
async def test_profile_heat(mode, enabled):
    rt = prepared()
    rt.opt["mode"] = mode
    await rt.check_alerts(T, True)
    rt.data["points"].append(dict(rt.data["points"][0], id="b", t=T + 60))
    await rt.check_alerts(T + 60, True)
    assert rt.hass.services.async_call.called == enabled
    replay = readiness.replay(rt.data["route_log"], rt.opt, {}, UTC, rt.device_numbers)
    assert (replay[0]["reason"] == "Would advise") == enabled
    assert alerts.allowed(rt.opt, "alarm") == (mode != "monitor")
    if mode == "high":
        assert "critical" not in str(rt.hass.services.async_call.call_args)


@pytest.mark.parametrize(
    "bad",
    [
        {"measurements": {"indoor": [[T, "9"]]}},
        {"points": [{}]},
        {"route_log": [{"key": "zone:9:bad", "paused": True, "t": T}]},
        {"room_samples": []},
        {"frames": [None]},
    ],
)
def test_bad_history(bad):
    with pytest.raises((TypeError, ValueError)):
        validate_history(bad)


async def test_restore_prior_release_and_backup():
    rt = prepared()
    rt.data["reports"] = [item()]
    await rt.check_alerts(T, True)
    old = json.loads(json.dumps(rt.store.async_save.call_args.args[0]))
    for key in ("lifecycles", "feed_streak"):
        old.pop(key)
    old["state"].pop("focus")
    old["state"].pop("degraded")
    restored = prepared()
    restored.store.async_load.return_value = old
    restored.hass.async_add_executor_job = AsyncMock(side_effect=lambda fn, *a: fn(*a))
    await restored.restore()
    await restored.check_alerts(T + 60, True)
    assert restored.data["points"][0]["id"] == "a"
    assert restored.device_numbers == rt.device_numbers
    restored.hass.services.async_call.assert_not_called()


def test_due_date_and_expiry():
    rt = prepared()
    d = rt.data
    d.update(
        room_quality=[],
        live_zones=set(),
        zone_counts=[0, 0, 0],
        brief={"facts": {}},
        outlook=[{"aligned": None}],
        regional_warning={"status": "Active", "expires": T + 60},
    )
    today = datetime.fromtimestamp(T, UTC).date().isoformat()
    state = {"readiness": {"coverage": []}}
    focus.monitor(d, rt.opt, {}, T, UTC, {}, state, d)
    rt.opt["maintenance"] = today
    d["regional_warning"] = {"status": "Unavailable or expired"}
    assert {"warning_expired", "maintenance_due"} <= set(
        focus.monitor(d, rt.opt, {}, T + 60, UTC, state, {"readiness": {"coverage": []}}, d)
    )


async def test_minimal_diagnostics():
    from custom_components.ha_fire_watch_global.diagnostics import (
        async_get_config_entry_diagnostics,
    )

    rt = prepared()
    rt.opt.update(openaq_key="privateKey", rooms=["sensor.secret"])
    rt.hass.states = {}
    await rt.check_alerts(T, True)
    doc = await async_get_config_entry_diagnostics(rt.hass, SimpleNamespace(runtime_data=rt))
    text = json.dumps(doc)
    for secret in [
        "privateKey",
        "latitude",
        "longitude",
        "mobile_app",
        "sensor.secret",
        "Test",
        "points",
    ]:
        assert secret not in text
    assert doc["room_inputs"] == 1


async def test_muted_wind_stays_on_display():
    rt = prepared()
    rt.data["points"][0].update(lat=10.01, lon=100.02)
    rt.opt.update(muted=["10.01,100.02"])
    await rt.check_alerts(T, True)
    await rt.check_alerts(T + 3600, True)
    assert rt.data["brief"]["facts"]["wind"]
    assert call("wind_window") not in rt.dispatch.call_args_list
    rt.hass.services.async_call.assert_not_called()


async def test_seven_days_of_live_ticks_and_backup_restart():
    rt = prepared()
    rt.opt.update(phones=[], rooms=["sensor.den"])
    rt.data.update(Weather=[], points=[])
    for minute in range(7 * 24 * 60):
        t = T + minute * 60
        if minute == 3 * 24 * 60:
            backup = json.loads(json.dumps(rt.store.async_save.call_args.args[0]))
            rt = prepared()
            rt.opt.update(phones=[], rooms=["sensor.den"])
            rt.data.update(Weather=[], points=[])
            rt.store.async_load.return_value = backup
            rt.hass.async_add_executor_job = AsyncMock(side_effect=lambda f, *a: f(*a))
            await rt.restore()
        if minute % 60 == 0:
            for source in rt.data["health"].values():
                source.update(at=t, stamp=t)
            rt.store.async_save.reset_mock()
        rt.hass.states = {"sensor.den": reading(t, 5 + minute % 5)}
        await rt.check_alerts(t, minute % 60 == 0)
    assert len(rt.data["room_samples"]["sensor.den"]) == 672
    assert rt.data["room_quality"][0]["days"] == 6
    assert len(rt.data["history_health"]) <= 169
    rt.hass.services.async_call.assert_not_called()
