"""Reproduce alert, coverage and evidence edge cases without live services."""

from datetime import UTC, datetime
from types import SimpleNamespace

from test_patch71 import T, item, prepared

from custom_components.ha_fire_watch_global import analysis, evidence, international, regional


def iso(t):
    return datetime.fromtimestamp(t, UTC).isoformat()


async def test_depart_return():
    rt = prepared()
    d = rt.data
    for i, lat in enumerate([10.02, 10.75, 10.02]):
        t = T + 3600 * i
        for m in d["health"].values():
            m.update(at=t, stamp=t)
        regional.regional(
            d,
            {r["id"]: r for r in d["reports"]},
            {"US": {"rows": [dict(item(1), point=[100, lat], date=t)]}},
            t,
        )
        rt.dispatch.reset_mock()
        await rt.check_alerts(t, True)
    rt.dispatch.assert_any_call("zone_entry")


async def test_shifted_wind():
    rt = prepared()
    await rt.check_alerts(T, True)
    rt.store.async_save.side_effect = [RuntimeError(), None]
    for i, angle in enumerate([90, 0], 1):
        rt.data["Weather"][0]["wind_direction_10m"] = angle
        await rt.check_alerts(T + 60 * i, True)
    assert not rt.deferred
    rt.hass.services.async_call.assert_not_called()


async def test_each_ack():
    rt = prepared()
    rt.opt.update(agency_alerts=True)
    d = rt.data
    d["reports"] = [item(i) for i in range(2)]
    for r in d["reports"]:
        evidence.change(d, "watch", r["id"], T)
    await rt.check_alerts(T, True)
    rt.store.async_save.side_effect = [RuntimeError(), None]
    for r in d["reports"]:
        r.update(status="Changed")
    await rt.check_alerts(T + 60, True)
    r = d["reports"][1]
    evidence.change(d, "ack", r["id"], T + 65, evidence.revision(r))
    await rt.check_alerts(T + 120, True)
    message = rt.hass.services.async_call.call_args.args[2]["message"]
    assert "Incident 0" in message and "Incident 1" not in message


async def test_resolution_after_reset():
    rt = prepared()
    rt.data["reports"] = [item(10)]
    evidence.change(rt.data, "watch", "US:10", T)
    await rt.check_alerts(T, True)
    rt.state.pop("intelligence", None)
    rt.data["reports"][0].update(out=True, status="Out")
    rt.dispatch.reset_mock()
    await rt.check_alerts(T + 60, True)
    await rt.check_alerts(T + 120, True)
    assert [x.args[0] for x in rt.dispatch.call_args_list].count("watch_resolved") == 1


async def test_batch_and_device_history():
    rt = prepared()
    rt.opt.update(phones=["mobile_app_a", "mobile_app_b"], dashboard_path="/lovelace/fire")
    rt.number_devices({})
    await rt.check_alerts(T, True)
    rt.data["reports"] = [dict(item(i), name="🔥" * 60) for i in range(100)]
    await rt.check_alerts(T + 60, True)
    msg = rt.hass.services.async_call.call_args.args[2]
    assert len(msg["message"].encode()) < 1400 and msg["data"]["url"] == "/lovelace/fire"
    assert "100 evidence" in msg["message"]
    rt.opt["phones"].reverse()
    rt.number_devices(rt.device_numbers)
    assert rt.data["simulation"][0]["history_number"] == 2
    assert rt.data["decisions"][0]["device"] == 1


def test_warning_and_licences():
    a = {
        "attribution": "MeteoAlarm",
        "awareness_type": "8; forest-fire",
        "effective": iso(T - 60),
        "expires": iso(T + 600),
        "headline": "Example",
        "status": "Actual",
    }
    for key in ["message_type", "msg_type", "msgType"]:
        assert (
            analysis.regional_warning(
                {"a": SimpleNamespace(state="on", attributes={**a, key: "Cancel"})}, "a", T
            )["status"]
            == "Cancelled"
        )
    assert (
        analysis.regional_warning(
            {"a": SimpleNamespace(state="off", attributes={**a, "restored": True})}, "a", T
        )["status"]
        == "Unavailable or expired"
    )
    loc = {"latitude": 10, "longitude": 100}
    row = {
        "id": 19,
        "name": "Mock",
        "coordinates": loc,
        "provider": {"name": "Demo"},
        "licenses": [{"name": "expired", "dateTo": "2015-05-01"}],
        "datetimeLast": {"utc": iso(T)},
        "isMobile": False,
        "sensors": [{"parameter": {"name": "pm25", "units": "µg/m³"}}],
    }
    assert not international.discover({"location": loc, "radius": 50}, [row], T)
