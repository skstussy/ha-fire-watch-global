"""Local property summaries and transitions. No I/O or calls to notify services."""

from datetime import date, datetime
from itertools import pairwise
from math import isfinite

from .analysis import episodes
from .core import DAY, SAT, available


def hardware(states, opt, now):
    rows = []
    for key in ("alarms", "batteries"):
        for eid in opt.get(key, []):
            s = states.get(eid)
            attrs = s.attributes if s else {}
            stamp = int((s.last_reported or s.last_updated).timestamp()) if s else None
            status = "missing"
            value = None
            if s and not attrs.get("restored") and stamp <= now:
                if (
                    key == "alarms"
                    and attrs.get("device_class") in {"smoke", "gas", "carbon_monoxide"}
                    and s.state in ("on", "off")
                ):
                    status = "alarm" if s.state == "on" else "reporting"
                if key == "batteries" and attrs.get("unit_of_measurement") == "%":
                    try:
                        v = float(s.state)
                        if isfinite(v) and 0 <= v <= 100:
                            value = v
                            status = "low" if v <= 20 else "reporting"
                    except ValueError, TypeError:
                        pass
                if now - stamp > DAY:
                    status = "last_alarm" if status == "alarm" else "stale"
            rows.append(
                {
                    "name": str(attrs.get("friendly_name") or eid)[:80],
                    "kind": attrs.get("device_class") or key,
                    "at": stamp,
                    "status": status,
                    "value": value,
                }
            )
    return rows


def exposure(d, opt, now):
    """Only screen consecutive, time-ordered above-threshold readings."""
    outside = None
    elevated = []
    sustained = []
    current = []
    for i, row in enumerate(d["room_quality"]):
        role = row["key"]
        rows = (
            d["room_samples"].get(
                opt["rooms"][i - int(bool(opt.get("indoor"))) - int(bool(opt.get("outdoor")))], []
            )
            if role == "room"
            else d["measurements"].get(role, [])
        )
        rows = [(t, v) for t, v in rows if 0 <= now - t <= d["retention"] * DAY and 0 <= v <= 10000]
        limit = d["threshold"] if role == "outdoor" else opt.get("room_limit", 35)
        spans = episodes(rows, limit)
        valid = bool(rows and row["status"] == "current" and now - rows[-1][0] <= 1800)
        high = valid and row["value"] >= limit and rows[-1][1] >= limit
        if high and spans:
            elevated.append(i)
            event = spans[-1]
            if event["end"] - event["start"] >= 1800:
                sustained.append(i)
            if event["bounded"]:
                if role == "outdoor":
                    outside = (rows, event)
                else:
                    current.append((i, rows, event))
        row.update(
            limit=limit,
            peak=max((v for t, v in rows), default=None),
            elevated=sum(s["end"] - s["start"] for s in spans),
            coverage=sum(b[0] - a[0] for a, b in pairwise(rows) if 0 < b[0] - a[0] <= 1800),
            history=spans[-5:],
            spark=[[t, v] for t, v in rows if now - t <= DAY],
        )
    possible = []
    if outside:
        series, outer = outside
        for i, rows, inner in current:
            lag = inner["start"] - outer["start"]
            if (
                not 0 < lag <= 7200
                or outer["end"] - outer["start"] < 900
                or inner["end"] - inner["start"] < 900
            ):
                continue
            before = [t for t, v in rows if t <= outer["start"]]
            if not before or outer["start"] - before[-1] > 1800 or series[-1][0] < inner["start"]:
                continue
            if any(b[0] - a[0] > 1800 and b[0] > before[-1] for a, b in pairwise(rows)):
                continue
            possible.append({"index": i, "lag": lag, "at": inner["start"]})
    return elevated, sustained, possible


def lifecycle(d, now):
    """Remember agency identity through missing, corrected and explicitly resolved reports."""
    records = {
        k: v
        for k, v in d.get("lifecycles", {}).items()
        if 0 <= now - v["last"] <= d["retention"] * DAY
    }
    for r in d["reports"]:
        if (
            r["missing"]
            or not available(d["health"].get(r["agency"]), now)
            or (r.get("expires") and r["expires"] <= now)
        ):
            continue
        uid = r["id"]
        info = records.setdefault(uid, {"first": r["seen"], "closest": None, "changes": []})
        info["last"] = r["seen"]
        edge = r.get("edge")
        if edge is not None and available(d["health"].get(r.get("boundary") or r["agency"]), now):
            if info["closest"] is None or edge < info["closest"]:
                info.update(closest=edge, closest_at=now)
            if edge != info.get("edge"):
                info["edge"] = edge
                info["changes"].append([now, "boundary", edge])
        if (r["status"], r["out"]) != (info.get("status"), info.get("resolved")):
            info.update(status=r["status"], resolved=r["out"])
            info["changes"].append([now, "resolution" if r["out"] else "agency", r["status"]])
        info["changes"] = [x for x in info["changes"] if 0 <= now - x[0] <= d["retention"] * DAY][
            -32:
        ]
    d["lifecycles"] = dict(sorted(records.items(), key=lambda p: -p[1]["last"])[:160])


def monitor(d, opt, states, now, zone, last, state, evidence):
    previous = last.get("focus", {})
    gear = hardware(states, opt, now)
    elevated, sustained, possible = exposure(d, opt, now)
    lifecycle(d, now)
    missing = [k for k in SAT if not available(d["health"].get(k), now)]
    gaps = missing + (["limited"] if d["limited"] else [])
    # Never bridge a restart or more than two skipped minute checks.
    last_tick = d.get("monitor_tick")
    d["monitor_tick"] = now
    continuous = last_tick is not None and 0 <= now - last_tick <= 180
    down = ((previous.get("down") if continuous else None) or now) if gaps else None
    alarm = any(r["status"] == "alarm" for r in gear)
    old_alarm = any(r["status"] == "last_alarm" for r in gear)
    valid = [
        r for r in d.get("zone_rows", d["reports"]) if r["id"] in d["live_zones"] and not r["out"]
    ]
    inner = d["zone_counts"][0] > 0
    warning = d.get("regional_warning") or {}
    warning_active = warning.get("status") == "Active"
    due = False
    if opt.get("maintenance"):
        due = datetime.fromtimestamp(now, zone).date() >= date.fromisoformat(opt["maintenance"])
    b = d["brief"]

    def level(data):
        heat = any(
            0 <= now - p["t"] <= DAY and available(d["health"].get(p["source"]), now)
            for p in data["points"]
        )
        facts = {**b["facts"], "wind": data["outlook"][0]["aligned"]}
        support = sum(v is True for v in facts.values())
        reasons = [
            k
            for k, flag in (
                ("alarm", alarm),
                ("last_alarm", old_alarm),
                ("inner", inner),
                ("warning", warning_active),
                ("sustained", sustained),
                ("paired", possible),
                ("agency", valid),
                ("heat", heat),
                ("particles", elevated),
                ("signals", support),
            )
            if flag
        ]
        attention = (
            "alarm"
            if alarm
            else "priority"
            if old_alarm or inner or warning_active or possible or sustained
            else "watch"
            if reasons
            else "incomplete"
            if gaps
            else "monitoring"
        )
        return attention, reasons, support >= 2

    attention, reasons, _ = level(d)
    filtered, _, combined = level(evidence)
    room_keys = [str(i) for i in elevated if d["room_quality"][i]["key"] != "outdoor"]
    known = [
        str(i)
        for i, r in enumerate(d["room_quality"])
        if r["status"] == "current" and r["key"] != "outdoor"
    ]
    old_high = set(previous.get("rooms", []))
    old_high.difference_update(known)
    old_high.update(room_keys)
    fresh_pairs = []
    fresh_sustained = []
    pair_ids = dict(previous.get("pair_ids", {}))
    duration_ids = dict(previous.get("duration_ids", {}))
    for match in possible:
        i = match["index"]
        token = match["at"] // 900
        if token > pair_ids.get(str(i), -1):
            fresh_pairs.append(i)
            pair_ids[str(i)] = token
    for i in sustained:
        token = d["room_quality"][i]["history"][-1]["start"] // 900
        if token > duration_ids.get(str(i), -1):
            fresh_sustained.append(i)
            duration_ids[str(i)] = token
    pending = previous.get("expiry")
    cancelled = warning.get("status") == "Cancelled" and previous.get("warning_id") in warning.get(
        "references", []
    )
    keep = (
        pending
        and not cancelled
        and pending > now
        and warning.get("status") in ("Unavailable or expired", "Cancelled")
    )
    new = state["focus"] = {
        "pair_ids": pair_ids,
        "duration_ids": duration_ids,
        "warning_id": warning.get("identifier")
        if warning_active
        else previous.get("warning_id")
        if keep
        else None,
        "attention": filtered,
        "rooms": sorted(old_high),
        "known": sorted(set(previous.get("known", [])) | set(known)),
        "combined": combined,
        "possible": bool(possible),
        "sustained": bool(sustained),
        "down": down,
        "persistent": bool(down and now - down >= 3600),
        "due": due,
        "expiry": warning.get("expires") if warning_active else pending if keep else None,
        "mask": state["readiness"]["coverage"],
    }
    events = []
    changed = []
    if previous:
        if previous["attention"] != filtered:
            events.append("attention_change")
        if (set(room_keys) & set(previous["known"])) - set(previous["rooms"]):
            events.append("room_elevated")
            changed = sorted(
                map(int, (set(room_keys) & set(previous["known"])) - set(previous["rooms"]))
            )
        if fresh_pairs and ("pair_ids" in previous or not previous.get("possible")):
            events.append("possible_infiltration")
        if fresh_sustained and ("duration_ids" in previous or not previous.get("sustained")):
            events.append("sustained_room")
        for key, kind in (
            ("persistent", "persistent_gap"),
            ("due", "maintenance_due"),
            ("combined", "indicator_agreement"),
        ):
            if (
                new[key]
                and not previous[key]
                and (key != "combined" or previous["mask"] == new["mask"])
            ):
                events.append(kind)
        if (
            previous.get("expiry")
            and previous["expiry"] <= now
            and not warning_active
            and not cancelled
        ):
            events.append("warning_expired")
    d["focus"] = {
        "at": now,
        "attention": attention,
        "reasons": reasons,
        "gaps": gaps,
        "possible": possible,
        "sustained": sustained,
        "equipment": gear,
        "due": due,
        "maintenance": opt.get("maintenance"),
        "down": down,
        "agency_count": len(valid),
        "policy": opt.get("mode", "home"),
        "layout": opt.get("layout", "standard"),
        "changes": events,
        "room_indices": changed,
        "pair_indices": fresh_pairs,
        "duration_indices": fresh_sustained,
    }
    if events:
        d["milestones"] = ([{"kind": k, "t": now} for k in events] + d["milestones"])[:80]
    return events
