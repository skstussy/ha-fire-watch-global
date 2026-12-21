"""Configure Fire Watch Global independently for each place."""

from datetime import timedelta
from pathlib import Path

from .const import DOMAIN, VERSION
from .providers import Client
from .runtime import Watch


def config_schema(config):
    from homeassistant.helpers import config_validation as cv

    return cv.config_entry_only_config_schema(DOMAIN)(config)


CONFIG_SCHEMA = config_schema
PLATFORMS = ["sensor", "binary_sensor"]


async def async_setup(hass, config):
    from .details import register

    register(hass)
    from homeassistant.components.frontend import add_extra_js_url
    from homeassistant.components.http import StaticPathConfig
    from homeassistant.helpers.aiohttp_client import async_get_clientsession

    root = f"/{DOMAIN}_v{VERSION}"
    await hass.http.async_register_static_paths(
        [StaticPathConfig(root, str(Path(__file__).parent / "www"), True)]
    )
    add_extra_js_url(hass, root + "/global.js")
    hass.data[DOMAIN] = Client(hass, async_get_clientsession(hass))
    return True


def storage(hass, entry):
    from homeassistant.helpers.storage import Store

    return Store(hass, 1, f"{DOMAIN}.{entry.entry_id}", private=True)


async def async_setup_entry(hass, entry):
    from homeassistant.helpers.event import async_track_time_interval

    rt = entry.runtime_data = Watch(hass, hass.data[DOMAIN], storage(hass, entry), entry.options)
    rt.place_id = entry.entry_id
    from homeassistant.helpers import device_registry as dr
    from homeassistant.helpers.dispatcher import async_dispatcher_send

    def dispatch(kind):
        device = dr.async_get(hass).async_get_device_by_identifier(
            (DOMAIN, entry.entry_id), entry.entry_id
        )
        if device:
            extra = dict(rt.data.get("event_fields", {}).get(kind, {}))
            index_key = {
                "room_elevated": "room_indices",
                "possible_infiltration": "pair_indices",
                "sustained_room": "duration_indices",
            }.get(kind)
            if index_key:
                indices = rt.data["focus"][index_key]
                extra["rooms"] = [rt.data["room_quality"][i]["name"] for i in indices]
            if kind == "attention_change":
                extra["attention"] = rt.state["focus"]["attention"]
            async_dispatcher_send(hass, DOMAIN + "_" + kind, device.id, entry.title, kind, extra)

    rt.dispatch = dispatch
    try:
        await rt.restore()
    except (OSError, ValueError, TypeError, KeyError) as err:
        from homeassistant.exceptions import ConfigEntryNotReady

        raise ConfigEntryNotReady(
            "Cannot read place history. Retrying without overwriting saved data."
        ) from err
    if entry.options.get("alarm_notify") and entry.options.get("alarms"):
        from homeassistant.helpers.event import async_track_state_change_event

        from .alerts import detector

        async def changed(event):
            await detector(rt, event)

        entry.async_on_unload(
            async_track_state_change_event(hass, entry.options["alarms"], changed)
        )
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(async_track_time_interval(hass, rt.update, timedelta(minutes=1)))
    entry.async_create_background_task(hass, rt.update(), "Initial Fire Watch Global refresh")
    return True


async def async_unload_entry(hass, entry):
    ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if ok:
        vars(hass.data[DOMAIN]).get("active_reports", {}).pop(entry.entry_id, None)
    return ok


async def async_remove_entry(hass, entry):
    await storage(hass, entry).async_remove()
