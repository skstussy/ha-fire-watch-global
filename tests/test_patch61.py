"""Regression cases for incident geometry, revisions and deferred delivery."""

import pytest
from test_watch_recovery import T, item, setup_watch

from custom_components.ha_fire_watch_global import evidence as e
from custom_components.ha_fire_watch_global.insight import reference
from custom_components.ha_fire_watch_global.regional import geometry, regional, shapes, stamp

NEAR = [[100.01, 10], [100.02, 10], [100.01, 10.02], [100.01, 10]]
FAR = [[100.25, 10], [100.35, 10], [100.35, 10.2], [100.25, 10]]


def test_nearest_in_last_part():
    _, rings = shapes({"type": "MultiPolygon", "coordinates": [[FAR]] * 150 + [[NEAR]]})
    distance, drawn, partial = geometry(10, 100, rings)
    assert len(rings) == 151 and distance == 1.1 and partial and NEAR in drawn
    detailed = FAR[:1] * 500 + NEAR + FAR
    assert geometry(10, 100, [detailed])[0] <= 1.1


def test_tracked_resolution():
    d = setup_watch().data
    regional(d, {}, {"US": {"rows": [item()]}}, T)
    out = dict(item(), point=[100.6, 10], out=True, status="Out", date=T + 1)
    assert "resolved" in regional(d, {"US:0": d["reports"][0]}, {"US": {"rows": [out]}}, T + 1)
    assert d["reports"][0]["out"]


async def test_suspended_watch_alert_once():
    rt = setup_watch()
    rt.store.async_save.side_effect = [OSError(), None, None]
    rt.data["reports"][0]["status"] = "Revised"
    await rt.check_alerts(T, True)
    rt.hass.services.async_call.assert_not_called()
    await rt.check_alerts(T + 60, False)
    await rt.check_alerts(T + 120, True)
    rt.hass.services.async_call.assert_awaited_once()
    assert "Revised" in rt.hass.services.async_call.call_args.args[2]["message"]


@pytest.mark.parametrize("delay", [60, 1000])
async def test_pause_or_expiry(delay):
    rt = setup_watch()
    rt.store.async_save.side_effect = [OSError(), None]
    await rt.check_alerts(T, True)
    if delay == 60:
        rt.data["paused"] = T + 120
    await rt.check_alerts(T + delay, False)
    rt.hass.services.async_call.assert_not_called()


def test_boundary_gap():
    d = setup_watch().data
    r = d["reports"][0]
    r.update(edge=8)
    e.review(d, {}, T)
    r.update(status="New", edge=None)
    assert e.review(d, {}, T + 1)[0]
    e.change(d, "ack", r["id"], T + 2, e.revision(r))
    r["edge"] = 1
    assert e.review(d, {}, T + 3)[0]


async def test_changed_link_first():
    rt = setup_watch(2)
    rt.opt["dashboard_path"] = "/lovelace/fire"
    r = rt.data["reports"][1]
    r.update(status="Changed")
    await rt.check_alerts(T, True)
    msg = rt.hass.services.async_call.call_args.args[2]
    assert "Review" in msg["message"] and reference(r) in msg["data"]["actions"][0]["uri"]


def test_same_day_order():
    assert stamp("2026-09-05T21:01:00+02:00") - stamp("2026-09-05T19:00:00Z") == 60
    assert stamp("2026-09-05Z") == stamp("2026-09-05")


async def test_expired_edge():
    rt = setup_watch()
    regional(rt.data, {}, {"US": {"rows": [dict(item(), rings=[NEAR], expires=T + 5)]}}, T)
    await rt.check_alerts(T, True)
    assert rt.data["nearest_edge"] == 1.1
    await rt.check_alerts(T + 60, False)
    assert rt.data["nearest_edge"] is None


def test_expired_watch():
    d = setup_watch().data
    d["watch"] = {}
    d["reports"][0]["expires"] = T
    with pytest.raises(ValueError):
        e.change(d, "watch", "US:0", T)


def test_duplicate_watch():
    d = setup_watch().data
    e.change(d, "ack", "US:0", T, e.revision(item()))
    e.change(d, "watch", "US:0", T + 2)
    assert d["watch"]["US:0"]["ack"]


async def test_write_budget():
    rt = setup_watch()
    rt.opt.update(remind=0, phones=[])
    rt.data.update(edges=[{"id": "US:0", "feed": "US", "edge": 3}], edge_feeds=["US"])
    for i in range(6):
        await rt.check_alerts(T + i * 60, i == 0)
    assert rt.store.async_save.await_count == 1
