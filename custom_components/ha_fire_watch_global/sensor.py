"""Small automation sensors plus a non-recorded operational snapshot."""

from homeassistant.components.sensor import SensorEntity
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity import Entity

from .const import DOMAIN, NAME
from .details import compact


class Place(Entity):
    _attr_should_poll = False
    _attr_has_entity_name = True

    def __init__(self, entry, key, label, icon):
        self.rt = entry.runtime_data
        self.key = key
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_translation_key = key
        self._attr_icon = f"mdi:{icon}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=f"{NAME} {entry.title}",
            manufacturer=NAME,
            model="Satellite watch",
        )

    async def async_added_to_hass(self):
        self.rt.listeners.add(self.async_write_ha_state)
        self.async_on_remove(lambda: self.rt.listeners.discard(self.async_write_ha_state))


class Metric(Place, SensorEntity):
    _unrecorded_attributes = frozenset({"fwg"})

    @property
    def native_value(self):
        if self.key == "attention":
            return self.rt.data.get("focus", {}).get("attention")
        if self.key == "indicators":
            b = self.rt.data.get("brief")
            return b["count"] if b and any(v is not None for v in b["facts"].values()) else None
        if self.key == "watched":
            return len(self.rt.data["watch"])
        if self.key == "nearest_edge":
            return self.rt.data.get("nearest_edge")
        v = self.rt.values[self.key]
        return round(v, 2) if v is not None else None

    @property
    def extra_state_attributes(self):
        if self.key == "detections":
            return {
                "fwg": dict(
                    **compact(self.rt.data),
                    revision=self.rt.revision if self.rt.data.get("updated") else 0,
                    name=self.rt.opt["name"],
                )
            }
        return None


async def async_setup_entry(hass, entry, async_add_entities):
    entities = []
    for key, label, icon, unit in [
        ("detections", "Heat detections", "satellite-variant", None),
        ("nearest", "Nearest heat", "map-marker-distance", "km"),
        ("attention", "Property attention", "bell-outline", None),
        ("indicators", "Smoke indicators", "chart-line", None),
        ("watched", "Watched incidents", "bookmark-outline", None),
        ("nearest_edge", "Nearest published boundary", "map-marker-distance", "km"),
        ("wind", "Modelled wind", "weather-windy", "km/h"),
        ("pm25", "Modelled PM2.5", "blur", "µg/m³"),
    ]:
        item = Metric(entry, key, label, icon)
        item._attr_native_unit_of_measurement = unit
        entities.append(item)
    async_add_entities(entities)
