"""Isolated checks for original forecasts and evidence reviews."""

from copy import deepcopy
from datetime import UTC, datetime
from types import SimpleNamespace

from test_lens import T, heat, sample
from test_patch171 import prepared

from custom_components.ha_fire_watch_global import events, pulse


async def test_frozen_wind_snapshot():
    rt, d = await prepared()
    d["points"] = [heat(15)]
    pulse.evaluate(rt, T, d)
    runs = d["book"]["review17"]["insights"]["review19"]["runs20"]
    before = deepcopy(runs[0])
    d["Weather"][0]["wind_speed_10m"] = 15
    pulse.evaluate(rt, T + 60, d)
    runs = d["book"]["review17"]["insights"]["review19"]["runs20"]
    assert runs[0] == before and runs[1]["inputs"] != before["inputs"]
    assert len(d["review19"]["paths20"]["a"]) == 5
    assert not rt.hass.services.async_call.called


def test_conditional_trajectory():
    point = heat(5)
    paths = events.paths(point, {T: sample(T, 25, 20)}, T, 30, 5)
    assert paths[0] and paths[1] and paths[2] == []
    assert paths[3][0] > paths[4][0]
    assert not any(events.paths(point, {}, T, 30, 5))


def test_reference_pair_coverage():
    h = {
        "controls": [[T // 3600, True, T, T + 3300]],
        "issued": [{"start": T + 86400, "end": T + 86400 + 900, "result": "rise"}],
    }
    samples = [
        [T + offset + i, v]
        for offset in (0, 86400)
        for i, v in [(-100, 8), (5, 8), (305, 9), (701, 14)]
    ]
    d = {"measurements": {"outdoor": samples}}
    result = events.matched(d, h, T + 90000)
    assert result["pairs"] == [[T + 86400, T + 86400 + 900, T, 8, True, 8, True]]
    h["issued"].append(h["issued"][0].copy())
    assert len(events.matched(d, h, T + 90000)["pairs"]) == 1
    samples.pop()
    assert not events.matched(d, h, T + 90000)["pairs"]


def test_channel_guard():
    s = SimpleNamespace(
        state="8",
        attributes={"unit_of_measurement": "µg/m³", "device_class": "pm25"},
        last_reported=datetime.fromtimestamp(T, UTC),
    )
    assert events.consent_channel(s, "indoor", T)
    assert not events.consent_channel(s, "alarms", T)
    assert not events.consent_channel(s, "outdoor", T - 15)
    s.attributes["restored"] = True
    assert not events.consent_channel(s, "indoor", T)
