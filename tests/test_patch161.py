"""Reviewed regressions in the 1.6 command centre."""

from datetime import UTC

import pytest
from test_lens import ZONE, T, field, heat, lens, reading, sample, setup


def test_independent_holds():
    d = setup().data
    for key in ("A", "B"):
        field.edit_field(d, {"action": "polygon", "uid": key, "vertices": ZONE, "delay": 1}, T)
    h = d["book"].setdefault("lens", {})
    h["zones"] = {"A": T, "B": T}
    d["book"]["field"]["zone_state"] = {"A": ["x"], "B": []}
    field.edit_field(d, {"uid": "B", "action": "remove_polygon"}, T + 60)
    assert h["zones"] == {"A": T} and d["book"]["field"]["zone_state"] == {"A": ["x"]}


@pytest.mark.parametrize("n", [80, 150, 1000])
def test_no_alignment_cap(n):
    d = setup().data
    d["Weather"] = [sample(T + i * 3600) for i in range(6)]
    assert (
        lens.arrival(
            d, [dict(heat(5), deg=180, id=str(i)) for i in range(n)] + [heat(30)], T, True
        )["km"]
        == 30
    )


async def test_reconnects():
    r = setup()
    await r.check_alerts(T, True)
    d = r.data
    d["room_quality"] = [
        {"key": "room", "value": 46, "status": "current", "at": T + 80} for _ in range(2)
    ]
    d["focus"]["sustained"] = [0, 1]
    for i in range(5):
        d["room_quality"][1]["status"] = "missing" if i == 1 else "current"
        d["focus"]["sustained"] = [] if i == 3 else [0, 1]
        d["studio"]["order"] = (
            [] if i in (1, 3) else [[0, "Outside first", 650, T + (210 if i == 4 else 20)]]
        )
        events = lens.inspect(r, T + 60 + i * 60, d, [])
        for k in ("ingress_review", "rooms_elevated"):
            assert (k in events) == (i in [0, 4])


async def test_service_specific():
    r = setup()
    await r.check_alerts(T, True)
    d = r.data
    d["review"]["devices"] = [{}]
    d["studio"]["trends"] = [[0, 0, 55, 12, T - 5000]]
    lens.service(d, "0", T + 10)
    for i in [1, 0]:
        d["studio"]["trends"] = [[0, i, 55, 52, T + 1850]]
        d["evolution"]["sessions"] = [
            {"fan": 0, "index": i, "end": T + 1850, "start": T + 20, "pct": 52}
        ]
        r.last16["time"] = T + 3600
        assert ("service_recovery" in lens.inspect(r, T + 3660, d, [])) == (i == 0)


async def test_activity_revisions():
    r = setup()
    await r.check_alerts(T, True)
    d = r.data
    t = T // 86400 * 86400
    d["history_health"] = [
        {"feeds": 3, "limited": False, "hour": t // 3600 - i} for i in range(1, 49)
    ]
    d["points"] = [dict(heat(), t=t - 86400 * 2 + 10 + i) for i in range(4)] + [
        dict(heat(), t=t - 3600 + 10 + i) for i in range(10)
    ]
    assert not lens.activity(d, T)["matched"]
    d["retention"] = 1
    d["points"] = d["points"][4:]
    assert lens.activity(d, T)["label"] == "Insufficient comparison"
    d["retention"] = 7
    for i, n in enumerate([4, 10, 4, 10]):
        d["points"] = [
            dict(heat(), t=t - 86400 * k + j) for k, m in [(1, n), (2, 4)] for j in range(m)
        ]
        events = lens.inspect(r, T + 60 * i, d, [])
        assert ("activity_rising" in events) == (i == 1)


def test_suggestions():
    states = {"sensor.a": reading(T - 1900, 6), "sensor.b_hcho_pm25": reading(T, 7)}
    assert lens.suggest(states, states, T) == ["sensor.b_hcho_pm25"]


async def test_density_after_room_change():
    r = setup()
    d = r.data
    d["points"] = [heat()]
    await r.check_alerts(T, True)
    h = d["book"]["lens"]
    d["points"][0]["lat"] = 20
    lens.density(h, d, T + 60, UTC)
    assert [v[3] for v in h["density"].values()] == [20]
    await r.save()
    o = setup()
    o.opt["rooms"] = ["sensor.study"]
    o.store.async_load.return_value = r.store.async_save.call_args.args[0]

    async def fake(fn, *args):
        return fn(*args)

    o.hass.async_add_executor_job.side_effect = fake
    await o.restore()
    assert o.data["book"]["lens"]["density"]
