"""Post-1.0 regression cases with synthetic states and no live recipients."""

from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import call

import pytest
from test_stable import T, prepared, reading

from custom_components.ha_fire_watch_global.readiness import room_stats


async def test_overlapping_and_reconnecting():
    rt = prepared()
    rt.opt.update(phones=[], outdoor="sensor.garden", rooms=["sensor.a", "sensor.b"])
    for i, values in enumerate(
        [(5, 5, 5), (42, 5, 5), (42, 42, 5), (42, 42, 42), (42, 42, 42), (42, 42, 42)]
    ):
        t = T + i * 900
        rt.hass.states = {
            k: reading(t, v)
            for k, v in zip(["sensor.garden", "sensor.a", "sensor.b"], values, strict=True)
        }
        await rt.check_alerts(t, True)
        if i in (3, 4):
            assert rt.data["focus"]["pair_indices"] == [i - 2]
    previous = rt.hass.states
    for n, states in enumerate([{}, previous], 1):
        rt.hass.states = states
        await rt.check_alerts(t + n * 60, False)
    assert rt.dispatch.call_args_list.count(call("possible_infiltration")) == 2
    assert rt.dispatch.call_args_list.count(call("sustained_room")) == 3
    rt.hass.services.async_call.assert_not_called()


@pytest.mark.parametrize("action", ["warning_cancelled", "warning_expired"])
async def test_warning_gap(action):
    rt = prepared()
    rt.opt.update(phones=[], meteoalarm="binary_sensor.test")

    def stamp(t):
        return datetime.fromtimestamp(t, UTC).isoformat()

    row = {
        "attribution": "MeteoAlarm",
        "awareness_type": "8",
        "onset": stamp(T - 1800),
        "expires": stamp(T + 180),
        "identifier": "W1",
        "event": "Forest fire",
    }
    end = (
        dict(row, status="Cancel", references="sender,W1,when")
        if action == "warning_cancelled"
        else None
    )
    for i, attrs in enumerate([row, None, end, end, end]):
        rt.hass.states = (
            {"binary_sensor.test": SimpleNamespace(state="on", attributes=attrs)} if attrs else {}
        )
        await rt.check_alerts(T + i * 60, True)
        if i == 1:
            assert rt.data["regional_warning"]["status"] != "Active"
    assert [k.args[0] for k in rt.dispatch.call_args_list if k.args[0].startswith("warning_")] == [
        action
    ]


async def test_old_alarm():
    rt = prepared()
    rt.opt.update(phones=[], alarms=["binary_sensor.test"])
    rt.hass.states = {"binary_sensor.test": reading(T - 3 * 86400, "on", "smoke", None)}
    await rt.check_alerts(T, True)
    assert rt.data["focus"]["attention"] == "priority"
    assert "last_alarm" in rt.data["focus"]["reasons"]


async def test_interrupted_coverage():
    rt = prepared()
    rt.data["health"]["MODIS"]["error"] = "offline"
    await rt.check_alerts(T, True)
    await rt.check_alerts(T + 86400, True)
    assert call("persistent_gap") not in rt.dispatch.call_args_list
    assert rt.data["focus"]["down"] == T + 86400


def test_recovery_needs_three_qualified_samples():
    rows = [[T - i * 86400 + j * 3600, 5 + 15 * j] for i in [3, 2, 1] for j in [0, 1]]
    rows += [[T + 300, 45], [T + 1200, 18], [T + 2100, 18], [T + 3000, 18]]
    for t in (3600, 4500, 5400):
        rows.append([T + t, 18])
        result = room_stats(rows, 18, T + t, UTC, 35)
        assert bool(result["returned"]) == (t == 5400)
