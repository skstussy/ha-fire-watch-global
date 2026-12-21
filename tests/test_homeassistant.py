"""Install the distributed integration into a bootstrapped Home Assistant Core."""

import shutil
from pathlib import Path
from time import time
from unittest.mock import patch

import pytest

pytest.importorskip("homeassistant")


async def test_install(tmp_path):
    from homeassistant import bootstrap, core, loader
    from homeassistant.config_entries import ConfigEntryState

    from custom_components.ha_fire_watch_global.const import DOMAIN
    from custom_components.ha_fire_watch_global.providers import Client

    shutil.copytree(Path("custom_components") / DOMAIN, tmp_path / "custom_components" / DOMAIN)
    hass = core.HomeAssistant(str(tmp_path))
    loader.async_setup(hass)
    calls = []

    async def fake(self, key, url, opt):
        calls.append(key)
        t = int(time())
        return {"at": t, "stamp": t, "due": t + 3600, "interval": 3600, "error": ""}, {}

    try:
        await bootstrap.async_from_config_dict(
            {
                "homeassistant": {
                    "latitude": -33.9,
                    "longitude": 151.2,
                    "time_zone": "Australia/Sydney",
                    "country": "AU",
                    "unit_system": "metric",
                },
                "http": {"server_host": "127.0.0.1"},
                "frontend": {},
            },
            hass,
        )
        with patch.object(Client, "fetch", fake):
            e = hass.config_entries

            async def fake_notify(call):
                raise AssertionError("No live notification expected")

            hass.services.async_register("notify", "mobile_app_mock", fake_notify)
            first = await e.flow.async_init(DOMAIN, context={"source": "user"})

            async def walkthrough(start, configure, changes=None):
                result = start
                for page in (
                    "place",
                    "zones",
                    "sources",
                    "equipment",
                    "air",
                    "notifications",
                    "display",
                    "review",
                ):
                    assert result["step_id"] in (("user", "init") if page == "place" else (page,))
                    values = result["data_schema"]({})
                    if page == "sources":
                        assert not values.get("models") and not values.get("authorities")
                    if page == "notifications":
                        assert not values.get("phones") and not values.get("alarm_notify")
                        assert not any(values.get(k) for k in ("combine15", "stage15", "weekly"))
                        assert not values["arrival_notice"] and not values["restore_notice"]
                        assert not values["daily14"] and not values["revision14"]
                    result = await configure(
                        result["flow_id"], values | (changes or {}).get(page, {})
                    )
                    if result.get("errors"):
                        return result
                return result

            quick = await e.flow.async_init(DOMAIN, context={"source": "user"})
            initial = quick["data_schema"]({})
            preview = await e.flow.async_configure(
                quick["flow_id"], {**initial, "quick18": True, "quick_radius": 12}
            )
            assert preview["step_id"] == "review"
            assert int(float(preview["description_placeholders"]["radius"])) == 12
            assert preview["description_placeholders"]["mode"] == "monitor"
            assert preview["description_placeholders"]["coverage"]
            e.flow.async_abort(quick["flow_id"])
            for page, values, expected in [
                ("zones", {"zone_inner": 30, "zone_middle": 10}, {"base": "zone_order"}),
                ("notifications", {"ios": ["mobile_app_mock"]}, {"base": "platform"}),
                ("place", {"zone": "Invalid/Timezone"}, {"zone": "zone"}),
            ]:
                flow = await e.flow.async_init(DOMAIN, context={"source": "user"})
                invalid = await walkthrough(flow, e.flow.async_configure, {page: values})
                assert invalid["errors"] == expected
                e.flow.async_abort(flow["flow_id"])
            result = await walkthrough(first, e.flow.async_configure)
            entry = result["result"]
            await hass.async_block_till_done(wait_background_tasks=True)
            assert entry.state == ConfigEntryState.LOADED
            await entry.runtime_data.update()
            assert len(calls) == 3
            snap = next(s for s in hass.states.async_all("sensor") if s.attributes.get("fwg"))
            assert snap.state == "0"
            from unittest.mock import Mock

            from custom_components.ha_fire_watch_global.details import edit_watch, layers

            conn = Mock()
            msg = {"id": 7, "entity_id": snap.entity_id, "layer": "history"}
            conn.user.permissions.check_entity.return_value = False
            layers(hass, conn, msg)
            conn.send_result.assert_not_called()
            conn.send_error.assert_called_once()
            conn.user.permissions.check_entity.return_value = True
            layers(hass, conn, msg)
            conn.send_result.assert_called_once()
            assert (
                conn.send_result.call_args.args[1]["revision"] == snap.attributes["fwg"]["revision"]
            )
            change_msg = {"id": 9, "entity_id": snap.entity_id, "uid": "", "action": "pause"}
            conn.user.is_admin = False
            await edit_watch(hass, conn, change_msg)
            assert not entry.runtime_data.data["paused"]
            conn.user.is_admin = True
            await edit_watch(hass, conn, change_msg)
            assert entry.runtime_data.data["paused"] > time()
            await edit_watch(hass, conn, {**change_msg, "action": "resume"})
            assert not entry.runtime_data.data["paused"]
            await edit_watch(hass, conn, {**change_msg, "action": "snooze30"})
            assert 1780 < entry.runtime_data.data["paused"] - time() <= 1800
            await edit_watch(hass, conn, {**change_msg, "action": "resume"})
            book = entry.runtime_data.data["book"]
            book["events"] = {
                "example": {"note": "not public", "label": "Other", "end": int(time())}
            }
            conn.user.is_admin = False
            layers(hass, conn, msg)
            assert (
                "note"
                not in conn.send_result.call_args.args[1]["data"]["book"]["events"]["example"]
            )
            assert "book" not in snap.attributes["fwg"]
            assert "field" not in conn.send_result.call_args.args[1]["data"]["book"]
            assert "journey" not in conn.send_result.call_args.args[1]["data"]["book"]
            assert len(snap.attributes["fwg"]["evolution"]["lead"]) == 6
            book["events"].clear()
            conn.user.is_admin = True
            assert snap.attributes["fwg"]["region"] == "Australia_NewZealand"
            assert len(entry.runtime_data.listeners) == 13
            from homeassistant.helpers import device_registry as dr
            from homeassistant.helpers.trigger import TriggerConfig

            from custom_components.ha_fire_watch_global.trigger import WatchTrigger

            device = dr.async_get(hass).async_get_device_by_identifier(
                (DOMAIN, entry.entry_id), entry.entry_id
            )
            trigger = WatchTrigger(
                hass,
                TriggerConfig(
                    key=DOMAIN + ".nearby", target=None, options={"device_id": device.id}
                ),
            )
            action = Mock()
            disconnect = await trigger.async_attach_runner(action)
            from homeassistant.helpers.dispatcher import async_dispatcher_send

            async_dispatcher_send(
                hass, DOMAIN + "_nearby", "different-device", "Elsewhere", "nearby"
            )
            entry.runtime_data.dispatch("activity")
            action.assert_not_called()
            entry.runtime_data.dispatch("nearby")
            action.assert_called_once()
            disconnect()
            step = await e.options.async_init(entry.entry_id)

            selected = {"phones": ["mobile_app_mock"], "ios": ["mobile_app_mock"]}
            await walkthrough(step, e.options.async_configure, {"notifications": selected})
            await hass.async_block_till_done(wait_background_tasks=True)
            assert entry.options["phones"] == selected["phones"]
            step = await e.options.async_init(entry.entry_id)
            await walkthrough(step, e.options.async_configure, {"zones": {"radius": 70}})
            assert not entry.options.get("phones") and not entry.options.get("ios")
            await hass.async_block_till_done(wait_background_tasks=True)
            assert entry.options["radius"] == 70
            # Reload the 1.8 journal before exercising the older migration.
            rt = entry.runtime_data
            await rt.save()
            existing = await rt.store.async_load()
            saved = existing["book"].setdefault("review17", {}).setdefault("insights", {})
            saved.pop("review19", None)
            saved["changes"] = [[1800000000, "Recovered", "MODIS"]]
            await rt.store.async_save(existing)
            assert await e.async_reload(entry.entry_id)
            await hass.async_block_till_done(wait_background_tasks=True)
            await entry.runtime_data.update()
            assert "review19" in entry.runtime_data.data
            assert [1800000000, "Recovered", "MODIS"] in entry.runtime_data.data["book"][
                "review17"
            ]["insights"]["changes"]
            assert not entry.options.get("phones")
            rt = entry.runtime_data
            rt.readers20 = {"reader-a": ["saved"], "reader-b": ["other"]}
            await rt.save()
            previous = await rt.store.async_load()
            assert previous["history_schema"] == 2
            assert await e.async_reload(entry.entry_id)
            await hass.async_block_till_done(wait_background_tasks=True)
            assert entry.runtime_data.readers20["reader-a"] == ["saved"]
            previous.pop("history_schema")
            previous.pop("readers20")
            await entry.runtime_data.store.async_save(previous)
            assert await e.async_reload(entry.entry_id)
            await hass.async_block_till_done(wait_background_tasks=True)
            assert not entry.runtime_data.readers20
            # The 1.7 storage format predates receipts and household comparisons.
            rt = entry.runtime_data
            await rt.save()
            legacy = await rt.store.async_load()
            legacy["book"].setdefault("review17", {}).pop("insights", None)
            legacy["book"]["review17"]["labels"] = {"1,2": "Industrial"}
            await rt.store.async_save(legacy)
            assert await e.async_reload(entry.entry_id)
            await hass.async_block_till_done(wait_background_tasks=True)
            assert entry.state == ConfigEntryState.LOADED
            await entry.runtime_data.update()
            assert entry.runtime_data.data["book"]["review17"]["labels"]["1,2"] == "Industrial"
            assert "brief18" in entry.runtime_data.data
            await hass.async_block_till_done(wait_background_tasks=True)
            await e.async_remove(entry.entry_id)
            assert not any(s.attributes.get("fwg") for s in hass.states.async_all())
    finally:
        await hass.async_stop(force=True)
