"""Synthetic evidence boundaries from the 1.8 review."""

from copy import deepcopy
from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import AsyncMock

from test_patch171 import T, prepared

from custom_components.ha_fire_watch_global import briefing as b


def test_recovery_within_second():
    prior = {}

    def report(state, t):
        s = SimpleNamespace(
            state=state,
            attributes={"device_class": "gas"},
            last_updated=datetime.fromtimestamp(t, UTC),
        )
        return b.readiness({"x": s}, ["x"], prior, T + 1)[0]["status"]

    assert report("unavailable", T + 1) == "offline"
    assert report("off", T) == "awaiting report"
    s = SimpleNamespace(
        state="off",
        attributes={"device_class": "gas"},
        last_updated=datetime.fromtimestamp(T + 1.9, UTC),
    )
    assert b.readiness({"x": s}, ["x"], prior, T + 2)[0]["status"] == "restored"


async def test_scoped_repair_and_remap():
    rt, d = await prepared()
    h = d["book"]["review17"]["insights"]
    h.update(changes=[[T, "Recovered", "MODIS"]], controls=[[1]], receipts={"outdoor": {str(T): T}})
    await rt.save()
    rt.store.async_load.return_value = deepcopy(rt.store.async_save.call_args.args[0])
    rt.opt["batteries"] = ["sensor.spare"]
    rt.hass.async_add_executor_job = AsyncMock(side_effect=lambda f, *args: f(*args))
    await rt.restore()
    restored = d["book"]["review17"]["insights"]
    assert restored["changes"] == h["changes"] and restored["receipts"] == h["receipts"]
    assert d["repaired_history"] == ["controls"] and "controls" not in restored
    await rt.check_alerts(T + 60, True)
    assert not rt.hass.services.async_call.called


def test_remap_slots():
    h = {"counts": {"1.1": {}, "2.1": {}}, "receipts": {"indoor": {}, "outdoor": {}}, "changes": []}
    old = [None] * 18
    new = old.copy()
    new[2] = new[10] = "changed"
    b.remap(h, old, new)
    assert h == {"counts": {"2.1": {}}, "receipts": {"outdoor": {}}, "changes": []}


def test_editions_bounded():
    p = {}
    for i in range(20):
        p = b.correction(p, {"id": "p", "t": T, "frp": i}, T + i)
    p = b.correction(p, {"id": "p", "t": T, "frp": 19}, T + 21)
    assert [x["frp"] for x in [*p["editions"], p["before"], p]] == list(range(12, 20))
    assert all("editions" not in x and "before" not in x for x in p["editions"])


def test_agency_level():
    h = {}
    r = {"agency": "A", "id": "1", "status": "open", "date": T}
    for level in ["advice", "warning", "warning"]:
        r["level"] = level
        _, log = b.journal({"reports": [r], "health": {}}, h, T)
    assert [row[9] for row in log] == ["advice", "warning"]


def test_partial_hour():
    t = T // 3600 * 3600
    d = {
        "pulse": {"score": {"last": []}, "gaps": [], "wind_status": "current"},
        "measurements": {"outdoor": [[t, 8], [t + 1200, 20], [t + 2830, 10]]},
    }
    for ticks in ([3599], [0, 2800]):
        h = {"issued": [{"start": t - 86400, "base": 9, "result": "rise"}]}
        for dt in ticks:
            b.matching(d, h, t + dt, [])
        assert b.matching(d, h, t + 3600, [])["controls"] == [0, 0]


def test_cadence_boundary():
    t = T // 3600 * 3600
    h = {}
    v = {"channel": "pm25", "quality": "Reporting"}
    d = {"evolution": {"channels": [{"slot": 1, "values": [v]}]}}
    for dt in (3500, 3550, 3600):
        v["at"] = t + dt
        b.cadence(d, h, t + dt)
    assert b.cadence(d, h, t + 7 * 86400)[0][4:] == [1, 167, None]
