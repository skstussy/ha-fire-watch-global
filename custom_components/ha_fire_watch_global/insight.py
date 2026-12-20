"""Measured and modelled context. Never infer a fire status or particle source."""

import itertools
import json
from hashlib import sha256

from .core import DAY, available, number
from .evidence import revision
from .intelligence import samples


def reference(r, place=""):
    return sha256(json.dumps([place, r["id"], revision(r)]).encode()).hexdigest()[:24]


def station(opt, states, now):
    values = []
    for key, units in (
        ("station_speed", {"km/h": 1, "mph": 1.609344, "m/s": 3.6, "kn": 1.852, "knots": 1.852}),
        ("station_from", {"°": 1, "deg": 1}),
    ):
        s = states.get(opt.get(key)) if opt.get(key) else None
        if not s or s.attributes.get("restored"):
            return None
        stamp = int((s.last_reported or s.last_updated).timestamp())
        try:
            value = number(s.state, 0, 500) * units[s.attributes.get("unit_of_measurement")]
        except KeyError, ValueError, TypeError:
            return None
        if not 0 <= now - stamp <= 900:
            return None
        values.append((value, stamp))
    (speed, a), (bearing, b) = values
    if speed > 500 or bearing > 360 or abs(a - b) > 300:
        return None
    return {"speed": round(speed, 2), "from": bearing % 360, "at": min(a, b)}


def aligned(d, p, w):
    return (
        w["wind_speed_10m"] >= max(0.1, d["wind_min"])
        and abs((p["deg"] - w["wind_direction_10m"] + 180) % 360 - 180) <= d["angle"]
    )


def arrivals(d, now):
    """Straight line wind screen, assuming a hypothetical emission now.
    Stop at the first missing hour or wind shift for each observation.
    """
    weather = samples(d, "Weather", now)
    start = now // 3600 * 3600
    first = weather.get(start)
    if not first:
        return []
    bins = {}
    for p in d["points"]:
        if not (
            0 <= now - p["t"] <= 21600
            and 0 < p["km"] <= 100
            and available(d["health"].get(p["source"]), now)
            and aligned(d, p, first)
        ):
            continue
        km = p["km"]
        for t in range(start, start + 21600, 3600):
            w = weather.get(t)
            if not w or not aligned(d, p, w):
                break
            km -= w["wind_speed_10m"] * (t + 3600 - max(t, now)) / 3600
            if km <= 0:
                bins[t] = bins.get(t, 0) + 1
                break
    return [{"t": t, "count": n} for t, n in sorted(bins.items())]


def exposure(rows, threshold, now):
    rows = [(t, v) for t, v in rows if 0 <= now - t <= DAY]
    seconds = above = 0
    for (t, a), (u, b) in itertools.pairwise(rows):
        if 0 < u - t <= 1800:
            seconds += u - t
            if min(a, b) >= threshold:
                above += u - t
    return {"covered": seconds, "above": above, "threshold": threshold}


def capture(d, opt, now):
    """One actual report per quarter hour. Freeze the first forecast seen at least one hour ahead."""
    cut = now - DAY * d["retention"]
    archive = d.setdefault("measurements", {})
    for key in ("indoor", "outdoor"):
        rows = [pair for pair in archive.get(key, []) if cut <= pair[0] <= now]
        for r in d["room"]:
            if r["key"] != key or r["value"] is None or (rows and rows[-1][0] >= r["t"]):
                continue
            if rows and rows[-1][0] // 900 == r["t"] // 900:
                rows.pop()
            rows.append([r["t"], r["value"]])
        archive[key] = rows[-673:]
    d["duration"] = exposure(archive["indoor"], opt.get("room_limit", 35), now)
    predictions = {
        p["t"]: p
        for p in d.get("predictions", [])
        if cut <= p["t"] <= now + DAY * 2 and p["saved"] <= now
    }
    for r in d["outlook"]:
        if r["pm"] is not None and r["t"] >= now + 3600:
            predictions.setdefault(
                r["t"], {"saved": now, "t": r["t"], "pm": r["pm"], "wind": r.get("wind")}
            )
    d["predictions"] = list(predictions.values())
    checks = []
    for t, v in archive["outdoor"]:
        p = predictions.get(t // 3600 * 3600)
        if p:
            checks.append({**p, "sample": t, "value": v})
    d["verification"] = {
        "n": len(checks),
        "latest": checks[-1] if checks else None,
        "mae": round(sum(abs(p["pm"] - p["value"]) for p in checks) / len(checks), 2)
        if checks
        else None,
    }


def inspect_place(d, opt, states, now, previous, state, alert_outlook=None):
    capture(d, opt, now)
    d["station"] = station(opt, states, now)
    d["station_enabled"] = bool(opt.get("station_speed") or opt.get("station_from"))
    d["arrivals"] = arrivals(d, now)
    d["nearest_edge"] = min(
        (v["edge"] for v in d.get("edges", []) if available(d["health"].get(v["feed"]), now)),
        default=None,
    )
    views = alert_outlook or d["outlook"]
    instant = views[0]["aligned"]
    outside = next((r["value"] for r in d["room"] if r["key"] == "outdoor"), None)
    flags = {
        "wind_window": instant,
        "particle_overlap": (instant and outside >= d["threshold"])
        if instant is not None and outside is not None
        else None,
    }
    old = previous.get("observed", {})
    state["observed"] = {k: v if v is not None else old.get(k) for k, v in flags.items()}
    events = [k for k, v in flags.items() if v and old.get(k) is False]
    window = views[1 : 1 + int(opt.get("lead", 6))]
    previous_start = old.get("next_window")
    start = next((r["t"] for r in window if r["aligned"]), 0)
    if not window or any(r["aligned"] is None for r in window):
        start = previous_start
    if previous_start and previous_start > now and previous_start != start:
        events.append("window_shift")
    state["observed"]["next_window"] = start
    return events
