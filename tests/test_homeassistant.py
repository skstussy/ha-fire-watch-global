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
            form = first["data_schema"]({})
            assert not form.get("phones") and not form["models"]
            assert not form.get("alarm_notify") and not form.get("authorities")
            incorrect = await e.flow.async_configure(
                first["flow_id"], form | {"zone_inner": 30, "zone_middle": 10}
            )
            assert incorrect["errors"] == {"base": "zone_order"}
            invalid_platform = await e.flow.async_configure(
                first["flow_id"], form | {"ios": ["mobile_app_mock"]}
            )
            assert invalid_platform["errors"] == {"base": "platform"}
            invalid = await e.flow.async_configure(
                first["flow_id"], form | {"zone": "Invalid/Timezone"}
            )
            assert invalid["errors"] == {"zone": "zone"}
            result = await e.flow.async_configure(first["flow_id"], form)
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
            assert snap.attributes["fwg"]["region"] == "Australia_NewZealand"
            assert len(entry.runtime_data.listeners) == 8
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
            values = step["data_schema"]({})
            selected = {"phones": ["mobile_app_mock"], "ios": ["mobile_app_mock"]}
            await e.options.async_configure(step["flow_id"], values | selected)
            await hass.async_block_till_done(wait_background_tasks=True)
            assert entry.options["phones"] == selected["phones"]
            step = await e.options.async_init(entry.entry_id)
            cleared = step["data_schema"]({})
            assert not cleared.get("phones") and not cleared.get("ios")
            await e.options.async_configure(step["flow_id"], cleared | {"radius": 70})
            assert not entry.options.get("phones") and not entry.options.get("ios")
            await hass.async_block_till_done(wait_background_tasks=True)
            assert entry.options["radius"] == 70
            assert await e.async_reload(entry.entry_id)
            await hass.async_block_till_done(wait_background_tasks=True)
            await e.async_remove(entry.entry_id)
            assert not any(s.attributes.get("fwg") for s in hass.states.async_all())
    finally:
        await hass.async_stop(force=True)
