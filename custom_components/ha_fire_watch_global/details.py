"""Keep large map and archive layers out of routine state broadcasts."""

import probatio as vol
from homeassistant.components import websocket_api
from homeassistant.core import callback
from homeassistant.helpers import entity_registry as er

from .const import DOMAIN


def compact(data):
    state = {
        k: v
        for k, v in data.items()
        if k
        not in (
            "edges",
            "edge_feeds",
            "unlinked",
            "paths",
            "path",
            "ledger",
            "archive",
            "world",
            "plumes",
            "points",
            "reports",
        )
    }
    state["points"] = [p for p in data["points"] if p["t"] >= data.get("updated", 0) - 86400]
    state["reports"] = [
        {k: v for k, v in report.items() if k != "rings"} for report in data["reports"]
    ]
    state["unlinked_count"] = len(data.get("unlinked", []))
    state["health"] = dict(data["health"])
    state["archive_count"] = len(data.get("archive", []))
    state["retained_count"] = len(data["points"])
    state["archive"] = []
    state["world"] = {k: {"meta": v["meta"], "cells": []} for k, v in data.get("world", {}).items()}
    state["plumes"] = []
    state["plume_times"] = [p["t"] for p in data["plumes"]]
    return state


def register(hass):
    websocket_api.async_register_command(hass, layers)


@websocket_api.websocket_command(
    {
        vol.Required("type"): DOMAIN + "/layers",
        vol.Required("entity_id"): str,
        vol.Required("layer"): vol.In(["local", "history", "atlas"]),
    }
)
@callback
def layers(hass, connection, msg):
    entity = msg["entity_id"]
    row = er.async_get(hass).async_get(entity)
    if (
        not row
        or row.platform != DOMAIN
        or not connection.user.permissions.check_entity(entity, "read")
    ):
        connection.send_error(msg["id"], "unauthorized", "No read access")
        return
    entry = hass.config_entries.async_get_entry(row.config_entry_id)
    rt = getattr(entry, "runtime_data", None)
    if not rt or row.unique_id != f"{entry.entry_id}_detections" or not hass.states.get(entity):
        connection.send_error(msg["id"], "not_found", "Place unavailable")
        return
    d = rt.data
    if msg["layer"] == "local":
        out = {
            "unlinked": d.get("unlinked", []),
            "rings": {r["id"]: r["rings"] for r in d["reports"]},
            "plumes": d["plumes"],
        }
    elif msg["layer"] == "atlas":
        out = {"world": d["world"]}
    else:
        out = {"points": d["points"], "archive": d["archive"]}
    connection.send_result(msg["id"], {"revision": rt.revision, "data": out})
