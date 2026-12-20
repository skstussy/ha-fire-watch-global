"""Independent evidence for maps, automation edges and incident histories."""

from datetime import datetime
from math import cos, hypot, radians, sin

from .core import DAY, SAT, available, geo
from .intelligence import samples
from .monitoring import pathway


def perimeter(lat, lon, rings):
    """Nearest segment in an azimuthal equidistant projection centred on the place."""
    best = None
    for ring in rings:
        if len(ring) < 3:
            continue
        coords = []
        for x, y in ring:
            dist, az = geo(lat, lon, y, x)
            coords.append((dist * cos(radians(az)), dist * sin(radians(az))))
        for (a, b), (x, y) in zip(coords, coords[1:] + coords[:1], strict=True):
            dx, dy = x - a, y - b
            f = min(1, max(0, -(a * dx + b * dy) / (dx * dx + dy * dy or 1)))
            n = hypot(a + dx * f, b + dy * f)
            if best is None or n < best:
                best = n
    return round(best, 2) if best is not None else None


def timeline(old, status, level, now):
    log = list((old or {}).get("history", []))
    if not log or (status, level) != (log[-1][1], log[-1][2]):
        log.append([now, status, level])
    return log[:1] + log[1:][-15:]


def comparisons(data, now):
    # Select distinct groups, never issue extra requests on behalf of an unconfigured place.
    seen = set()
    routes = {}
    for p in sorted(data["points"], key=lambda x: x["km"]):
        group = p.get("group") or p["id"]
        if group in seen:
            continue
        path = pathway({**data, "points": [p]}, now)
        if not path:
            continue
        seen.add(group)
        routes["Route" if not routes else f"Route{len(routes) + 1}"] = path
        if len(routes) == 3:
            break
    return routes


def warnings(data, now):
    if data.get("type") != "FeatureCollection":
        raise ValueError
    out = []
    for feature in data["features"]:
        p = feature["properties"]
        if (
            p.get("status") != "Actual"
            or p.get("messageType") == "Cancel"
            or p.get("event")
            not in (
                "Fire Weather Watch",
                "Red Flag Warning",
                "Extreme Red Flag Warning",
                "Fire Warning",
            )
        ):
            continue
        start = int(datetime.fromisoformat(p["effective"]).timestamp())
        end = int(datetime.fromisoformat(p["expires"]).timestamp())
        if start <= now < end:
            out.append(
                {
                    "event": p["event"],
                    "expires": end,
                    "headline": str(p.get("headline") or p["event"])[:200],
                }
            )
    return out[:10]


def alarm_health(opts, states, now):
    for eid in opts.get("alarms", []):
        obj = states.get(eid)
        if (
            not obj
            or obj.state not in ("on", "off")
            or obj.attributes.get("device_class") not in ("smoke", "gas", "carbon_monoxide")
        ):
            return True
        if now - (obj.last_reported or obj.last_updated).timestamp() > DAY:
            return True
    return False if opts.get("alarms") else None


def events(d, opt, now, last, state, states):
    """Unknown data cannot clear a previous event."""
    flags = last.get("desk", {})
    result = []
    row = samples(d, "Weather", now).get(now // 3600 * 3600)
    prev = flags.get("bearing")
    bearing = None
    if row and row["wind_speed_10m"] >= d["wind_min"]:
        bearing = row["wind_direction_10m"]
        if (
            prev is not None
            and abs((bearing - prev + 180) % 360 - 180) >= 120
            and 0 <= now - flags.get("wind_at", 0) <= 5400
        ):
            result.append("reversal")
    readings = [r["value"] for r in d.get("room", []) if r["key"] == "indoor"]
    v = readings[0] if readings else None
    near = [
        r["edge"]
        for r in d.get("reports", [])
        if not r["out"]
        and not r["missing"]
        and r.get("edge") is not None
        and available(d["health"].get(r["agency"]), now)
        and (not r.get("boundary") or available(d["health"].get(r["boundary"]), now))
    ]
    any_report = any(available(d["health"].get(k), now) for k in ("BC", "US", "NSW"))
    live = sum(available(d["health"].get(key), now) for key in SAT)
    if flags.get("feeds", live) != live:
        result.append("coverage")
    new = {"bearing": bearing, "wind_at": now // 3600 * 3600, "feeds": live}
    measurements = {
        "detector_lost": alarm_health(opt, states, now),
        "room_rise": v >= opt.get("room_limit", 35) if v is not None else None,
        "edge_near": min(near) <= opt.get("inner", 5)
        if near
        else (
            False if any_report and not d.get("reports") and not d.get("reports_limited") else None
        ),
    }
    for k, value in measurements.items():
        if value and flags.get(k) is False:
            result.append(k)
        new[k] = value if value is not None else flags.get(k)
    if "edges" in d:
        if "edge_near" in result:
            result.remove("edge_near")
        armed = set(flags.get("edge_sources", []))
        prior = flags.get("edge_ids", {})
        clean = {k for k in d["edge_feeds"] if available(d["health"].get(k), now)}
        current = {key: feed for key, feed in prior.items() if feed not in clean}
        for entry in d["edges"]:
            key, feed = entry["id"], entry["feed"]
            if not available(d["health"].get(feed), now):
                continue
            if entry["edge"] <= opt.get("inner", 5):
                if key not in prior and feed in armed and "edge_near" not in result:
                    result.append("edge_near")
                current[key] = feed
            else:
                current.pop(key, None)
        new["edge_sources"] = sorted(armed | clean)
        new["edge_ids"] = current
        new["edge_near"] = bool(current)
    state["desk"] = new
    return result
