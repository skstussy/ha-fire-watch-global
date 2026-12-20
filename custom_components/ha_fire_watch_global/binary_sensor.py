"""Unknown is distinct from a negative estimate."""

from homeassistant.components.binary_sensor import BinarySensorEntity

from .sensor import Place


class Flag(Place, BinarySensorEntity):
    @property
    def is_on(self):
        return self.rt.values[self.key]


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities(
        [
            Flag(entry, "smoke", "Possible wind aligned smoke", "weather-windy"),
            Flag(entry, "coverage", "Satellite feeds current", "satellite-uplink"),
        ]
    )
