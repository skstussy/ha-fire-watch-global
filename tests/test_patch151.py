"""Regression cases for the field review and local schedules."""

from datetime import UTC, datetime
from unittest.mock import call

import pytest
from test_field import ZONE, T, f, item, reading, setup

from custom_components.ha_fire_watch_global import journey


def test_geometry_only_update():
    d = setup().data
    d["points"][0].update(group="g", lon=100, lat=10)
    d["reports"] = [dict(item(), matches=["g"], rings=[ZONE])]
    h = {}
    f.associations(d, h, T)
    assert h["associations"][0][3]
    d["reports"][0]["rings"] = [[[x + 1, y] for x, y in ZONE]]
    f.associations(d, h, T + 60)
    assert not h["associations"][0][3]


async def test_replaced_property():
    places = [setup() for _ in range(3)]
    for i, r in enumerate(places):
        r.client = places[0].client
        r.place_id = str(i)
    for n in range(6):
        if n in (1, 2, 4):
            places[{1: 0, 2: 1, 4: 2}[n]].data["reports"] = [item()]
        if n == 3:
            places[1].data["reports"] = []
        for r in reversed(places):
            await r.check_alerts(T + n * 60, n == 0)
    assert call("property_joined") not in places[0].dispatch.call_args_list


@pytest.mark.parametrize("missing", ["Air", "Weather"])
def test_wind_revision(missing):
    d = setup().data
    h = {}
    j = d["book"].setdefault("journey", {})
    t = T + 5400
    d["Air"] = [{"t": t, "pm2_5": 20}]
    d["Weather"] = [{"t": t, "wind_direction_10m": 0}]
    for i in range(2):
        if i:
            d["health"][missing]["error"] = "offline"
            d["Weather"][0]["wind_direction_10m"] = 90
        journey.lead_scores(d, j, T + i * 60)
        f.calibration(d, h, UTC, T + i * 60)
    assert h["context"].get(str(t)) == (0 if missing == "Air" else None)


@pytest.mark.parametrize("kind", ["wind", "limited", "sat"])
def test_exclusive_time(kind):
    d = setup().data
    h = {}
    d.update(
        limited=kind == "limited",
        room_quality=[],
        focus={"agency_count": 0, "gaps": ["NASA"] if kind == "sat" else []},
    )
    for i in range(2):
        row = f.daily(d, h, T + i * 60, UTC, {"Wind aligned": None if kind == "wind" else True})
    assert (row["gap"], row["minutes"], row["covered"]) == (60, 0, 0)


@pytest.mark.parametrize("span", [30, 300, 1800])
def test_midnight(span):
    d = setup().data
    h = {}
    d.update(room_quality=[], focus={"gaps": [], "agency_count": 0})
    for t in [-span, span]:
        f.daily(
            d,
            h,
            int(datetime(2026, 12, 22, tzinfo=UTC).timestamp()) + t,
            UTC,
            {"Wind aligned": True},
        )
    for row in h["days"].values():
        assert row["gap"] + row["covered"] == span
        assert row["gap"] == (span if span > 90 else 0)


async def test_monday_restart():
    r = setup()
    r.opt.update(
        weekly=True, digest_hour=8, phones=["mobile_app_mock"], quiet_end=7, quiet_start=22
    )
    t = int(datetime(2027, 1, 18, 8, 3, tzinfo=r.zone).timestamp())
    for i in range(3):
        await r.check_alerts(t + 60 * i, i == 0)
        assert bool(r.weekly15) == (i == 1)


async def test_partial_zone():
    r = setup()
    await r.check_alerts(T, True)
    d = r.data
    f.edit_field(d, {"uid": "Z", "vertices": ZONE, "action": "polygon", "delay": 2}, T)
    d["limited"] = True
    await r.check_alerts(T + 60, False)
    assert d["studio"]["zones"]["Z"]["count"] is None


@pytest.mark.parametrize("pct", [20.004, 20, 19.997])
def test_exact_loss(pct):
    r = setup()
    r.data["review"] = {"devices": [{}]}
    r.data["evolution"] = {
        "sessions": [
            {
                "fan": 0,
                "index": 0,
                "start": T - 9000 + 1000 * i,
                "end": T - 8100 + 1000 * i,
                "pct": 40 if i < 3 else pct,
                "outdoor": 18,
                "wh": None,
            }
            for i in range(4)
        ]
    }
    a = f.fans(r, {}, T)[0]
    assert (a[2] - a[3] >= 20) == (pct <= 20)


async def test_flat_counts():
    r = setup()
    r.opt.update(channels1=["sensor.a"])
    for i in range(9):
        t = T + i * 480
        r.hass.states["sensor.a"] = reading(t, 10)
        r.hass.states["sensor.air"] = reading(t, 9)
        await r.check_alerts(t, i == 0)
    assert "monitor 1" in r.data["evolution"]["checks"]


async def test_preserve_sibling():
    r = setup()
    await r.check_alerts(T, True)
    r.data["book"]["field"].update(
        samples={"1.1": [[T, 1]], "2.1": [[T, 2]]}, disputes=[[T, "1-3", 2], [T, "2-4", 10]]
    )
    await r.save()
    other = setup()
    other.opt["channels1"] = ["sensor.another"]
    other.store.async_load.return_value = r.store.async_save.call_args.args[0]

    async def fake(fn, *args):
        return fn(*args)

    other.hass.async_add_executor_job.side_effect = fake
    await other.restore()
    h = other.data["book"]["field"]
    assert list(h["samples"]) == ["2.1"] and h["disputes"] == [[T, "2-4", 10]]
