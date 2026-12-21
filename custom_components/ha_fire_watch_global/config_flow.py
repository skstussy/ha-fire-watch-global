"""Visual setup and options."""

from zoneinfo import ZoneInfo

import probatio as vol
from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.helpers.selector import selector

from .const import DOMAIN
from .core import region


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
            field("mode", "home"): selector(
                {
                    "select": {
                        "options": ["home", "away", "sleep", "holiday", "high", "monitor"],
                        "translation_key": "mode",
                    }
                }
            ),
            field("layout", "standard"): selector(
                {
                    "select": {
                        "options": ["standard", "compact", "wall"],
                        "translation_key": "layout",
                    }
                }
            ),
            optional("maintenance"): selector({"date": {}}),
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
            field("group_alerts", False): bool,
            optional("purifiers"): selector(
                {"entity": {"filter": {"domain": "fan"}, "multiple": True}}
            ),
            field("stage_sat", False): bool,
            field("stage_air", False): bool,
            field("rise_delta", 15): num(1, 500, "µg/m³"),
            field("hold_minutes", 30): num(5, 360, "min"),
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
            field("lag_minutes", 15): num(1, 120, "min"),
            field("excess_pm", 10): num(1, 500, "µg/m³"),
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
        ("aqi", "aqi"),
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
            "night17",
            "standard_only",
        ):
            fields[optional(platform)] = selector(
                {"select": {"options": phones, "multiple": True, "mode": "dropdown"}}
            )
        for zone in ("inner", "middle", "outer"):
            fields[optional("cooldown_" + zone)] = num(5, 1440, "min")
    for i in range(1, 5):
        fields[optional(f"monitor{i}")] = str
        fields[optional(f"channels{i}")] = selector(
            {"entity": {"filter": {"domain": "sensor"}, "multiple": True}}
        )
        fields[optional(f"compare{i}")] = str
    fields.update(
        {
            optional("fan_energy"): selector(
                {"entity": {"filter": {"domain": "sensor", "device_class": "energy"}}}
            ),
            field("monitor_delta", 10): num(1, 500, "µg/m³"),
            field("turn_angle", 60): num(15, 180, "°"),
            field("reduction", 25): num(1, 100, "%"),
            field("daily14", False): bool,
            field("digest_hour", 8): num(0, 23, "h"),
            field("revision14", False): bool,
        }
    )
    fields.update(
        {
            optional("bulletins"): selector(
                {"entity": {"filter": {"domain": "binary_sensor"}, "multiple": True}}
            ),
            field("arrival_lead", 120): num(5, 1440, "min"),
            field("revision_min", 30): num(10, 360, "min"),
            field("arrival_notice", False): bool,
            field("restore_notice", False): bool,
            field("weekly", False): bool,
            field("stage15", 0): num(0, 1440, "min"),
            field("adjust", False): bool,
            field("combine15", False): bool,
            field("duration15", 120): num(5, 1440, "min"),
            field("loss", 20): num(1, 100, "pp"),
            field("tariff", 0): selector(
                {
                    "number": {
                        "min": 0,
                        "max": 100000,
                        "step": 0.001,
                        "mode": "box",
                        "unit_of_measurement": "/kWh",
                    }
                }
            ),
        }
    )
    for i in range(1, 7):
        if i <= 4:
            fields[optional(f"note{i}")] = str
        if i > 1:
            fields[optional(f"meter{i}")] = selector(
                {"entity": {"filter": {"domain": "sensor", "device_class": "energy"}}}
            )
        fields[optional(f"filter{i}")] = selector({"date": {}})
    for i in range(1, 5):
        fields[optional(f"discover16_{i}")] = selector({"device": {}})
    fields[optional("pass17")] = selector({"entity": {"filter": {"domain": "sensor"}}})
    fields[field("repeat17", 0)] = num(0, 12, "")
    return vol.Schema(fields)


async def validate(hass, values):
    meters = [values.get("fan_energy"), *(values.get(f"meter{i}") for i in range(2, 7))]
    meters = [m for m in meters if m]
    if len(meters) != len(set(meters)):
        return {"base": "duplicate"}
    if values.get("maintenance"):
        from datetime import date

        try:
            date.fromisoformat(values["maintenance"])
        except TypeError, ValueError:
            return {"maintenance": "invalid_date"}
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
            "aqi",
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
    if len(values.get("bulletins", [])) > 8:
        return {"bulletins": "cap_limit"}
    for i in range(1, 5):
        if device := values.pop(f"discover16_{i}", None):
            from homeassistant.helpers import entity_registry as er

            from .lens import suggest

            entities = er.async_entries_for_device(er.async_get(hass), device)
            channels = suggest(
                hass.states, [entry.entity_id for entry in entities if not entry.disabled_by]
            )
            if not channels or values.get(f"channels{i}"):
                return {f"discover16_{i}": "mapping16"}
            values[f"channels{i}"] = channels
    assigned = set()
    for i in range(1, 5):
        key = f"channels{i}"
        channels = values.get(key, [])
        if (
            len(channels) > 12
            or assigned.intersection(channels)
            or len(set(channels)) != len(channels)
        ):
            return {key: "profile_channels"}
        assigned.update(channels)
    if len(values.get("purifiers", [])) > 6:
        return {"base": "purifier_count"}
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


PAGES = ("place", "zones", "sources", "equipment", "air", "notifications", "display", "review")
FIELDS = {
    "place": "name location zone country",
    "zones": "radius alert_radius zone_inner zone_middle edge_threshold inner activity wind_min angle lead particles change_count muted",
    "sources": "interval models world meteoalarm fwi discover authorities national south_au cross_border inpe aerosols openaq_key openaq_station hms multipoint multi_route nws wa eonet",
    "equipment": "alarms batteries maintenance",
    "air": "purifiers station_speed station_from indoor outdoor rooms room_limit aqi lag_minutes excess_pm dust co co2 voc formaldehyde temp rh",
    "display": "dashboard_path retention layout year",
}
FIELDS["air"] += " monitor_delta reduction fan_energy " + " ".join(
    f"monitor{i} channels{i} compare{i}" for i in range(1, 5)
)
FIELDS["zones"] += " turn_angle"
FIELDS["air"] += " " + " ".join(f"discover16_{i}" for i in range(1, 5))
FIELDS["air"] += " adjust tariff loss " + " ".join(
    [*(f"meter{i}" for i in range(2, 7)), *(f"note{i}" for i in range(1, 5))]
)
FIELDS["equipment"] += " " + " ".join(f"filter{i}" for i in range(1, 7))
FIELDS["zones"] += " duration15 arrival_lead revision_min"
FIELDS["sources"] += " bulletins pass17"
GROUP = {k: page for page, keys in FIELDS.items() for k in keys.split()}


class Wizard:
    """Build each form from the same schema used to validate the entire entry."""

    async def page(self, page, values=None):
        editing = isinstance(self, Options)
        if not hasattr(self, "answers"):
            self.answers = dict(self.config_entry.options) if editing else {}
        errors = {}
        if values is not None:
            if page == "review":
                values = dict(self.answers)
                errors = await validate(self.hass, values)
                if not errors:
                    if editing:
                        self.hass.config_entries.async_update_entry(
                            self.config_entry, title=values["name"]
                        )
                        return self.async_create_entry(data=values)
                    return self.async_create_entry(title=values["name"], data={}, options=values)
                key, reason = next(iter(errors.items()))
                page = GROUP.get(
                    key,
                    {
                        "zone_order": "zones",
                        "station_id": "sources",
                        "agency_required": "sources",
                        "station": "air",
                        "room_count": "air",
                        "duplicate": "air",
                    }.get(reason, "notifications"),
                )
            else:
                remaining = {
                    k: v for k, v in self.answers.items() if GROUP.get(k, "notifications") != page
                }
                submitted = dict(values)
                simple = submitted.pop("quick18", False) and not editing
                if simple:
                    radius = submitted.pop("quick_radius", 25)
                    submitted.update(
                        radius=radius,
                        mode="monitor",
                        models=False,
                        world=False,
                        zone_inner=min(5, radius),
                        zone_middle=min(20, radius),
                        alert_radius=radius,
                        edge_threshold=1,
                    )
                else:
                    submitted.pop("quick_radius", None)
                merged = {**remaining, **submitted}
                # Validate the submitted page against real schema defaults. Defer
                # errors in later pages until those fields can be edited.
                defaults = schema(self.hass, merged)({})
                checked = {**defaults, **merged}
                errors = await validate(self.hass, checked)
                if errors:
                    key, reason = next(iter(errors.items()))
                    on_page = GROUP.get(
                        key,
                        {
                            "zone_order": "zones",
                            "station_id": "sources",
                            "agency_required": "sources",
                            "station": "air",
                            "room_count": "air",
                            "duplicate": "air",
                            "purifier_count": "air",
                        }.get(reason, "notifications"),
                    )
                    if on_page != page and not simple:
                        errors = {}
                self.answers = merged
                if not errors:
                    if simple:
                        self.answers = checked
                        page = "review"
                    else:
                        if page == "air":
                            for i in range(1, 5):
                                if self.answers.pop(f"discover16_{i}", None):
                                    self.answers[f"channels{i}"] = checked[f"channels{i}"]
                        page = PAGES[PAGES.index(page) + 1]
        ident = ("init" if editing else "user") if page == "place" else page
        if page == "review":
            a = self.answers
            return self.async_show_form(
                step_id=ident,
                data_schema=vol.Schema({}),
                description_placeholders={
                    "place": a["name"],
                    "coverage": region(
                        a["location"]["latitude"], a["location"]["longitude"], a["radius"]
                    ),
                    "country": a["country"],
                    "radius": str(a["radius"]),
                    "zone": a["zone"],
                    "phones": str(len(a.get("phones", []))),
                    "layout": a["layout"],
                    "mode": a["mode"],
                    "rooms": str(len(a.get("rooms", []))),
                    "detectors": str(len(a.get("alarms", []))),
                },
                last_step=True,
            )
        full = schema(self.hass, self.answers)
        fields = {
            k: v for k, v in full.schema.items() if GROUP.get(str(k), "notifications") == page
        }
        if page == "place" and not editing:
            fields[vol.Optional("quick18", default=False)] = bool
            fields[vol.Optional("quick_radius", default=25)] = num(1, 500, "km")
        return self.async_show_form(
            step_id=ident, data_schema=vol.Schema(fields), errors=errors, last_step=False
        )

    async def async_step_zones(self, user_input=None):
        return await self.page("zones", user_input)

    async def async_step_sources(self, user_input=None):
        return await self.page("sources", user_input)

    async def async_step_equipment(self, user_input=None):
        return await self.page("equipment", user_input)

    async def async_step_air(self, user_input=None):
        return await self.page("air", user_input)

    async def async_step_notifications(self, user_input=None):
        return await self.page("notifications", user_input)

    async def async_step_display(self, user_input=None):
        return await self.page("display", user_input)

    async def async_step_review(self, user_input=None):
        return await self.page("review", user_input)


class Flow(Wizard, config_entries.ConfigFlow, domain=DOMAIN):
    async def async_step_user(self, user_input=None):
        return await self.page("place", user_input)

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return Options()


class Options(Wizard, config_entries.OptionsFlowWithReload):
    async def async_step_init(self, user_input=None):
        return await self.page("place", user_input)
