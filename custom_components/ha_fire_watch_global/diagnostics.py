"""Minimal support export, using a positive allow-list only."""

from .const import VERSION
from .core import SAT


async def async_get_config_entry_diagnostics(hass, entry):
    d = entry.runtime_data.data
    return {
        "version": VERSION,
        "monitor_count": len(d.get("evolution", {}).get("channels", [])),
        "matched_leads": [r[1] for r in d.get("evolution", {}).get("lead", [])],
        "forecast_changes": len(
            d.get("book", {}).get("journey", {}).get("display", {}).get("changes", [])
        ),
        "outlook_complete_hours": d.get("review", {}).get("screen", {}).get("complete", 0),
        "evidence_grade": d.get("insight13", {}).get("quality", {}).get("grade"),
        "matched_hours": [score["n"] for score in d.get("insight13", {}).get("scores", [])],
        "detectors_reporting": d.get("insight13", {}).get("reporting", 0),
        "fan_sample_count": sum(len(x) for x in d.get("book", {}).get("fan_samples", {}).values()),
        "profile_hours": sum(len(v) for v in d.get("book", {}).get("profiles", {}).values()),
        "event_count": len(d.get("book", {}).get("events", {})),
        "tracks": len(d.get("book", {}).get("tracks", {})),
        "delivery_outcomes": {
            k: sum(x.get(k, 0) for x in d.get("device_health", {}).values())
            for k in ("accepted", "failed", "excluded", "duplicates")
        },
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
