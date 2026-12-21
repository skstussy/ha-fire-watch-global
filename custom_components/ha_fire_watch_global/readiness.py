"""Local evidence summaries. No network, notification or HA side effects."""

from collections import defaultdict
from datetime import datetime
from statistics import median

from .alerts import allowed, decision, quiet, quiet_block
from .core import DAY, SAT, available
from .monitoring import snapshot


def room_stats(rows, current, now, zone, limit):
    """Compare only similar local hours on distinct earlier dates."""
    # Time alone must never change the classification of the last reading.
    clock = datetime.fromtimestamp(rows[-1][0] if rows else now, zone)
    by_hour = defaultdict(lambda: defaultdict(list))
    samples = []
    for stamp, value in rows:
        if not 0 <= now - stamp <= 7 * DAY:
            continue
        local = datetime.fromtimestamp(stamp, zone)
        by_hour[local.hour][local.date()].append(value)
        samples.append((stamp, value, local))
    cache = {}

    def typical(local):
        key = (local.hour, local.date())
        if key not in cache:
            values = [median(v) for day, v in by_hour[local.hour].items() if day < local.date()]
            cache[key] = (round(median(values), 1) if len(values) >= 3 else None, len(values))
        return cache[key]

    base, days = typical(clock)
    status = "missing" if current is None else "current"
    if current is not None:
        recent = [(t, v) for t, v in rows if 0 <= now - t <= 7 * 3600]
        if current > 10000:
            status = "range"
        elif (
            len(recent) >= 24
            and recent[-1][0] - recent[0][0] >= 21600
            and len({v for t, v in recent}) == 1
        ):
            status = "constant"
    # Continuous, observed intervals only. A return requires three readings.
    start = previous = None
    returned = None
    lows = []
    if status == "current":
        for stamp, value, local in samples:
            sample_base, _ = typical(local)
            if sample_base is None:
                start = None
                lows = []
                continue
            if previous is not None and stamp - previous > 1800:
                start = None
                lows = []
            previous = stamp
            if value >= limit and value > sample_base + 5:
                if start is None:
                    start = stamp
                lows = []
                returned = None
            elif start is not None and value <= sample_base + 5 and value < limit:
                lows.append(stamp)
                if len(lows) >= 3:
                    returned = {"t": stamp, "duration": stamp - start}
                    start = None
                    lows = []
            else:
                lows = []
    if previous is not None and now - previous > 1800:
        start = None
    return {
        "baseline": base,
        "days": days,
        "status": status,
        "returned": returned,
        "since": start,
        "value": current,
        "at": rows[-1][0] if rows else None,
    }


def rooms(d, opt, states, now, zone):
    result = []
    logs = d["room_samples"]
    for key, eid in [
        ("indoor", opt.get("indoor")),
        ("outdoor", opt.get("outdoor")),
        *[("room", s) for s in opt.get("rooms", [])[:8]],
    ]:
        if not eid:
            continue
        obj = states.get(eid)
        reading = snapshot({"indoor": eid}, states, now)[0]
        value = reading["value"]
        if key == "room":
            rows = [r for r in logs.get(eid, []) if 0 <= now - r[0] <= d["retention"] * DAY]
            if value is not None and value <= 10000 and (not rows or reading["t"] > rows[-1][0]):
                if rows and rows[-1][0] // 900 == reading["t"] // 900:
                    rows.pop()
                rows.append([reading["t"], value])
            logs[eid] = rows[-673:]
        else:
            rows = d["measurements"].get(key, [])
        result_row = room_stats(
            rows,
            value,
            now,
            zone,
            d["threshold"] if key == "outdoor" else opt.get("room_limit", 35),
        )
        if obj and value is None:
            result_row["status"] = (
                "stale"
                if not 0 <= now - reading.get("t", 0) <= 1800
                else "units"
                if obj.attributes.get("unit_of_measurement") not in ("µg/m³", "μg/m³", "ug/m³")
                else "invalid"
            )
        name = str(obj.attributes.get("friendly_name") or eid) if obj else eid
        result.append({**result_row, "name": name[:80], "key": key})
    d["room_quality"] = result


def evolution(d, now):
    # Anchor windows to completed acquisition hours. Only compare if covered.
    end = d["analysis"]["end"]
    groups = defaultdict(lambda: {"bins": [0] * 4, "feeds": set(), "last": 0})
    for p in d["points"]:
        if not 0 <= now - p["t"] <= 12 * 3600 + 3600 or not available(
            d["health"].get(p["source"]), now
        ):
            continue
        row = groups[p.get("group") or p["id"]]
        row["last"] = max(row["last"], p["t"])
        if now - p["t"] <= 21600:
            row["feeds"].add(p["source"])
        idx = (p["t"] - end) // 10800 + 4
        if 0 <= idx < 4:
            row["bins"][idx] += 1
    result = []
    for uid, row in groups.items():
        a, b, c, e = row["bins"]
        trend = "limited"
        if d["analysis"]["covered"] and a + b and c + e:
            trend = (
                "variable"
                if (a - b) * (b - c) < 0 and (b - c) * (c - e) < 0
                else "more"
                if c + e > a + b
                else "fewer"
                if c + e < a + b
                else "level"
            )
        result.append({**row, "id": uid, "feeds": sorted(row["feeds"]), "trend": trend})
    return sorted(result, key=lambda r: (-len(r["feeds"]), -r["last"]))


def assess(d, opt, states, now, zone, last, state, evidence=None):
    rooms(d, opt, states, now, zone)
    tracks = evolution(d, now)
    complete = not d["limited"] and all(available(d["health"].get(k), now) for k in SAT)
    many = [r["id"] for r in tracks if len(r["feeds"]) >= 2]
    recent = sum(r["recent"]["count"] for r in d["analysis"]["rows"])
    prior = sum(r["previous"]["count"] for r in d["analysis"]["rows"])
    high = d["analysis"]["covered"] and recent - prior >= opt.get("change_count", 5)
    measured = next(
        (
            r["value"]
            for r in d["room_quality"]
            if r["key"] == "outdoor" and r["status"] == "current"
        ),
        None,
    )
    aligned = d["outlook"][0]["aligned"]
    pm = d["outlook"][0].get("pm")
    facts = {
        "wind": aligned,
        "outdoor": None if measured is None else measured >= d["threshold"],
        "model": None if pm is None else pm >= d["threshold"],
        "plume": d.get("overhead_until", 0) > now
        if available(d["health"].get("NOAA"), now)
        else None,
    }
    count = sum(v is True for v in facts.values())
    mask = sorted(k for k, v in facts.items() if v is not None)
    d["brief"] = {
        "at": now,
        "groups": tracks[:24],
        "multiple": len(many),
        "facts": facts,
        "count": count,
        "recent": recent,
        "previous": prior,
        "comparable": d["analysis"]["covered"],
    }
    # Preserve unfiltered display data. Automation evidence observes mute settings.
    if evidence is not None:
        from .command import comparisons

        filtered = {**d, "points": evidence["points"]}
        many = [r["id"] for r in evolution(filtered, now) if len(r["feeds"]) >= 2]
        high = d["analysis"]["covered"] and sum(
            r["recent"]["count"] - r["previous"]["count"]
            for r in comparisons(filtered, now)["rows"]
        ) >= opt.get("change_count", 5)
        aligned = evidence["outlook"][0]["aligned"]
        facts = {**facts, "wind": aligned}
        count = sum(v is True for v in facts.values())
        mask = sorted(k for k, v in facts.items() if v is not None)
    old = last.get("readiness", {})
    # Track the start of each episode per configured room across outages and restarts.
    returns = dict(old.get("episodes", {}))
    recovered = False
    for i, room in enumerate(d["room_quality"]):
        event = room["returned"]
        if not event:
            continue
        episode = event["t"] - event["duration"]
        if episode > returns.get(str(i), 0):
            returns[str(i)] = episode
            recovered |= 0 <= now - event["t"] <= 1800

    warning = d.get("regional_warning") or {}
    warning_id = warning.get("identifier")
    waiting = (
        old.get("warning") == "Active"
        and old.get("warning_until", 0) > now
        and (
            warning.get("status") == "Unavailable or expired"
            or (
                warning.get("status") == "Cancelled"
                and old.get("warning_id") not in warning.get("references", [])
            )
        )
    )
    new = state["readiness"] = {
        "warning_until": old["warning_until"] if waiting else warning.get("expires") or 0,
        "complete": complete,
        "many": many[:250],
        "overflow": len(many) > 250,
        "rise": high if d["analysis"]["covered"] else None,
        "coverage": mask,
        "support": count,
        "episodes": returns,
        "samples": [rows[-1] if rows else None for rows in d["room_samples"].values()],
        "warning": "Active" if waiting else warning.get("status"),
        "warning_id": old.get("warning_id") if waiting else warning_id,
    }
    signals = []
    if old:
        if complete and old["complete"]:
            if (
                not old.get("overflow")
                and not new["overflow"]
                and set(new["many"]) - set(old["many"])
            ):
                signals.append("multi_satellite")
            if high and old["rise"] is False:
                signals.append("heat_increase")
            if mask == old["coverage"] and count != old["support"] and aligned is not None:
                signals.append("smoke_stronger" if count > old["support"] else "smoke_weaker")
        if recovered and "episodes" in old:
            signals.append("air_return")
        if old["complete"] and not complete:
            signals.append("essential_loss")
        if (
            new["warning"] == "Cancelled"
            and old["warning"] == "Active"
            and old.get("warning_id")
            and old["warning_id"] in warning.get("references", [])
        ):
            signals.append("warning_cancelled")
    if signals:
        d["milestones"] = [{"t": now, "kind": k} for k in signals] + d.get("milestones", [])
        d["milestones"] = d["milestones"][:80]
    return signals


def replay(log, opt, watch, zone, devices):
    """Re-evaluate captured advisory and zone events with current rules, no dispatch or writes."""
    history = {}
    result = []
    for event in log:
        key, t = event["key"], event["t"]
        if key == "satellite":
            kinds = []
            if event["nearest"] is not None and event["nearest"] <= opt["alert_radius"]:
                kinds.append("heat")
            if event["wind"]:
                kinds.append("wind")
            for target in opt.get("phones", []):
                reason = (
                    "Outside radius"
                    if not kinds
                    else "Quiet hours"
                    if quiet(opt, t, zone)
                    else "Snoozed"
                    if event["paused"]
                    else "Category excluded"
                    if target in opt.get("exclude_advisory", []) or not allowed(opt, "advisory")
                    else "Would advise"
                )
                result.append(
                    {
                        "t": t,
                        "device": devices.get(target),
                        "key": " + ".join(kinds) or "heat",
                        "reason": reason,
                    }
                )
            continue
        idx = int(key.split(":")[1])
        for target in opt.get("phones", []):
            reason = (
                "Category off"
                if not opt.get("intelligent")
                else "Zone disabled"
                if not opt.get(("notify_inner", "notify_middle", "notify_outer")[idx])
                else "Quiet hours"
                if quiet_block(opt, key, target, quiet(opt, t, zone))
                else "Snoozed"
                if event["paused"]
                else decision(opt, key, history, target, t, watch, event.get("inward", False))
            )
            if not reason:
                history.setdefault(target, {})[key] = t
            result.append(
                {
                    "t": t,
                    "device": devices.get(target),
                    "key": key,
                    "reason": reason or "Would advise",
                }
            )
    return result[-200:]
