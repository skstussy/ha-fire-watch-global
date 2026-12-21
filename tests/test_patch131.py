"""Regression coverage for forecast timing, alert continuity and saved evidence."""

from unittest.mock import call

import pytest
from test_perspective import T, item, reading, setup, setup_watch

from custom_components.ha_fire_watch_global.investigation import journal
from custom_components.ha_fire_watch_global.runtime import validate_history


@pytest.mark.parametrize("before,after,count", [([1, 2], [0, 1, 2], 1), ([36, 37], [1, 36, 37], 0)])
async def test_window_identity(before, after, count):
    r = setup()
    for i, active in enumerate([before, after, after]):
        for h, row in enumerate(r.data["Weather"]):
            row["wind_direction_10m"] = 90 if h in active else 0
        await r.check_alerts(T + i * 60, True)
    assert r.dispatch.call_args_list.count(call("window_earlier")) == count


@pytest.mark.parametrize(
    "samples,count", [([9, None, 50], 1), ([9, 18.996], 0), ([9, 19, None, 19], 1)]
)
async def test_crossing(samples, count):
    r = setup()
    for i, pm in enumerate(samples):
        if pm is None:
            r.hass.states.pop("sensor.air")
        else:
            r.hass.states["sensor.air"] = reading(T + i * 60, pm)
        await r.check_alerts(T + i * 60, True)
    assert r.dispatch.call_args_list.count(call("forecast_exceeded")) == count


async def test_station_dropout():
    r = setup()
    for i, v in enumerate([0, 90, None, 90]):
        if v is None:
            r.hass.states.pop("sensor.from")
        else:
            r.hass.states["sensor.from"] = reading(T + i * 60, v, "wind_direction", "°")
        await r.check_alerts(T + i * 60, True)
    assert r.dispatch.call_args_list.count(call("wind_disagreement")) == 1


async def test_both_locations():
    a, b = setup(), setup()
    b.client = a.client
    for i in range(3):
        for r in [a, b]:
            r.data["reports"] = [item()]
            await r.check_alerts(T + i * 60, True)
    assert all(r.dispatch.call_args_list.count(call("shared_report")) == 1 for r in (a, b))


async def test_between_runs():
    r = setup()
    r.opt.update(purifiers=["fan.one"], rooms=["sensor.pm"])
    for i, (st, v) in enumerate(
        [("off", 20), ("on", 10), ("on", 12), ("off", 14), ("on", 80), ("on", 80), ("off", 90)]
    ):
        r.hass.states["fan.one"] = reading(T + i * 60, st, "fan", None)
        r.hass.states["sensor.pm"] = reading(T + i * 60, v)
        await r.check_alerts(T + i * 60, True)
    summary = r.data["review"]["devices"][0]["summary"][0]["sessions"]
    assert [row[3] for row in summary] == [-6, 76]


async def test_shortened_digest():
    r = setup_watch(5)
    r.opt.update(remind=0, group_alerts=True)
    await r.check_alerts(T, True)
    for e in r.data["reports"]:
        e.update(status="Changed", date=T + 60, seen=T + 60)
    await r.check_alerts(T + 60, True)
    log = {
        a["event"]: a["result"] for a in r.data["decisions"] if a["event"].startswith("official ·")
    }
    assert [log["official · US:" + str(i)] for i in range(5)] == [
        "Digest · Service accepted"
    ] * 3 + ["Digest · Details omitted"] * 2


@pytest.mark.parametrize("v", [[], [None, 0, 1], [1, 0, 0], ["x", 2, 3]])
def test_corrupt_score(v):
    with pytest.raises(TypeError):
        validate_history({"book": {"scores": {str(T): v}}})


async def test_late_reading():
    r = setup()
    await r.check_alerts(T, True)
    d = r.data
    d["measurements"]["outdoor"] = [[T, 9], [T + 900, 9], [T + 1800, 9]]
    journal(d, T + 3600)
    assert d["book"]["scores"][str(T)][0] == 0
    d["measurements"]["outdoor"].append([T + 3540, 49])
    d["predictions"][0]["pm"] = 100
    journal(d, T + 3660)
    assert d["book"]["scores"][str(T)][0] == -10
