"""Minimal support export, using a positive allow-list only."""

from .const import VERSION
from .core import SAT


async def async_get_config_entry_diagnostics(hass, entry):
    d = entry.runtime_data.data
    return {
        "version": VERSION,
        "history_days": d["retention"],
        "observations": len(d["points"]),
        "limited": d["limited"],
        "storage_error": bool(d.get("storage_error")),
        "save_failures": d.get("save_failures", 0),
        "sources": {
            name: {key: d["health_log"].get(name, {}).get(key, 0) for key in ("checks", "usable")}
            for name in [*SAT, "Weather", "Air"]
            if name in d["health"]
        },
        "room_inputs": len(d.get("room_quality", [])),
        "monitoring_gaps": len(d.get("focus", {}).get("gaps", [])),
    }
