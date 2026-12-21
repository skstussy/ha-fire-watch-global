"""Keep large map and archive layers out of routine state broadcasts."""

import probatio as vol
from homeassistant.components import websocket_api
from homeassistant.core import callback
from homeassistant.helpers import entity_registry as er

from .alerts import route_watch, visible_watch
from .const import DOMAIN


def compact(data):
    state = {
        k: v
        for k, v in data.items()
        if k
        not in (
            "frames",
            "book",
            "event_fields",
            "continuous11",
            "last_fan_check",
            "screens",
            "targets",
            "watch",
            "measurements",
            "predictions",
            "edges",
            "edge_feeds",
            "unlinked",
            "paths",
            "path",
            "ledger",
            "calendar",
            "decisions",
            "control_screens",
            "zone_rows",
            "lifecycles",
            "room_samples",
            "monitor_tick",
            "feed_streak",
            "inward",
            "route_log",
            "outside_ids",
            "entries",
            "unselected",
            "current_flags",
            "crossings",
            "live_zones",
            "versions",
            "archive",
            "world",
            "plumes",
            "points",
            "reports",
        )
    }
    state["watch"] = visible_watch(data)
    state["points"] = [p for p in data["points"] if p["t"] >= data.get("updated", 0) - 86400]
    state["reports"] = [
        {k: v for k, v in report.items() if k != "rings"} for report in data["reports"]
    ]
    state["unlinked_count"] = len(data.get("unlinked", []))
    state["frame_count"] = len(data.get("frames", []))
    state["health"] = dict(data["health"])
    state["archive_count"] = len(data.get("archive", []))
    state["retained_count"] = len(data["points"])
    state["archive"] = []
    state["world"] = {k: {"meta": v["meta"], "cells": []} for k, v in data.get("world", {}).items()}
    state["plumes"] = []
    state["plume_times"] = [p["t"] for p in data["plumes"]]
    return state


def register(hass):
    websocket_api.async_register_command(hass, review_command)
    websocket_api.async_register_command(hass, layers)
    websocket_api.async_register_command(hass, simulate)
    websocket_api.async_register_command(hass, watch_command)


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
        records = d.get("book", {}).get("review17", {}).get("insights", {}).get("review19", {})
        out = {
            "issues20": records.get("runs20", []),
            "comparison20": records.get("matched20", {}),
            "rooms20": list(d.get("room_samples", {})),
            "points": d["points"],
            "archive": d["archive"],
            "frames": d.get("frames", []),
            "book": {
                **{
                    k: v
                    for k, v in d.get("book", {}).items()
                    if k
                    not in (
                        "profiles",
                        "ventilation",
                        "cadence",
                        "fan_samples",
                        "graded_sample",
                        "graded_models",
                        "journey",
                        "field",
                        "lens",
                        "review17",
                    )
                },
                "events": {
                    k: {
                        a: b
                        for a, b in v.items()
                        if connection.user.is_admin or a not in ("label", "note")
                    }
                    for k, v in d.get("book", {}).get("events", {}).items()
                },
            },
            "archive16": {
                k: v
                for k, v in d.get("book", {}).get("lens", {}).items()
                if k in ("trail", "shared", "density")
            },
            "log15": {
                k: v
                for k, v in d.get("book", {}).get("field", {}).items()
                if k in ("days", "associations", "signals", "journal", "disputes")
            },
            "story": {
                k: d.get("book", {}).get("journey", {}).get(k, [])
                for k in ("history", "relations", "pair_log")
            }
            | {
                "changes": d.get("book", {})
                .get("journey", {})
                .get("display", {})
                .get("changes", [])
            },
            "traces": [list(r) for r in d.get("room_samples", {}).values()],
            "lifecycles": d.get("lifecycles", {}),
            "calendar": d.get("calendar"),
            "decisions": d.get("decisions", []),
            "hours19": d.get("book", {})
            .get("review17", {})
            .get("insights", {})
            .get("review19", {})
            .get("hours", {}),
            "deviceLog19": {
                k: v["rows"]
                for k, v in d.get("book", {})
                .get("review17", {})
                .get("insights", {})
                .get("review19", {})
                .get("equipment", {})
                .items()
            },
            "agencyLog181": d.get("book", {})
            .get("review17", {})
            .get("insights", {})
            .get("agencies", []),
            "receipts18": d.get("book", {})
            .get("review17", {})
            .get("insights", {})
            .get("receipts", {}),
            "measurements": d.get("measurements", {}),
        }
    connection.send_result(msg["id"], {"revision": rt.revision, "data": out})


@websocket_api.websocket_command(
    {
        vol.Required("type"): DOMAIN + "/watch",
        vol.Required("entity_id"): str,
        vol.Required("action"): vol.In(
            [
                "watch",
                "remove",
                "ack",
                "pause",
                "resume",
                "label",
                "route",
                "unroute",
                "annotate",
                "mask",
                "unmask",
                "snooze30",
                "reminder",
                "escalate",
                "polygon",
                "remove_polygon",
                "site17",
                "service16",
                "associate",
            ]
        ),
        vol.Required("uid"): str,
        vol.Optional("numbers"): [int],
        vol.Optional("outermost"): int,
        vol.Optional("delay"): int,
        vol.Optional("expected"): list,
        vol.Optional("label"): str,
        vol.Optional("note"): str,
        vol.Optional("holes"): [[[vol.Coerce(float)]]],
        vol.Optional("tone"): int,
        vol.Optional("hold"): int,
        vol.Optional("vertices"): [[vol.Coerce(float)]],
        vol.Optional("area"): [vol.Coerce(float)],
    }
)
@websocket_api.async_response
async def watch_command(hass, connection, msg):
    await edit_watch(hass, connection, msg)


async def edit_watch(hass, connection, msg):
    """Administrator-only edits. No notification or event is sent by this command."""
    from copy import deepcopy
    from time import time

    from .evidence import change

    entity = msg["entity_id"]
    row = er.async_get(hass).async_get(entity)
    if (
        not connection.user.is_admin
        or not connection.user.permissions.check_entity(entity, "read")
        or not row
        or row.platform != DOMAIN
    ):
        connection.send_error(msg["id"], "unauthorized", "Admin access required")
        return
    entry = hass.config_entries.async_get_entry(row.config_entry_id)
    rt = getattr(entry, "runtime_data", None)
    if not rt or row.unique_id != f"{entry.entry_id}_detections" or not hass.states.get(entity):
        connection.send_error(msg["id"], "not_found", "Place unavailable")
        return
    async with rt.lock:
        draft = {**rt.data, "watch": deepcopy(rt.data["watch"])}
        try:
            if msg["action"] == "site17":
                from .pulse import classify

                draft.update(book=deepcopy(rt.data["book"]), pulse=deepcopy(rt.data["pulse"]))
                classify(draft, msg["uid"], msg.get("label"))
            elif msg["action"] == "service16":
                from .lens import service

                draft.update(book=deepcopy(rt.data["book"]), lens=deepcopy(rt.data["lens"]))
                service(draft, msg["uid"], int(time()))
                draft["lens"]["service"] = draft["book"]["lens"]["service"]
            elif msg["action"] in ("polygon", "remove_polygon", "associate"):
                from .field import associations, edit_field

                draft.update(
                    book=deepcopy(rt.data["book"]), studio=deepcopy(rt.data.get("studio", {}))
                )
                edit_field(draft, msg, int(time()))
                field = draft["book"]["field"]
                draft["studio"]["zones"] = {
                    k: {**z, "count": None} for k, z in field.get("zones", {}).items()
                }
                associations(draft, field, int(time()))
            elif msg["action"] in ("annotate", "mask", "unmask"):
                from .investigation import modify

                draft.update(book=deepcopy(rt.data["book"]), masks=deepcopy(rt.data["masks"]))
                modify(draft, msg, int(time()))
            elif msg["action"] == "escalate":
                delay = msg.get("delay")
                if (
                    type(delay) is not int
                    or delay not in (0, 15, 30, 60, 120, 360)
                    or msg["uid"] not in draft["watch"]
                ):
                    raise ValueError
                tracked = draft["watch"][msg["uid"]]
                tracked.pop("second", None)
                tracked.update(
                    escalate=delay,
                    due=int(time()) + delay * 60 if delay and not tracked["ack"] else 0,
                )
            elif msg["action"] == "reminder":
                if msg["uid"] not in draft["watch"] or msg.get("delay") not in (
                    -1,
                    0,
                    1,
                    3,
                    6,
                    12,
                    24,
                ):
                    raise ValueError
                if msg["delay"] == -1:
                    draft["watch"][msg["uid"]].pop("hours", None)
                else:
                    draft["watch"][msg["uid"]]["hours"] = msg["delay"]
            elif msg["action"] == "snooze30":
                draft["paused"] = int(time()) + 1800
            elif msg["action"] == "route":
                route_watch(
                    draft["watch"],
                    msg["uid"],
                    rt.opt.get("phones", []),
                    msg.get("numbers"),
                    msg.get("outermost"),
                    msg.get("delay"),
                )
            elif msg["action"] == "unroute":
                if msg["uid"] not in draft["watch"]:
                    raise ValueError
                draft["watch"][msg["uid"]].pop("routing", None)
            elif msg["action"] == "label":
                from .command import set_label

                set_label(draft, msg["uid"], msg.get("label", ""))
            else:
                change(draft, msg["action"], msg["uid"], int(time()), msg.get("expected"))
        except ValueError:
            connection.send_error(msg["id"], "invalid", "Report unavailable or watchlist full")
            return
        changed = rt.data["watch"] != draft["watch"]
        if changed:
            from .journey import watch_history

            watch_history(draft, msg["uid"], msg["action"], int(time()))
        old = rt.data
        rt.data = draft
        ok = await rt.save()
        if not ok:
            rt.data = old
            old["storage_error"] = True
        if ok and (
            changed
            or msg["action"]
            in (
                "annotate",
                "mask",
                "unmask",
                "polygon",
                "remove_polygon",
                "associate",
                "service16",
                "site17",
            )
        ):
            rt.revision += 1
        for cb in list(rt.listeners):
            cb()
        if ok:
            connection.send_result(msg["id"], True)
        else:
            connection.send_error(msg["id"], "storage", "Change was not saved")


@websocket_api.websocket_command(
    {
        vol.Required("type"): DOMAIN + "/simulate",
        vol.Required("entity_id"): str,
        vol.Optional("trial17"): vol.In(["day", "night"]),
    }
)
@callback
def simulate(hass, connection, msg):
    """Read-only replay. No dispatcher, event bus or service calls."""
    from .readiness import replay

    entity = msg["entity_id"]
    row = er.async_get(hass).async_get(entity)
    if (
        not row
        or row.platform != DOMAIN
        or not connection.user.is_admin
        or not connection.user.permissions.check_entity(entity, "read")
    ):
        connection.send_error(msg["id"], "unauthorized", "Admin access required")
        return
    entry = hass.config_entries.async_get_entry(row.config_entry_id)
    rt = getattr(entry, "runtime_data", None)
    if not rt or row.unique_id != f"{entry.entry_id}_detections":
        connection.send_error(msg["id"], "not_found", "Place unavailable")
        return
    options, devices = rt.opt, rt.device_numbers
    if mode := msg.get("trial17"):
        options = {
            **rt.opt,
            "intelligent": True,
            "notify_inner": True,
            "night17": list(rt.opt.get("phones") or ["trial"]) if mode == "night" else [],
            "phones": list(rt.opt.get("phones") or ["trial"]),
        }
        devices = {**devices, "trial": 0}
    connection.send_result(
        msg["id"],
        replay(rt.data["route_log"], options, rt.data["watch"], rt.zone, devices),
    )


@websocket_api.websocket_command(
    {
        vol.Required("type"): DOMAIN + "/review",
        vol.Required("entity_id"): str,
        vol.Optional("read"): vol.All([vol.All(str, vol.Length(max=128))], vol.Length(max=12800)),
        vol.Optional("channel"): str,
        vol.Optional("placement"): vol.In(["indoor", "outdoor"]),
    }
)
@websocket_api.async_response
async def review_command(hass, connection, msg):
    """Only this authenticated reader's markers. Sensor setup requires admin consent."""
    from time import time

    from .events import consent_channel

    entity = msg["entity_id"]
    row = er.async_get(hass).async_get(entity)
    user = connection.user
    if not row or row.platform != DOMAIN or not user.permissions.check_entity(entity, "read"):
        connection.send_error(msg["id"], "unauthorized", "Read access required")
        return
    entry = hass.config_entries.async_get_entry(row.config_entry_id)
    rt = getattr(entry, "runtime_data", None)
    if not rt or row.unique_id != f"{entry.entry_id}_detections" or not hass.states.get(entity):
        connection.send_error(msg["id"], "not_found", "Place unavailable")
        return
    if "channel" in msg:
        eid = msg["channel"]
        placement = msg.get("placement")
        if (
            not user.is_admin
            or not eid.startswith("sensor.")
            or not user.permissions.check_entity(eid, "read")
        ):
            connection.send_error(msg["id"], "unauthorized", "Administrator access required")
            return
        if not consent_channel(hass.states.get(eid), placement, int(time())):
            connection.send_error(msg["id"], "invalid", "Check the measurement and its timestamp")
            return
        if entry.options.get(placement) and entry.options[placement] != eid:
            connection.send_error(msg["id"], "occupied", "Use Configure to replace a mapped sensor")
            return
        if (
            eid in entry.options.get("rooms", [])
            or entry.options.get("outdoor" if placement == "indoor" else "indoor") == eid
        ):
            connection.send_error(msg["id"], "duplicate", "Already mapped to another location")
            return
        from .config_flow import validate

        candidate = {**entry.options, placement: eid}
        if await validate(hass, dict(candidate)):
            connection.send_error(msg["id"], "invalid", "Verify the assignment in Configure")
            return
        hass.config_entries.async_update_entry(entry, options=candidate)
        connection.send_result(msg["id"], True)
        hass.async_create_task(hass.config_entries.async_reload(entry.entry_id))
        return
    async with rt.lock:
        old = rt.readers20.get(user.id, [])
        if msg.get("read"):
            updated = list(dict.fromkeys([*old, *msg["read"]]))[-12800:]
            rt.readers20[user.id] = updated
            if not await rt.save():
                rt.readers20[user.id] = old
                connection.send_error(msg["id"], "storage", "Unable to save review")
                return
        connection.send_result(msg["id"], rt.readers20.get(user.id, []))
