"""Watchlist regressions with synthetic reports and a fake Companion target."""

from unittest.mock import AsyncMock

import pytest
from test_reliability import T, watch

from custom_components.ha_fire_watch_global import evidence as e
from custom_components.ha_fire_watch_global.regional import regional


def item(i=0, edge=None):
    return {
        "id": f"US:{i}",
        "name": f"Incident {i}",
        "agency": "US",
        "out": False,
        "level": "test",
        "status": "Reported",
        "point": [100, 10],
        "km": 0.0,
        "rings": [],
        "edge": edge,
        "missing": False,
        "seen": T,
        "date": T,
    }


def setup_watch(n=1):
    rt = watch()
    d = rt.data
    d.update(reports=[item(i) for i in range(n)], country="US")
    rt.opt.update(agency_alerts=True, remind=1)
    for k in ["US", "US boundary"]:
        d["health"][k] = {"at": T, "error": "", "interval": 3600, "stamp": T}
    for r in d["reports"]:
        e.change(d, "watch", r["id"], T)
        d["watch"][r["id"]]["at"] = T - 4000
    return rt


def test_late_geometry():
    d = setup_watch().data
    r = d["reports"][0]
    r["edge"] = 10
    assert not e.review(d, {}, T)[0]
    r["edge"] = 1
    assert e.review(d, {}, T + 1)[0]


def test_watched_resolution_survives_cap():
    d = setup_watch().data
    rows = [item(i) for i in range(1, 101)] + [dict(item(), out=True, status="Out")]
    regional(d, {"US:0": item()}, {"US": {"rows": rows}}, T)
    assert len(d["reports"]) == 100
    assert e.review(d, {}, T)[0] == ["Incident 0 · Out"]


@pytest.mark.parametrize(
    "edit", [{"missing": True}, {"expires": T}, {"status": "New"}, {"date": T + 1}]
)
def test_ack_specific(edit):
    d = setup_watch().data
    d["reports"][0].update(edit)
    with pytest.raises(ValueError):
        e.change(d, "ack", "US:0", T, e.revision(item()))


def test_boundary_version():
    d = setup_watch().data
    a, b = [[100, 10], [100, 11], [101, 10]], [[100, 10], [101, 10], [101, 11]]

    def update(rows):
        regional(d, {}, {"US": {"rows": [item()]}, "US boundary": {"rows": rows}}, T)
        return d["reports"][0]["rings"]

    old = dict(item(), date=T - 1, rings=[a])
    assert update([old, dict(item(), rings=[b]), dict(item(), rings=[b])]) == [b, b]
    assert not update([old])


def test_gap():
    d = setup_watch().data
    last = {"extra": {"edges": {"a": 8}}}
    for edges in [[], [{"id": "a", "edge": 2, "feed": "US boundary"}]]:
        d["edges"] = edges
        state = {}
        result = e.extra_events(d, T, last, state, {})
        last = state
    assert "perimeter_change" in result


async def test_batch():
    rt = setup_watch(6)
    rt.data["reports"][0]["status"] = "Changed"
    await rt.check_alerts(T, True)
    msg = rt.hass.services.async_call.call_args.args[2]["message"]
    assert "Changed" in msg and "Review" in msg and "+2 more" in msg


async def test_resolution_and_reminder():
    rt = setup_watch()
    rt.pending.add("resolved")
    await rt.check_alerts(T, True)
    msg = rt.hass.services.async_call.call_args.args[2]["message"]
    assert "resolution" in msg and "Incident 0" in msg


def test_gap_frame():
    frame = e.archive_edges({"reports": [], "health": {}}, T)[0]
    assert frame["limited"] and frame["unsupported"]


async def test_toggle():
    rt = setup_watch()
    await rt.save()
    rt.hass.async_add_executor_job = AsyncMock()
    for enabled in [False, True]:
        rt.opt["authorities"] = enabled
        rt.store.async_load.return_value = rt.store.async_save.call_args.args[0]
        rt.data["watch"] = {}
        await rt.restore()
        await rt.save()
        assert "US:0" in rt.data["watch"]
