"""Group evidence and screen forecasts. Neither represents fire confirmation."""

import math
from collections import defaultdict
from itertools import product
from uuid import uuid4

from .core import DAY, SAT, R, available, fresh, geo, initialized


def tracks(points):
    """Retain existing IDs and match new observations to a nearby group anchor."""
    cells = defaultdict(list)
    groups = {}

    def cell(p):
        a, b = map(math.radians, (p["lat"], p["lon"]))
        return tuple(
            math.floor(x * R / 3)
            for x in (math.cos(a) * math.cos(b), math.cos(a) * math.sin(b), math.sin(a))
        )

    def add(p):
        key = p["group"]
        if key not in groups:
            groups[key] = [p, p["t"], p["t"]]
            cells[cell(p)].append(key)
        g = groups[key]
        g[1], g[2] = min(g[1], p["t"]), max(g[2], p["t"])

    for p in reversed(points):
        if p.get("group"):
            add(p)
    for p in reversed(points):
        if p.get("group"):
            continue
        candidates = []
        for address in product(*(range(i - 1, i + 2) for i in cell(p))):
            for key in cells.get(address, ()):
                anchor, first, last = groups[key]
                if first - 43200 <= p["t"] <= last + 43200:
                    d, _ = geo(p["lat"], p["lon"], anchor["lat"], anchor["lon"])
                    if d <= 3:
                        candidates.append((d, key))
        p["group"] = min(candidates)[1] if candidates else uuid4().hex[:12]
        add(p)
    return points


def samples(data, key, now):
    h = data["health"].get(key)
    if not fresh(h, now) or h["error"]:
        return {}
    return {p["t"]: p for p in data[key]}


def outlook(data, now):
    start = now // 3600 * 3600
    wind = samples(data, "Weather", now)
    air = samples(data, "Air", now)
    recent = [
        p
        for p in data["points"]
        if 0 <= now - p["t"] <= 21600
        and p["km"] <= 100
        and available(data["health"].get(p["source"]), now)
    ]
    eligible = sorted({round(p["deg"], 2) for p in recent})
    complete = not data["limited"] and all(
        fresh(data["health"].get(k), now) and not data["health"][k]["error"] for k in SAT
    )
    rows = []
    for i in range(48):
        t = start + 3600 * i
        w = wind.get(t)
        match = bool(
            w
            and w["wind_speed_10m"] >= data.get("wind_min", 5)
            and any(
                abs((angle - w["wind_direction_10m"] + 180) % 360 - 180) <= data.get("angle", 30)
                for angle in eligible
            )
        )
        rows.append(
            {
                "t": t,
                "aligned": True if match else False if w and complete else None,
                "pm": air.get(t, {}).get("pm2_5"),
                "wind": w and w["wind_direction_10m"],
                "speed": w and w["wind_speed_10m"],
            }
        )
    return rows


def weather_log(data, now):
    log = {
        a["t"]: a
        for a in data.get("archive", [])
        if now - data.get("retention", 7) * DAY <= a["t"] <= now
    }
    hour = now // 3600 * 3600
    w = samples(data, "Weather", now).get(hour)
    if w:
        log[hour] = {
            **w,
            "received": now,
            "pm": samples(data, "Air", now).get(hour, {}).get("pm2_5"),
        }
    return list(log.values())


def world_cells(rows, now):
    bins = defaultdict(int)
    for t, lat, lon, *_ in rows:
        if 0 <= now - t < DAY:
            bins[(min(89, int((lat + 90) // 2)), min(179, int((lon + 180) // 2)))] += 1
    return [[y * 2 - 89, x * 2 - 179, n] for (y, x), n in bins.items()]


def changes(data, now, settings, previous, state):
    """Evaluate optional rising edges, including across missing model hours."""
    rows = data.get("outlook", [])
    active = [
        p
        for p in data["points"]
        if 0 <= now - p["t"] <= 21600
        and available(data["health"].get(p["source"]), now)
        and p["km"] <= settings["alert_radius"]
    ]
    started = initialized(previous)
    near = settings.get("inner", 5)
    count = settings.get("activity", 5)
    level = settings.get("particles", 35)
    window = rows[1 : 1 + int(settings.get("lead", 6))]

    def signal(values):
        if any(x is True for x in values):
            return True
        return False if values and None not in values else None

    flags = {
        "nearby": any(
            p["source"] in started and p["id"] not in previous.get("ids", {}) for p in active
        ),
        "proximity": any(p["km"] <= near for p in active),
        "activity": len(active) >= count,
        "alignment": state["smoke"],
        "outlook": signal([r["aligned"] for r in window]),
        "particles": signal([r["pm"] >= level if r["pm"] is not None else None for r in window]),
        "gap": not all(
            fresh(data["health"].get(k), now) and not data["health"][k]["error"] for k in SAT
        ),
    }
    last = previous.get("flags", {})
    if flags["gap"]:
        for key in ("activity", "proximity"):
            if not flags[key]:
                flags[key] = None
    state["flags"] = {
        k: v if v is not None else last.get(k) for k, v in flags.items() if k != "nearby"
    }
    return [
        k
        for k, v in flags.items()
        if v
        and (k == "nearby" or last.get(k) is False)
        and (k == "particles" or previous.get("ready"))
    ]


MESSAGES = {
    "edge_near": "A reported perimeter is within the inner radius.",
    "room_rise": "Indoor PM2.5 crossed your threshold. Source unknown.",
    "detector_lost": "A mapped detector needs checking.",
    "proximity": "New inner-zone heat signal.",
    "activity": "Six-hour heat count crossed the selected threshold.",
    "outlook": "Forecast wind may align with recent heat if activity persists.",
    "particles": "Outdoor PM2.5 forecast exceeds your threshold. Source unknown.",
}
