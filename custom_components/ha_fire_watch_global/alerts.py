"""Optional Companion delivery and previews. High priority is limited to physical alarm edges."""

import asyncio
import re
from datetime import datetime
from hashlib import sha256
from time import time

from .const import NAME
from .core import quiet_hour


def allowed(opt, category):
    """Profiles can only narrow the categories already explicitly enabled."""
    mode = opt.get("mode", "home")
    if mode == "monitor":
        return False
    if category == "alarm":
        return True
    if mode == "sleep":
        return False
    if mode == "holiday":
        return category in {"official", "intelligence"}
    if mode == "away":
        return category in {"official", "intelligence", "advisory"}
    return mode in {"home", "high"}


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
    return quiet_hour(opt, datetime.fromtimestamp(now, zone).hour)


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
            if target in opt.get("exclude_" + k, []) or not allowed(opt, k)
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
                "night17": target in opt.get("night17", []),
                "inner17": (
                    "Rule off"
                    if not (opt.get("intelligent") and opt.get("notify_inner"))
                    else decision(opt, "zone:0:fictional", {}, target, 10**10, {}, True)
                    or "Eligible"
                ),
                "excluded": sorted(set(disabled)),
                "links": bool(opt.get("dashboard_path")),
                "normal": payload(opt, target, "Preview").get("data", {}),
                "alarm": payload(opt, target, "Preview", True).get("data", {}),
            }
        )
    return rows


BANDS = ("inner", "middle", "outer")


def quiet_block(opt, key, target, night):
    return night and not (key.startswith("zone:0:") and target in opt.get("night17", []))


def decision(opt, key, sent, target, now, watch, inward=False):
    if not allowed(opt, "intelligence"):
        return "Profile"
    band = None
    rule = {}
    if key.startswith("zone:"):
        _, idx, uid = key.split(":", 2)
        band = BANDS[int(idx)]
        rule = watch.get(uid, {}).get("routing", {}) if isinstance(watch, dict) else {}
        if target in opt.get("closer_only", []) and not inward:
            return "Inward only"
        if rule and target not in rule["phones"]:
            return "Incident excluded"
        if int(idx) > rule.get("outermost", 2):
            return "Outside incident priority"
        if target in opt.get("exclude_" + band, []):
            return "Zone excluded"
        if target in opt.get("watched_only", []) and uid not in watch:
            return "Unwatched incident"
    if target in opt.get("exclude_intelligence", []):
        return "Category excluded"
    delay = rule.get("delay") or opt.get("cooldown_" + str(band), opt.get("cooldown", 60))
    if now - sent.get(target, {}).get(key, 0) < 60 * delay:
        return "Cooldown"
    return ""


def advisory(opt, notices, sent, target, now, watch=(), inward=()):
    return {
        key: text
        for key, text in notices.items()
        if not decision(opt, key, sent, target, now, watch, key in inward)
    }


def trace(rt, now, key, status, device=0):
    rows = rt.data.setdefault("decisions", [])
    opts = getattr(rt, "opt", {})
    zone = getattr(rt, "zone", None)
    quiet = (
        quiet_hour(opts, datetime.fromtimestamp(now, zone).hour)
        if zone and "quiet_start" in opts and "quiet_end" in opts
        else None
    )
    context = [
        opts.get("radius"),
        opts.get("alert_radius"),
        quiet,
        len(opts.get("phones", [])),
        list(rt.data.get("pulse", {}).get("gaps", [])),
    ]
    rows.append(
        {
            "t": now,
            "event": key[:160],
            "result": status,
            "device": device,
            "stable": True,
            "context19": context,
            "evidence20": {
                "distance": rt.data.get("pulse", {}).get("nearest"),
                "wind": bool(rt.data.get("brief18", {}).get("earliest")),
                "point": (rt.data.get("brief18", {}).get("earliest") or {}).get("point"),
                "evaluated": rt.data.get("pulse", {}).get("at"),
            },
        }
    )
    del rows[:-200]
    if hasattr(rt, "revision"):
        rt.revision += 1


async def deliver(
    rt, message, signature, now, alarm=False, parts=None, report=None, subjects=(), included=None
):
    opts = rt.opt

    async def send(target):
        if not target.startswith("mobile_app_"):
            return None
        if alarm and (target in opts.get("exclude_alarm", []) or not allowed(opts, "alarm")):
            return None
        routed = dict(parts or {})
        accepted = {}
        device = (
            rt.device_numbers.setdefault(target, max(rt.device_numbers.values(), default=0) + 1)
            if hasattr(rt, "device_numbers")
            else opts.get("phones", []).index(target) + 1
        )

        def outcome(status):
            log = rt.data.setdefault("device_health", {}).setdefault(
                str(device), {"accepted": 0, "failed": 0, "excluded": 0, "duplicates": 0}
            )
            metric = {
                "Service accepted": "accepted",
                "Service error": "failed",
                "Excluded": "excluded",
                "Duplicate": "duplicates",
            }[status]
            log[metric] += 1
            log.update(last=status, at=now)
            if metric == "failed":
                log["last_error"] = now
            for key in accepted:
                trace(rt, now, key, status, device)
            for category in (
                ["alarm"] if alarm else [k for k, v in routed.items() if v and k != "intelligence"]
            ):
                reason = (
                    "Excluded"
                    if not allowed(opts, category) or target in opts.get("exclude_" + category, [])
                    else status
                )
                if category == "official" and len(subjects) > 1:
                    for uid in sorted(subjects):
                        credited = reason
                        if (
                            reason == "Service accepted"
                            and included is not None
                            and (uid not in included or included[uid] not in body)
                        ):
                            credited = "Details omitted"
                        trace(rt, now, "official · " + uid, "Digest · " + credited, device)
                    continue
                name = category + (
                    " · " + report["id"]
                    if category == "official" and report and "id" in report
                    else ""
                )
                trace(rt, now, name, reason, device)

        if isinstance(routed.get("intelligence"), dict):
            routed["intelligence"] = dict(routed["intelligence"])
            for ident in list(routed["intelligence"]):
                if opts.get("night17") and quiet_block(
                    opts, ident, target, quiet(opts, now, rt.zone)
                ):
                    trace(rt, now, ident, "Quiet hours", device)
                    del routed["intelligence"][ident]
                    continue
                if ident.startswith("area16:") and device not in rt.data.get("studio", {}).get(
                    "zones", {}
                ).get(ident[7:], {}).get("route", []):
                    trace(rt, now, ident, "Zone excluded", device)
                    del routed["intelligence"][ident]
                    continue
                why = decision(
                    opts,
                    ident,
                    rt.state["advisories"],
                    target,
                    now,
                    rt.data["watch"],
                    ident in rt.data.get("inward", []),
                )
                if why:
                    trace(rt, now, ident, why, device)
            accepted = advisory(
                opts,
                routed["intelligence"],
                rt.state["advisories"],
                target,
                now,
                rt.data["watch"],
                rt.data.get("inward", []),
            )
            routed["intelligence"] = " ".join(accepted.values())
        body = (
            message
            if not parts
            else " ".join(
                v
                for k, v in routed.items()
                if v and allowed(opts, k) and target not in opts.get("exclude_" + k, [])
            )
        )
        if not body:
            outcome("Excluded")
            record(rt, now, "Routing", "Excluded by target settings")
            return None
        compact = len(body.encode("utf-8")) > 1400 and not alarm
        if compact:
            summary = f"{len(accepted)} evidence updates. " if accepted else ""
            body = (
                summary
                + body.encode("utf-8")[:960].decode("utf-8", "ignore")
                + "… Open Fire Watch Global for details."
            )
        packet = payload(opts, target, body, alarm)
        if opts.get("mode") == "high" and not alarm:
            packet["title"] = "Watch · " + packet["title"]
        if compact and valid_path(opts.get("dashboard_path", "")):
            packet.setdefault("data", {})["url"] = opts["dashboard_path"]
        if (
            not alarm
            and parts
            and parts.get("official")
            and target not in opts.get("exclude_official", [])
            and (links := actions(opts, report))
        ):
            packet.setdefault("data", {})["actions"] = links
        if (
            opts.get("group_alerts")
            and not alarm
            and parts
            and parts.get("official")
            and report
            and report.get("id")
            and target not in opts.get("exclude_official", [])
            and allowed(opts, "official")
        ):
            topic = sha256(
                (str(getattr(rt, "place_id", opts["name"])) + "|" + report["id"]).encode()
            ).hexdigest()[:20]
            packet.setdefault("data", {})["group"] = "fwg-" + topic
        elif (
            opts.get("group_alerts")
            and not alarm
            and parts
            and allowed(opts, "advisory")
            and target not in opts.get("exclude_advisory", [])
            and parts.get("advisory")
            and signature[0] == "heat"
            and not parts.get("official")
        ):
            groups = {p.get("group") for p in rt.data.get("points", []) if p["id"] in signature[1]}
            if len(groups) == 1 and None not in groups:
                topic = sha256(
                    (
                        str(getattr(rt, "place_id", opts["name"])) + "|heat|" + str(groups.pop())
                    ).encode()
                ).hexdigest()[:20]
                packet.setdefault("data", {})["group"] = "fwg-" + topic
        key = (target, signature, None if alarm else getattr(rt, "place_id", opts["name"]))
        # Only identical single-incident bulletins can share a thread. Each
        # recipient must independently pass the usual routing and policy gates.
        if (
            opts.get("combine15")
            and not packet.get("data", {}).get("actions")
            and report
            and report.get("id")
            and not alarm
            and parts
            and body == parts.get("official")
            and len(subjects) == 1
            and "Review" not in body
            and allowed(opts, "official")
            and target not in opts.get("exclude_official", [])
        ):
            topic = sha256((report.get("agency", "") + "|" + report["id"]).encode()).hexdigest()[
                :20
            ]
            key = (
                target,
                (
                    "bulletin",
                    topic,
                    report.get("level"),
                    report.get("date"),
                    report.get("status"),
                    body,
                ),
                "global",
            )
            packet.setdefault("data", {})["group"] = "fwg-" + topic
            packet["title"] = NAME + " · " + report.get("name", report["id"])
        sent = vars(rt.client).setdefault("sent", {})
        for k in list(sent):
            if sent[k] < now - 3600:
                del sent[k]
        if key in sent and 0 <= now - sent[key] < (30 if alarm else 300):
            outcome("Duplicate")
            record(rt, now, "Duplicate", "Suppressed")
            return None
        sent[key] = now
        try:
            async with asyncio.timeout(15):
                await rt.hass.services.async_call("notify", target, packet, blocking=True)
            outcome("Service accepted")
            if accepted:
                rt.state["advisories"].setdefault(target, {}).update(dict.fromkeys(accepted, now))
            record(rt, now, "Detector" if alarm else "Advisory", "Service accepted")
        except Exception:  # noqa: BLE001
            outcome("Service error")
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
    if hasattr(rt, "save"):
        await rt.save()
    for cb in list(rt.listeners):
        cb()


def route_watch(watch, uid, phones, numbers, outermost, delay):
    """Resolve ordinal selections to private service IDs so reordering cannot retarget."""
    if (
        uid not in watch
        or type(outermost) is not int
        or outermost not in range(3)
        or type(delay) is not int
        or (delay != 0 and not 5 <= delay <= 1440)
        or not isinstance(numbers, list)
        or any(type(n) is not int or not 1 <= n <= len(phones) for n in numbers)
    ):
        raise ValueError
    watch[uid]["routing"] = {
        "phones": [phones[n - 1] for n in sorted(set(numbers))],
        "outermost": outermost,
        "delay": delay,
    }


def visible_watch(data):
    rows = {}
    for uid, row in data.get("watch", {}).items():
        rows[uid] = {k: v for k, v in row.items() if k != "routing"}
        if rule := row.get("routing"):
            rows[uid]["route"] = {
                "numbers": [
                    n for n, p in enumerate(data.get("targets", []), 1) if p in rule["phones"]
                ],
                "outermost": rule["outermost"],
                "delay": rule["delay"],
            }
    return rows
