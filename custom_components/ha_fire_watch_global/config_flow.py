"""Visual setup and options."""

from zoneinfo import ZoneInfo

import probatio as vol
from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.helpers.selector import selector

from .const import DOMAIN


def num(low, high, unit):
    return selector(
        {"number": {"min": low, "max": high, "step": 1, "mode": "box", "unit_of_measurement": unit}}
    )


def schema(hass, old):
    def field(k, default):
        return vol.Required(k, default=old.get(k, default))

    def optional(k):
        # Show the prior choice without silently restoring it when cleared.
        if old.get(k):
            return vol.Optional(k, description={"suggested_value": old[k]})
        return vol.Optional(k)

    phones = sorted(
        {x for x in hass.services.async_services().get("notify", {}) if x.startswith("mobile_app_")}
        | set(old.get("phones", []))
    )
    fields = {
        field("name", hass.config.location_name or "Home"): str,
        field(
            "location", {"latitude": hass.config.latitude, "longitude": hass.config.longitude}
        ): selector({"location": {}}),
        field("zone", hass.config.time_zone): str,
        field("radius", 50): num(1, 500, "km"),
        field("interval", 60): num(60, 180, "min"),
        field("models", False): bool,
        field("world", False): bool,
        field(
            "country",
            old.get("country") or ((hass.config.country or "").upper() if not old else "") or "XX",
        ): str,
        field("escalation", False): bool,
        field("inner", 5): num(1, 500, "km"),
        field("activity", 5): num(2, 500, "signals"),
        field("wind_min", 5): num(1, 60, "km/h"),
        field("angle", 30): num(5, 60, "°"),
        field("lead", 6): num(1, 47, "h"),
        field("particles", 35): num(1, 500, "µg/m³"),
        optional("alarms"): selector(
            {
                "entity": {
                    "filter": {
                        "domain": "binary_sensor",
                        "device_class": ["smoke", "gas", "carbon_monoxide"],
                    },
                    "multiple": True,
                }
            }
        ),
        optional("indoor"): selector(
            {"entity": {"filter": {"domain": "sensor", "device_class": "pm25"}}}
        ),
    }
    fields.update(
        {
            field("year", False): bool,
            field("closer", False): bool,
            field("change_count", 5): num(2, 500, "signals"),
            optional("rooms"): selector(
                {
                    "entity": {
                        "filter": {"domain": "sensor", "device_class": "pm25"},
                        "multiple": True,
                    }
                }
            ),
            optional("meteoalarm"): selector({"entity": {"filter": {"domain": "binary_sensor"}}}),
            optional("fwi"): selector({"entity": {"filter": {"domain": "sensor"}}}),
            field("discover", False): bool,
            field("authorities", False): bool,
            **{
                field(k, False): bool
                for k in (
                    "national",
                    "south_au",
                    "cross_border",
                    "inpe",
                    "aerosols",
                    "notify_inner",
                    "notify_middle",
                    "notify_outer",
                    "intelligent",
                    "recovery_alert",
                )
            },
            optional("openaq_key"): selector({"text": {"type": "password"}}),
            optional("openaq_station"): str,
            optional("zone_inner"): num(1, 500, "km"),
            optional("zone_middle"): num(1, 500, "km"),
            optional("edge_threshold"): num(1, 500, "km"),
            field("cooldown", 60): num(5, 1440, "min"),
            field("agency_alerts", False): bool,
            field("hms", False): bool,
            field("multipoint", False): bool,
            field("multi_route", False): bool,
            field("nws", False): bool,
            field("wa", False): bool,
            field("eonet", False): bool,
            field("remind", 0): num(0, 24, "h"),
            optional("station_speed"): selector(
                {"entity": {"filter": {"domain": "sensor", "device_class": "wind_speed"}}}
            ),
            optional("station_from"): selector({"entity": {"filter": {"domain": "sensor"}}}),
            optional("dashboard_path"): str,
            optional("outdoor"): selector(
                {"entity": {"filter": {"domain": "sensor", "device_class": "pm25"}}}
            ),
            field("room_limit", 35): num(1, 500, "µg/m³"),
            optional("batteries"): selector(
                {
                    "entity": {
                        "filter": {"domain": "sensor", "device_class": "battery"},
                        "multiple": True,
                    }
                }
            ),
            field("retention", 7): num(1, 7, "d"),
        }
    )
    for metric, kind in [
        ("dust", "pm10"),
        ("co", "carbon_monoxide"),
        ("co2", "carbon_dioxide"),
        ("voc", "volatile_organic_compounds"),
        ("formaldehyde", None),
        ("temp", "temperature"),
        ("rh", "humidity"),
    ]:
        match = {"domain": "sensor"}
        if kind:
            match["device_class"] = kind
        fields[optional(metric)] = selector({"entity": {"filter": match}})
    cells = set(old.get("muted", []))
    for entry in hass.config_entries.async_entries(DOMAIN):
        rt = getattr(entry, "runtime_data", None)
        if rt and rt.data["location"] == old.get("location"):
            cells.update(rt.data["summary"].get("repeat", {}))
    if cells:
        fields[optional("muted")] = selector(
            {"select": {"options": sorted(cells), "multiple": True, "mode": "dropdown"}}
        )
    if phones:
        fields[optional("phones")] = selector(
            {"select": {"options": phones, "multiple": True, "mode": "dropdown"}}
        )
    fields.update(
        {
            field("sound", False): bool,
            field("alert_radius", min(old.get("radius", 50), 20)): num(1, 500, "km"),
            field("quiet_start", 0): num(0, 23, "h"),
            field("quiet_end", 0): num(0, 23, "h"),
        }
    )
    if phones:
        fields.update(
            {
                field("alarm_notify", False): bool,
                field("custom_sound", False): bool,
                field("override", False): bool,
                field("volume", 80): num(1, 100, "%"),
            }
        )
        for platform in (
            "ios",
            "android",
            "exclude_inner",
            "exclude_middle",
            "exclude_outer",
            "watched_only",
            "closer_only",
            "exclude_alarm",
            "exclude_official",
            "exclude_escalated",
            "exclude_intelligence",
            "exclude_advisory",
            "standard_only",
        ):
            fields[optional(platform)] = selector(
                {"select": {"options": phones, "multiple": True, "mode": "dropdown"}}
            )
        for zone in ("inner", "middle", "outer"):
            fields[optional("cooldown_" + zone)] = num(5, 1440, "min")
    return vol.Schema(fields)


async def validate(hass, values):
    values["country"] = values["country"].strip().upper()
    if (
        len(values["country"]) != 2
        or not values["country"].isascii()
        or not values["country"].isalpha()
    ):
        return {"country": "country"}
    if (
        bool(values.get("openaq_key"))
        != bool(values.get("openaq_station") or values.get("discover"))
        or not values.get("openaq_station", "1").isdigit()
    ):
        return {"base": "station_id"}
    if (
        not values.get("zone_inner", min(5, values["radius"]))
        <= values.get("zone_middle", min(20, values["radius"]))
        <= values["radius"]
        or values.get("edge_threshold", 1) > values["radius"]
    ):
        return {"base": "zone_order"}
    if any(values.get(k) for k in ("national", "south_au", "cross_border")) and not values.get(
        "authorities"
    ):
        return {"base": "agency_required"}
    if values.get("aerosols") and not values.get("models"):
        return {"aerosols": "requires_models"}
    ios = set(values.get("ios", []))
    android = set(values.get("android", []))
    if ios & android or (ios | android) - set(values.get("phones", [])):
        return {"base": "platform"}
    if values.get("multi_route") and not values.get("multipoint"):
        return {"multi_route": "requires_models"}
    if values.get("multipoint") and not values.get("models"):
        return {"multipoint": "requires_models"}
    from .alerts import valid_path

    if values.get("dashboard_path") and not valid_path(values["dashboard_path"]):
        return {"dashboard_path": "path"}
    if bool(values.get("station_speed")) != bool(values.get("station_from")):
        return {"base": "station"}
    sensors = [
        values[k]
        for k in (
            "station_speed",
            "station_from",
            "indoor",
            "outdoor",
            "dust",
            "co",
            "co2",
            "voc",
            "formaldehyde",
            "temp",
            "rh",
        )
        if values.get(k)
    ]
    if len(values.get("rooms", [])) > 8:
        return {"base": "room_count"}
    sensors += values.get("rooms", [])
    if len(set(sensors)) != len(sensors):
        return {"base": "duplicate"}
    if not values["name"].strip():
        return {"name": "name"}
    if values["alert_radius"] > values["radius"] and values.get("phones"):
        return {"alert_radius": "radius"}
    values["alert_radius"] = min(values["radius"], values["alert_radius"])
    values["inner"] = min(values["inner"], values["alert_radius"])
    try:
        await hass.async_add_executor_job(ZoneInfo, values["zone"])
    except KeyError, ValueError:
        return {"zone": "zone"}
    return {}


class Flow(config_entries.ConfigFlow, domain=DOMAIN):
    async def async_step_user(self, user_input=None):
        errors = await validate(self.hass, user_input) if user_input else {}
        if user_input and not errors:
            return self.async_create_entry(title=user_input["name"], data={}, options=user_input)
        return self.async_show_form(
            step_id="user", data_schema=schema(self.hass, user_input or {}), errors=errors
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return Options()


class Options(config_entries.OptionsFlowWithReload):
    async def async_step_init(self, user_input=None):
        errors = await validate(self.hass, user_input) if user_input else {}
        if user_input and not errors:
            self.hass.config_entries.async_update_entry(self.config_entry, title=user_input["name"])
            return self.async_create_entry(data=user_input)
        return self.async_show_form(
            step_id="init",
            data_schema=schema(self.hass, user_input or self.config_entry.options),
            errors=errors,
        )
