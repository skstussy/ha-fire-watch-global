"""Unknown is distinct from a negative estimate."""

from homeassistant.components.binary_sensor import BinarySensorEntity

from .sensor import Place


class Flag(Place, BinarySensorEntity):
    @property
    def is_on(self):
        if self.key in {"possible", "due", "persistent"}:
            d = self.rt.data
            f = d.get("focus")
            if not f:
                return None
            if self.key == "due":
                return f["due"] if f["maintenance"] else None
            if self.key == "persistent":
                return bool(f["down"] and f["at"] - f["down"] >= 3600)
            if f["possible"]:
                return True
            return (
                False
                if any(
                    r["key"] == "outdoor" and r["status"] == "current" for r in d["room_quality"]
                )
                and any(
                    r["key"] != "outdoor" and r["status"] == "current" for r in d["room_quality"]
                )
                else None
            )
        return self.rt.values[self.key]


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities(
        [
            Flag(entry, "possible", "Possible infiltration", "home-thermometer"),
            Flag(entry, "due", "Maintenance due", "calendar-clock"),
            Flag(entry, "persistent", "Persistent satellite gap", "satellite-variant"),
            Flag(entry, "smoke", "Possible wind aligned smoke", "weather-windy"),
            Flag(entry, "coverage", "Satellite feeds current", "satellite-uplink"),
        ]
    )
