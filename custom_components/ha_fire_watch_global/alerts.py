"""Optional Companion delivery and previews. High priority is limited to physical alarm edges."""

import asyncio
import re
from datetime import datetime
from time import time

from .const import NAME


def payload(opt, target, message, alarm=False):
    value = {"title": NAME + " · " + opt["name"], "message": message}
    if alarm and target in opt.get("ios", []):
        sound = {
            "name": "FireWatch.wav" if opt.get("custom_sound") else "default",
            "critical": 1,
            "volume": opt.get("volume", 80) / 100,
        }
        value["data"] = {"push": {"sound": sound}}
    elif alarm and target in opt.get("android", []):
        value["data"] = {"channel": "alarm_stream", "ttl": 0, "priority": "high"}
    elif opt.get("sound") and target not in opt.get("standard_only", []):
        value["data"] = {"push": {"sound": "default"}, "channel": "Fire Watch Global"}
    return value


def quiet(opt, now, zone):
    start, end = opt["quiet_start"], opt["quiet_end"]
    return (datetime.fromtimestamp(now, zone).hour - start) % 24 < (end - start) % 24


def record(rt, now, kind, status):
    rt.data["journal"] = [{"t": now, "kind": kind, "status": status}, *rt.data.get("journal", [])][
        :40
    ]


def valid_path(path):
    return bool(re.fullmatch(r"/[A-Za-z0-9_-]+(?:/[A-Za-z0-9_-]+)*/?", path))


def actions(opt, report):
    path = opt.get("dashboard_path", "")
    if not path or not valid_path(path) or not report:
        return []
    return [
        {"action": "URI", "title": title, "uri": f"{path}?fwg={report['ref']}&view={key}"}
        for key, title in [
            ("incident", "Incident"),
            ("map", "Map"),
            ("review", "Review & acknowledge"),
        ]
    ]


def previews(opt):
    """Same sound builder as actual delivery. Never expose target IDs or call a service."""
    rows = []
    for n, target in enumerate(dict.fromkeys(opt.get("phones", [])), 1):
        disabled = [
            k
            for k in ("advisory", "escalated", "official", "alarm", "intelligence")
            if target in opt.get("exclude_" + k, [])
        ]
        if not opt.get("alarm_notify"):
            disabled.append("alarm")
        if not opt.get("agency_alerts"):
            disabled.append("official")
        if not opt.get("intelligent"):
            disabled.append("intelligence")
        if not opt.get("escalation"):
            disabled.append("escalated")
        rows.append(
            {
                "number": n,
                "excluded": sorted(set(disabled)),
                "links": bool(opt.get("dashboard_path")),
                "normal": payload(opt, target, "Preview").get("data", {}),
                "alarm": payload(opt, target, "Preview", True).get("data", {}),
            }
        )
    return rows


def advisory(opt, notices, sent, target, now):
    if target in opt.get("exclude_intelligence", []):
        return {}
    history = sent.get(target, {})
    return {
        key: text
        for key, text in notices.items()
        if now - history.get(key, 0) >= 60 * opt.get("cooldown", 60)
    }


async def deliver(rt, message, signature, now, alarm=False, parts=None, report=None):
    opts = rt.opt

    async def send(target):
        if not target.startswith("mobile_app_"):
            return None
        if alarm and target in opts.get("exclude_alarm", []):
            return None
        routed = dict(parts or {})
        accepted = {}
        if isinstance(routed.get("intelligence"), dict):
            accepted = advisory(opts, routed["intelligence"], rt.state["advisories"], target, now)
            routed["intelligence"] = " ".join(accepted.values())
        body = (
            message
            if not parts
            else " ".join(
                v for k, v in routed.items() if v and target not in opts.get("exclude_" + k, [])
            )
        )
        if not body:
            record(rt, now, "Routing", "Excluded by target settings")
            return None
        packet = payload(opts, target, body, alarm)
        if (
            not alarm
            and parts
            and parts.get("official")
            and target not in opts.get("exclude_official", [])
            and (links := actions(opts, report))
        ):
            packet.setdefault("data", {})["actions"] = links
        key = (target, signature, None if alarm else getattr(rt, "place_id", opts["name"]))
        sent = vars(rt.client).setdefault("sent", {})
        for k in list(sent):
            if sent[k] < now - 3600:
                del sent[k]
        if key in sent and 0 <= now - sent[key] < (30 if alarm else 300):
            record(rt, now, "Duplicate", "Suppressed")
            return None
        sent[key] = now
        try:
            async with asyncio.timeout(15):
                await rt.hass.services.async_call("notify", target, packet, blocking=True)
            if accepted:
                rt.state["advisories"].setdefault(target, {}).update(dict.fromkeys(accepted, now))
            record(rt, now, "Detector" if alarm else "Advisory", "Service accepted")
        except Exception:  # noqa: BLE001
            sent.pop(key, None)
            record(rt, now, "Detector" if alarm else "Advisory", "Service error")
            return False
        return True

    results = await asyncio.gather(
        *(send(target) for target in dict.fromkeys(opts.get("phones", [])))
    )
    failed = False in results
    if failed and getattr(rt, "dispatch", None):
        rt.dispatch("delivery_failed")
    if failed or True in results:
        rt.data["delivery"] = "Service error" if failed else "Service called"


async def detector(rt, event):
    before = event.data.get("old_state")
    after = event.data.get("new_state")
    now = time()
    if not before or not after or before.state != "off" or after.state != "on":
        return
    if after.entity_id not in rt.opt.get("alarms", []) or after.attributes.get(
        "device_class"
    ) not in ("smoke", "gas", "carbon_monoxide"):
        return
    if after.attributes.get("restored") or not 0 <= now - after.last_updated.timestamp() <= 60:
        return
    if (
        rt.data.get("storage_error")
        or not rt.opt.get("alarm_notify")
        or (quiet(rt.opt, now, rt.zone) and not rt.opt.get("override"))
    ):
        record(
            rt,
            int(now),
            "Detector",
            "Storage unavailable"
            if rt.data.get("storage_error")
            else "Opt-in required"
            if not rt.opt.get("alarm_notify")
            else "Detector quiet setting",
        )
        return
    await deliver(
        rt,
        "Household alarm · " + str(after.attributes.get("friendly_name", after.entity_id)),
        ("alarm", after.entity_id),
        now,
        True,
    )
    for cb in list(rt.listeners):
        cb()
