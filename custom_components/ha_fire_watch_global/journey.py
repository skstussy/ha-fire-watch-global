"""Bounded local forecast and household histories. No provider requests or device control."""

from datetime import datetime
from itertools import combinations, pairwise
from math import isfinite
from statistics import mean, median
from uuid import uuid4

from .core import DAY, available, geo
from .monitoring import METRICS, snapshot
from .perspective import match_windows
from .review import exposure

LEADS = (1, 3, 6, 12, 24, 48)
HOUR = 3600


def watch_history(draft, uid, action, now):
    """Keep edits in the same atomic save as the watch, omitting private routing values."""
    labels = {
        "watch": "Watching",
        "remove": "Watch removed",
        "ack": "Acknowledged",
        "route": "Routing updated",
        "unroute": "Routing reset",
        "reminder": "Review schedule changed",
        "escalate": "Escalation changed",
    }
    event = {
        "t": now,
        "event": "watch · " + uid,
        "result": labels[action],
        "device": 0,
        "stable": True,
    }
    draft["decisions"] = [*draft.get("decisions", [])[-199:], event]


def validate(j):
    """Validate persisted forecast and monitor records before allowing writes."""

    def require(ok):
        if not ok:
            raise TypeError("Invalid forecast or monitor history")

    def num(x):
        return type(x) in (int, float) and isfinite(x)

    require(isinstance(j, dict))
    for key in ("forecasts", "errors", "pairs", "points", "display", "alert"):
        require(isinstance(j.get(key, {}), dict))
    for key in ("forecasts", "errors"):
        for t, values in j.get(key, {}).items():
            require(
                isinstance(t, str)
                and t.isascii()
                and t.isdigit()
                and len(t) <= 11
                and isinstance(values, dict)
            )
            require(all(h in {str(i) for i in LEADS} and num(v) for h, v in values.items()))
    for key in ("alert", "display"):
        log = j.get(key, {})
        require(
            isinstance(log.get("bearings", []), list)
            and all(num(a) for a in log.get("bearings", []))
        )
        if log.get("checked") or log.get("active"):
            require(type(log.get("checked")) is int and type(log.get("horizon")) is int)
        for name in ("active", "changes"):
            values = log.get(name, [])
            require(isinstance(values, list))
            for r in values:
                require(
                    isinstance(r, dict)
                    and isinstance(r.get("id"), str)
                    and type(r.get("start")) is int
                    and type(r.get("end")) is int
                    and r["start"] < r["end"]
                    and "peak" in r
                    and (r["peak"] is None or num(r["peak"]))
                )
                if name == "changes":
                    require(
                        type(r.get("t")) is int
                        and isinstance(r.get("kinds"), list)
                        and all(isinstance(k, str) for k in r["kinds"])
                    )
    for key, size in (("energy", 2), ("history", 3), ("pair_log", 3), ("relations", 4)):
        rows = j.get(key, [])
        require(isinstance(rows, list))
        for r in rows:
            require(isinstance(r, list) and len(r) == size and type(r[0]) is int)
            require(
                all(
                    isinstance(v, str) if key in ("history", "relations") else num(v) for v in r[1:]
                )
            )
    for rows in j.get("pairs", {}).values():
        require(
            isinstance(rows, list)
            and all(isinstance(r, list) and len(r) == 5 and all(num(x) for x in r) for r in rows)
        )
    require(
        isinstance(j.get("links", []), list)
        and all(isinstance(k, str) and k.count("|") == 1 for k in j.get("links", []))
    )


def revision(log, screen, now, complete, visible=()):
    """Match only overlapping hours. Discontinuity and a rolling horizon are not withdrawals."""
    if (
        not complete
        or len(screen["hours"]) != 48
        or not all(h[1] is not None for h in screen["hours"])
    ):
        log["gap"] = True
        return []
    first = screen["hours"][0][0]
    cutoff = first + 48 * HOUR
    old = log.get("active", [])
    new = screen["windows"]
    spans = [(r["start"], r["end"]) for r in new]
    prior = [(r["start"], r["end"]) for r in old]
    links = match_windows(prior, spans)
    uninterrupted = bool(
        log.get("checked") and 0 <= now - log["checked"] <= 180 and not log.get("gap")
    )
    events = []
    active = []
    for i, (a, b) in enumerate(spans):
        prev = old[links[i]] if i in links else None
        peak = max(
            (p for t, _, p, *_ in screen["hours"] if a <= t < b and p is not None), default=None
        )
        match = next((r["id"] for r in visible if (r["start"], r["end"]) == (a, b)), None)
        uid = prev["id"] if prev else match or uuid4().hex[:10]
        row = {"id": uid, "start": a, "end": b, "peak": peak}
        active.append(row)
        kinds = []
        if not prev:
            overlaps = any(x < b and a < y for x, y in prior)
            kinds = [
                "split"
                if uninterrupted and overlaps
                else "new"
                if uninterrupted and a < log.get("horizon", 0)
                else "first"
            ]
        elif not uninterrupted:
            if log.get("gap") or row != prev:
                kinds = ["resumed"]
        else:
            if a < prev["start"]:
                kinds.append("earlier")
            if a > max(first, prev["start"]):
                kinds.append("later")
            if b > prev["end"] and prev["end"] < log["horizon"]:
                kinds.append("extended")
            if b < prev["end"]:
                kinds.append("shorter")
            if not kinds and peak != prev["peak"]:
                kinds.append("peak")
        if kinds:
            events.append({**row, "t": now, "kinds": kinds})
    for i, r in enumerate(old):
        if i not in links.values() and r["end"] > now:
            if not uninterrupted:
                events.append({**r, "t": now, "kinds": ["coverage gap"]})
                continue
            joined = any(a < r["end"] and b > r["start"] for a, b in spans)
            kind = (
                "combined"
                if joined
                else "withdrawn"
                if uninterrupted and r["start"] > now
                else "ended"
            )
            events.append({**r, "t": now, "kinds": [kind]})
    log.update(active=active, horizon=cutoff, checked=now, gap=False)
    log["changes"] = [
        e for e in (log.get("changes", []) + events)[-320:] if 0 <= now - e["t"] <= 7 * DAY
    ]
    return events if uninterrupted else []


def lead_scores(d, history, now):
    """Score the nearest observation of the forecast at or before each cut, never backfill."""
    saved = history.setdefault("forecasts", {})
    meta = d["health"].get("Air")
    if available(meta, now):
        for h in d["Air"]:
            target = h["t"]
            lag = (target - now) / HOUR
            if lag < 1 or h.get("pm2_5") is None:
                continue
            for lead in LEADS:
                if lead <= lag < lead + 1:
                    saved.setdefault(str(target), {})[str(lead)] = h["pm2_5"]
    history["forecasts"] = {
        k: v for k, v in saved.items() if -3 * DAY <= now - int(k) < d["retention"] * DAY
    }
    scores = history.setdefault("errors", {})
    samples = {}
    for t, value in d["measurements"].get("outdoor", []):
        if 0 <= value <= 10000 and t // HOUR < now // HOUR:
            samples.setdefault(str(t // HOUR * HOUR), []).append(value)
    for key, values in samples.items():
        if key in saved and int(key) >= now - d["retention"] * DAY:
            actual = mean(values)
            scores[key] = {lead: round(v - actual, 3) for lead, v in saved[key].items()}
    scores = history["errors"] = {
        k: v
        for k, v in scores.items()
        if 0 < now // HOUR * HOUR - int(k) <= DAY * (90 if d["extended"] else 30)
    }
    result = []
    for lead in LEADS:
        errors = [a[str(lead)] for a in scores.values() if str(lead) in a]
        result.append(
            [
                lead,
                len(errors),
                round(mean(map(abs, errors)), 2) if errors else None,
                round(mean(errors), 2) if errors else None,
            ]
        )
    return result


def monitors(opt, states, now):
    devices = []
    for slot in range(1, 5):
        ids = opt.get(f"channels{slot}", [])
        if not ids:
            continue
        values = []
        for eid in ids[:12]:
            s = states.get(eid)
            attrs = s.attributes if s else {}
            label = str(attrs.get("friendly_name", eid))
            kind = attrs.get("device_class")
            key = next((k for k, (c, _) in METRICS.items() if c and c == kind), None)
            if not key and any(v in (eid + " " + label).lower() for v in ("hcho", "formaldehyde")):
                key = "formaldehyde"
            sample = snapshot({key: eid}, states, now)[0] if key else {}
            if (
                kind == "battery"
                and attrs.get("unit_of_measurement") == "%"
                and not attrs.get("restored")
            ):
                t = int((s.last_reported or s.last_updated).timestamp())
                try:
                    val = float(s.state)
                    if 0 <= now - t <= DAY and 0 <= val <= 100:
                        sample = {"t": t, "value": val, "unit": "%"}
                except ValueError, TypeError:
                    pass
            if key == "outdoor" and (sample.get("value") or 0) > 10000:
                sample["value"] = None
            values.append(
                {
                    "channel": "pm25"
                    if key == "outdoor"
                    else key or ("battery" if kind == "battery" else "unmapped"),
                    "name": label[:60],
                    "value": sample.get("value"),
                    "at": sample.get("t"),
                    "unit": sample.get("unit"),
                }
            )
        devices.append(
            {
                "slot": slot,
                "name": opt.get(f"monitor{slot}") or f"Monitor {slot}",
                "area": str(opt.get(f"compare{slot}", "")).strip().casefold(),
                "values": values,
            }
        )
    return devices


def comparison(devices, book, now, margin):
    rows = []
    for a, b in combinations(devices, 2):
        if not a["area"] or a["area"] != b["area"]:
            continue
        key = f"{a['slot']}-{b['slot']}"
        readings = [
            [v for v in m["values"] if v["channel"] == "pm25" and v["value"] is not None]
            for m in (a, b)
        ]
        if not all(len(x) == 1 for x in readings):
            book.pop(key, None)
            continue
        x, y = readings[0][0], readings[1][0]
        if abs(x["at"] - y["at"]) > 300:
            book.pop(key, None)
            continue
        log = book.setdefault(key, [])
        if log and not 0 <= now - log[-1][0] <= 1800:
            log.clear()
        if not log or (x["at"] > log[-1][1] and y["at"] > log[-1][2]):
            log.append([now, x["at"], y["at"], x["value"] - y["value"], x["value"]])
            del log[:-24]
        diff = all(abs(row[3]) >= margin for row in log[-3:]) and len(log) >= 3
        same = (
            len(log) >= 6 and len({r[4] for r in log[-6:]}) > 1 and all(r[3] == 0 for r in log[-6:])
        )
        rows.append(
            {
                "pair": key,
                "delta": round(log[-1][3], 2),
                "disagree": diff,
                "same": same,
                "count": len(log),
            }
        )
    return rows


def baseline(d, now, zone):
    idx = next(
        (
            i
            for i, r in enumerate(d["room_quality"])
            if r["key"] == "outdoor" and r["status"] == "current"
        ),
        None,
    )
    if idx is None:
        return None
    r = d["room_quality"][idx]
    dt = datetime.fromtimestamp(r["at"], zone)
    day = dt.date().toordinal()
    samples = {
        row[3]: row[1]
        for row in d["book"]["profiles"].get(str(idx), [])
        if row[2] == dt.hour
        and 0 < day - row[3] <= 90
        and (datetime.fromordinal(row[3]).month % 12) // 3 == (dt.month % 12) // 3
    }
    base = median(samples.values()) if len(samples) >= 5 else None
    return {
        "value": base,
        "n": len(samples),
        "high": None if base is None else r["value"] >= base + max(10, base * 0.5),
    }


def household(d, opt, h, states, now):
    """Use only comparable completed sessions. Never operate a purifier."""
    usage = h.setdefault("energy", [])
    s = states.get(opt.get("fan_energy")) if opt.get("fan_energy") else None
    if (
        s
        and not s.attributes.get("restored")
        and s.attributes.get("unit_of_measurement") in ("Wh", "kWh")
    ):
        at = int((s.last_reported or s.last_updated).timestamp())
        try:
            v = float(s.state) * (1000 if s.attributes["unit_of_measurement"] == "kWh" else 1)
            if isfinite(v) and v >= 0 and 0 <= now - at <= 900 and (not usage or usage[-1][0] < at):
                usage.append([at, v])
        except ValueError, TypeError:
            pass
    h["energy"] = [a for a in usage[-2160:] if 0 <= now - a[0] <= DAY * d["retention"]]
    result = []
    for i, fan in enumerate(d["review"]["devices"]):
        for group in fan["summary"]:
            idx = group["index"]
            for start, end, *_ in group["sessions"]:
                before, during, after = next(
                    r[1:]
                    for a, _, rows in fan["periods"]
                    if a == start
                    for r in rows
                    if r[0] == idx
                )
                if not before:
                    continue
                energy = [(t, v) for t, v in usage if start <= t <= end] if i == 0 else []
                valid = (
                    len(energy) > 1
                    and energy[0][0] - start <= 300
                    and end - energy[-1][0] <= 300
                    and all(y[1] >= x[1] and y[0] - x[0] <= 1800 for x, y in pairwise(energy))
                )
                outdoor = [
                    v
                    for t, v in d["measurements"].get("outdoor", [])
                    if start <= t <= end and 0 <= v <= 10000
                ]
                result.append(
                    {
                        "fan": i,
                        "index": idx,
                        "start": start,
                        "end": end,
                        "pct": 100 * (before - after) / before,
                        "before": before,
                        "during": during,
                        "outdoor": median(outdoor) if outdoor else None,
                        "wh": round(energy[-1][1] - energy[0][1], 1) if valid else None,
                    }
                )
    return result


def lineage(h, d, now):
    # The nearest pairs are associations between observations, never a fire perimeter.
    points = {}
    for p in d["points"]:
        if p.get("group") and "lat" in p and "lon" in p and 0 <= now - p["t"] <= 21600:
            points.setdefault(p["group"], p)
    stamps = {k: p["id"] for k, p in list(points.items())[:100]}
    if h.get("points") == stamps or d["focus"]["gaps"] or d["limited"]:
        return
    h["points"] = stamps
    links = []
    separated = set()
    prior = set(h.get("links", []))
    for a, b in combinations(sorted(stamps), 2):
        x, y = points[a], points[b]
        distance = geo(x["lat"], x["lon"], y["lat"], y["lon"])[0]
        key = a + "|" + b
        if distance <= 3:
            links.append(key)
        elif key in prior:
            separated.add(key)
    # Prefer retained links over new candidates when the journal is saturated.
    links = sorted(links, key=lambda k: k not in prior)[:150]
    journal = h.setdefault("relations", [])
    for key in sorted((set(links) - prior) | separated):
        a, b = key.split("|")
        if a in points and b in points:
            journal.append([now, a, b, "linked" if key in links else "separated"])
    h["links"] = links
    del journal[:-160]


def summarise(rt, now, evidence, state):
    d = rt.data
    opt = rt.opt
    h = d["book"].setdefault("journey", {})
    screen = d["review"]["screen"]
    complete = not d["focus"]["gaps"] and not d["limited"]
    log = h.setdefault("display", {})

    # A heat observation ageing out is not a forecast withdrawal.
    def bearings(source):
        return sorted(
            {
                round(p["deg"], 2)
                for p in source["points"]
                if 0 <= now - p["t"] <= 21600
                and p["km"] <= 100
                and available(d["health"].get(p["source"]), now)
            }
        )

    alert_log = h.setdefault("alert", {})
    for saved, source in ((log, d), (alert_log, evidence)):
        current_bearings = bearings(source)
        if set(saved.get("bearings", [])) - set(current_bearings):
            saved["gap"] = True
        saved["bearings"] = current_bearings
    previous = len(log.get("changes", []))
    revised = revision(log, screen, now, complete)
    filtered = screen if evidence is d else exposure(d, now, evidence)
    updates = revision(alert_log, filtered, now, complete, log.get("active", []))
    for saved in (log, alert_log):
        saved["changes"] = [
            x for x in saved.get("changes", []) if 0 <= now - x["t"] < DAY * d["retention"]
        ]
    if revised or previous != len(log.get("changes", [])):
        rt.revision += 1
    last_link = h.get("relations", [])[-1:]
    lineage(h, d, now)
    if last_link != h.get("relations", [])[-1:]:
        rt.revision += 1
    for key in ("relations", "history", "pair_log"):
        h[key] = [x for x in h.get(key, []) if 0 <= now - x[0] < DAY * d["retention"]]
    dev = monitors(opt, getattr(rt.hass, "states", {}), now)
    pairs = comparison(dev, h.setdefault("pairs", {}), now, opt.get("monitor_delta", 10))
    base = baseline(d, now, rt.zone)
    sessions = household(d, opt, h, getattr(rt.hass, "states", {}), now)
    dirs = [
        row[3] if row[4] is not None and row[4] >= d["wind_min"] else None
        for row in filtered["hours"][:6]
    ]
    turns = [
        abs((a - b + 180) % 360 - 180) for a, b in pairwise(dirs) if a is not None and b is not None
    ]
    swing = max(turns) if len(turns) >= 2 else None
    old = getattr(rt, "last14", {})
    continuous = bool(old and 0 <= now - old["time"] <= 180)
    if not continuous:
        old = {}
    gear = d["focus"]["equipment"]
    stats = [["detector", i, r["status"]] for i, r in enumerate(gear)]
    stats.extend(["room", i, r["status"]] for i, r in enumerate(d["room_quality"]))
    stats.extend(["fan", i, r["status"]] for i, r in enumerate(d["review"]["devices"]))
    stats.extend(
        [
            "monitor",
            m["slot"] - 1,
            "current" if all(v["value"] is not None for v in m["values"]) else "missing",
        ]
        for m in dev
    )
    values = {f"{k} {i + 1}": v for k, i, v in stats}
    bad = sorted(
        k for k, v in values.items() if v not in ("current", "on", "off", "reporting", "alarm")
    )
    for k, v in values.items():
        if not continuous or old["values"].get(k) != v:
            h["history"].append([now, k, v])
            rt.revision += 1
    del h["history"][:-320]
    response = []
    slow = []
    for i, r in enumerate(d["room_quality"]):
        if r["key"] == "outdoor":
            continue
        completed = [
            e["below"] - e["start"]
            for k, e in d["book"].get("events", {}).items()
            if k.startswith(str(i) + "-")
            and e.get("below")
            and not e.get("gap")
            and e["name"] == r["name"]
            and e.get("limit") == r["limit"]
        ]
        typical = median(completed) if len(completed) >= 3 else None
        if (
            typical
            and r["status"] == "current"
            and r.get("event")
            and r["event"]["end"] - r["event"]["start"] > typical * 1.5
        ):
            slow.append(i)
        measured = [v[2] for v in h["pair_log"] if v[1] == i]
        response.append(
            [i, len(completed), typical, len(measured), median(measured) if measured else None]
        )
    for p in d["focus"]["possible"]:
        if p["index"] in d["focus"]["pair_indices"]:
            h["pair_log"].append([now, p["index"], p["lag"]])
    del h["pair_log"][:-160]
    fresh = {k: v for k, v in old.get("fresh", {}).items() if v >= now - 1800}
    for r in d["reports"]:
        if not r["missing"] and not r["out"] and available(d["health"].get(r["agency"]), now):
            fresh[r["id"]] = now
    shared = d["insight13"]["shared"]
    high = base["high"] if base and base["high"] is not None else None
    current = rt.last14 = {
        "time": now,
        "values": values,
        "bad": bad,
        "fresh": fresh,
        "shared": shared,
        "variable": swing >= opt.get("turn_angle", 60) if swing is not None else None,
        "high": high,
        "slow": slow,
        "pairs": [r["pair"] for r in pairs if r["disagree"]],
        "fans": [
            [s["fan"], s["index"], s["start"]]
            for s in sessions
            if now >= s["end"] + 1800 and s["pct"] >= opt.get("reduction", 25)
        ],
    }
    d["evolution"] = {
        "daily": bool(opt.get("daily14")),
        "hour": opt.get("digest_hour", 8),
        "revisions": bool(opt.get("revision14")),
        "channels": dev,
        "pairs": pairs,
        "baseline": base,
        "sessions": sessions,
        "turn": swing,
        "late": slow,
        "response": response,
        "bad": bad,
        "lead": lead_scores(d, h, now),
        "active": [] if log.get("gap") else log.get("active", []),
        "uncertain": log.get("gap", False),
    }
    if not continuous:
        return []
    events = []

    def add(key, **data):
        events.append(key)
        d["event_fields"][key] = data
        h["history"].append([now, "Trigger", key])

    for kind in ("new", "extended", "withdrawn"):
        if ids := [v["id"] for v in updates if kind in v["kinds"]]:
            add("period_" + kind, periods=ids)
    if current["variable"] and old["variable"] is False:
        add("wind_variable", degrees=swing)
    if high and old["high"] is False:
        add("outside_unusual", median=base["value"])
    for k, event in (
        ("pairs", "monitors_disagree"),
        ("slow", "slow_return"),
        ("bad", "equipment_degraded"),
    ):
        if gained := sorted(set(current[k]) - set(old[k])):
            add(event, items=gained)
    if runs := [run for run in current["fans"] if run not in old["fans"]]:
        add("fan_reduction", sessions=runs)
    if extra := sorted(set(getattr(rt, "new_peers", ())) & old["fresh"].keys()):
        add("additional_place", reports=extra)
    if len(h["history"]) > 320:
        del h["history"][:-320]
    return events


def briefs(rt, now, state, signals, local):
    """Prepare a dry-run preview and optional advisory text. Respect existing delivery policy."""
    d = rt.data
    opt = rt.opt
    roll = d["evolution"]
    t = datetime.fromtimestamp(now, rt.zone)
    today = t.date().isoformat()
    last = rt.state.get("brief14", "")
    active = roll["active"]
    count = len(active)
    line = (
        "Outlook incomplete"
        if roll["uncertain"]
        else f"{count} conditional wind alignment window(s) over 48 hours"
    )
    text = (
        f"{line}. {len(roll['bad'])} equipment checks flagged. Review sources in Fire Watch Global."
    )
    roll["preview"] = text
    state["brief14"] = last
    notes = []
    if opt.get("daily14") and local == opt.get("digest_hour", 8) and last != today:
        state["brief14"] = today
        if rt.state and getattr(rt, "brief_ready", False):
            notes.append(text)
    rt.brief_ready = True
    if opt.get("revision14"):
        for key, title in (
            ("period_new", "New"),
            ("period_extended", "Extended"),
            ("period_withdrawn", "Withdrawn"),
            ("window_earlier", "Earlier"),
        ):
            if key in signals:
                notes.append(
                    f"{title} conditional wind alignment forecast. Smoke and clearance unverified."
                )
    return " ".join(notes) if opt.get("phones") else ""
