"""Local evidence contracts for the 1.8 release."""

import json
from datetime import UTC, datetime
from types import SimpleNamespace

from test_lens import T, heat, sample
from test_patch171 import prepared

from custom_components.ha_fire_watch_global import briefing as b
from custom_components.ha_fire_watch_global import pulse


def test_recovery():
    h = {}
    state = SimpleNamespace(
        attributes={"device_class": "gas"}, state="off", last_updated=datetime.fromtimestamp(T, UTC)
    )

    def step(t, s=state):
        return b.readiness({"gas": s}, ["gas"], h, t)[0]["status"]

    assert step(T, None) == "starting"
    assert step(T + 1) == "awaiting report"
    state.last_updated = datetime.fromtimestamp(T + 2, UTC)
    assert step(T + 2) == "restored"
    assert step(T + 60) == "current"
    assert step(T + 63, None) == "offline"
    assert step(T + 100) == "awaiting report"
    assert step(T + 90000) == "delayed"


async def test_frozen_revisions_and_sensitivity():
    rt, d = await prepared()
    p = dict(heat(15), deg=25)
    d.update(
        points=[p],
        angle=30,
        room_quality=[{"key": "outdoor", "at": T, "value": 3, "status": "current"}],
    )
    pulse.evaluate(rt, T, d)
    row = d["brief18"]
    assert row["sensitivity"][1][0] is None
    assert row["sensitivity"][1][1] > T
    case = row["review"]["cases"][0]
    d["Weather"] = [sample(T + i * 3600, 20, 60) for i in range(6)]
    pulse.evaluate(rt, T + 60, d)
    assert case["start"] > case["revisions"][0][1]
    pulse.evaluate(rt, case["end"] + 1, d)
    assert case["result"] == "excluded"
    assert not rt.hass.services.async_call.called


def test_comparison_requires_full_control():
    d = {
        "pulse": {"score": {"last": []}, "gaps": [], "wind_status": "current"},
        "measurements": {"outdoor": [[T, 9], [T + 1200, 16], [T + 2900, 12]]},
    }
    h = {"issued": [{"result": "rise", "start": T - 86400, "base": 10}]}
    for delta in (0, 900, 1800, 2700):
        b.matching(d, h, T + delta, [])
    assert b.matching(d, h, T + 3600, [])["controls"] == [1, 1]
    d["pulse"]["gaps"] = ["Wind"]
    assert b.matching(d, {}, T, [])["controls"] == [0, 0]


def test_change_identity_and_resolution():
    p = b.correction({}, heat(), T)
    assert b.correction(p, heat(), T + 60)["received"] == T
    q = b.correction(p, dict(heat(), conf="high"), T + 120)
    assert q["before"]["received"] == T and q["corrected"] == T + 120
    h = {}
    r = {"id": "a", "agency": "X", "status": "reported", "missing": False, "out": False}
    d = {"health": {}, "reports": [r]}
    b.journal(d, h, T)
    r.update(missing=True)
    _, rows = b.journal(d, h, T + 60)
    assert len(rows) == 2 and rows[-1][6] and not rows[-1][5]
    r.update(missing=False, out=True, status="resolved")
    assert b.journal(d, h, T + 120)[1][-1][5]


def test_monitor_reports_and_missing_channels():
    v = {"channel": "pm25", "quality": "Reporting", "unit": "µg/m³", "at": T}
    d = {"evolution": {"channels": [{"slot": 1, "values": [v, dict(v, channel="unmapped")]}]}}
    h = {}
    for now in (T, T + 60, T + 120):
        rows = b.cadence(d, h, now)
        assert rows[0][4:6] == [1, 167] and rows[1][4] == 0
    v["at"] = T + 240
    assert b.cadence(d, h, T + 240)[0][-1] == 240
    assert b.cadence(d, h, T + 7 * 86400)[0][4:6] == [0, 168]
    json.dumps(h)


def test_pairs_and_matched_runs():
    values = [4, 4, 24, 4, 4] * 3
    rows = [[T + i * 900, v] for i, v in enumerate(values)]
    d = {"room_samples": {"x": rows, "y": rows}, "evolution": {"sessions": []}}
    assert b.room_pairs(d, {"rooms": ["x", "y"]}, T + 18000)[0][-3:] == [3, 0, [0, 0]]
    for i in range(4):
        d["evolution"]["sessions"].append(
            {
                "fan": 0,
                "index": 1,
                "outdoor": 12,
                "start": T + i * 600,
                "end": T + (i + 1) * 600,
                "before": 25,
                "pct": 10,
                "wh": 2 if i else None,
            }
        )
    a = b.matched_runs(d, {"speed": {"0": [[T, 40, T + 2400]]}})[0]
    assert a[5:] == [4, 1, 60, 5]
    assert not b.matched_runs(d, {})
