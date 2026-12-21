"""Evidence and recovery cases from the version 1.9 review."""

from test_lens import T, heat, sample

from custom_components.ha_fire_watch_global import briefing
from custom_components.ha_fire_watch_global import review19 as review


def test_forecast_transitions():
    h = {}
    d = {
        "points": [heat()],
        "Weather": [sample()],
        "lens": {"full": True},
        "pulse": {"wind_status": "current"},
    }
    w = {"origin": "a", "point": "a", "start": T + 1200, "end": T + 3600, "at": T}
    review.compare_paths(d, [w], h, T)
    w["end"] += 1800
    review.compare_paths(d, [w], h, T + 1)
    assert h["shift"]["next"] == [T + 1200, T + 5400]
    d["pulse"]["wind_status"] = "missing"
    review.compare_paths(d, [], h, T + 2)
    assert not h["shift"]["next"]
    d["pulse"]["wind_status"] = "current"
    review.compare_paths(d, [w], h, T + 3)
    review.compare_paths(d, [w], h, T + 4)
    assert h["shift"] == {
        "prior": [],
        "next": [T + 1200, T + 5400],
        "at": T + 3,
        "reasons": ["conditional window restored"],
    }


def test_retain_hardware():
    d = {
        "brief18": {"detectors": [{"status": "current", "at": T}] * 2},
        "focus": {"equipment": [{}, {}, {"status": "reporting", "value": 99, "at": T}]},
    }
    h = {}
    opt = {"alarms": ["a", "b"], "batteries": ["c"]}
    review.log_equipment(d, h, opt, T)
    review.log_equipment(d, h, dict(opt, alarms=["b", "a"]), T + 20)
    assert h["equipment"]["alarms0"] == {"id": "b", "rows": [[T, "current", T]]}
    h.update(lead={"at": T}, hours={"1": 9})
    briefing.remap({"review19": h}, [None] * 18, [None] * 9 + [True] + [None] * 8)
    assert h["hours"] == {"1": 9} and "lead" not in h
    assert h["equipment"]["batteries0"]["rows"] == [[T, 99, T]]
