"""Reproductions from the 1.4.0 review. No live inputs."""

from datetime import datetime
from unittest.mock import call

from test_perspective import T, item, setup

from custom_components.ha_fire_watch_global import journey as j


def screen(spans):
    return {
        "hours": [
            [T + i * 3600, int(any(a <= i < b for a, b in spans)), 20, 0, 20] for i in range(48)
        ],
        "windows": [{"start": T + a * 3600, "end": T + b * 3600} for a, b in spans],
    }


def test_split_and_interruption():
    log = {}
    j.revision(log, screen([(4, 12)]), T, True)
    changes = j.revision(log, screen([(4, 6), (7, 12)]), T + 60, True)
    assert changes[0]["kinds"] == ["split"]
    assert all("new" not in x["kinds"] for x in changes)
    j.revision(log, screen([]), T + 120, False)
    assert not j.revision(log, screen([]), T + 180, True)
    assert log["changes"][-1]["kinds"] == ["coverage gap"]


def test_saturation():
    d = {
        "limited": False,
        "focus": {"gaps": []},
        "points": [
            {"id": str(i), "group": str(i).zfill(2), "t": T, "lat": 0, "lon": 0} for i in range(18)
        ],
    }
    h = {}
    j.lineage(h, d, T)
    d["points"].insert(0, {"id": "extra", "group": "00a", "t": T, "lat": 0, "lon": 0})
    j.lineage(h, d, T + 60)
    assert len(h["links"]) == 150
    assert not any(x[-1] == "separated" for x in h["relations"])


async def test_reconnect_precision():
    r = setup()
    await r.check_alerts(T, True)
    d = r.data
    dt = datetime.fromtimestamp(T, r.zone)
    day = dt.date().toordinal()
    d["book"]["profiles"]["0"] = [
        [T - k * 86400, 8, dt.hour, day - k, False] for k in range(5, 0, -1)
    ]
    d["room_quality"][0].update(value=8)
    j.summarise(r, T + 60, d, {})
    d["room_quality"][0].update(status="missing")
    d["review"]["screen"]["hours"] = [[T + i * 3600, None, None, None, None] for i in range(48)]
    j.summarise(r, T + 120, d, {})
    d["room_quality"][0].update(status="current", value=65)
    d["review"]["screen"]["hours"] = [
        [T + i * 3600, 0, 12, 0 if i % 2 else 100, 20] for i in range(48)
    ]
    assert not j.summarise(r, T + 180, d, {})
    d["review"]["devices"] = [
        {
            "summary": [{"index": 1, "sessions": [[T - 3900, T - 2100]]}],
            "periods": [[T - 3900, T - 2100, [[1, 400, 350, 300.1]]]],
            "status": "off",
        }
    ]
    assert "fan_reduction" not in j.summarise(r, T + 240, d, {})
    d["review"]["devices"][0]["periods"][0][2][0][-1] = 300
    assert "fan_reduction" in j.summarise(r, T + 300, d, {})


async def test_peer_identity():
    a, b, c = setup(), setup(), setup()
    for x in [a, b, c]:
        x.client = a.client
        x.data["reports"] = [item()]
    for i, on in enumerate(
        [[a], [a, b], [a, b], [a, b, c], [a, b, c], [a], [a], [a], [a], [a, b, c], [a, b, c]]
    ):
        for x in on:
            await x.check_alerts(T + i * 60, True)
        assert a.dispatch.call_args_list.count(call("shared_report")) == int(i >= 2)
        assert a.dispatch.call_args_list.count(call("additional_place")) == int(i >= 2) + int(
            i >= 4
        )


async def test_restore_area():
    r = setup()
    await r.check_alerts(T, True)
    r.data["book"]["journey"]["pairs"] = {"1-2": [], "3-4": []}
    await r.save()
    old = r.store.async_save.call_args.args[0]
    other = setup()
    other.opt["compare1"] = "Room A"
    other.store.async_load.return_value = old

    async def fake(fn, *args):
        return fn(*args)

    other.hass.async_add_executor_job.side_effect = fake
    await other.restore()
    h = other.data["book"]["journey"]
    assert h["display"]["active"] and h["pairs"] == {"3-4": []}
