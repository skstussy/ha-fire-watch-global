"""Pure calculations. All internal times are UTC seconds, distances in km."""

import csv
import math
from datetime import UTC, datetime
from io import StringIO

R = 6371.0088
DAY = 86400
LIMIT = 1500
SAT = {
    "NOAA-20": "noaa-20-viirs-c2/csv/J1_VIIRS_C2",
    "NOAA-21": "noaa-21-viirs-c2/csv/J2_VIIRS_C2",
    "MODIS": "modis-c6.1/csv/MODIS_C6_1",
}
# https://firms.modaps.eosdis.nasa.gov/api/coordinates/all?format=json
BOXES = {
    "Canada": (-150, 40, -49, 79),
    "Alaska": (-180, 50, -139, 72),
    "USA_contiguous_and_Hawaii": (-160.5, 17.5, -63.8, 50),
    "Central_America": (-119.5, 7, -58.5, 33.5),
    "South_America": (-112, -60, -26, 13),
    "Europe": (-26, 34, 35, 82),
    "Northern_and_Central_Africa": (-27, -10, 52, 37.5),
    "Southern_Africa": (10, -36, 58.5, -4),
    "Russia_Asia": (26, 9, 180, 83.5),
    "South_Asia": (54, 5.5, 102, 40),
    "SouthEast_Asia": (88, -12, 163, 31),
    "Australia_NewZealand": (110, -55, 180, -10),
}


def region(lat, lon, radius):
    d = math.degrees(radius / R)
    if abs(lat) + d >= 90:
        return "Global"
    dx = math.degrees(math.asin(math.sin(radius / R) / math.cos(math.radians(lat))))
    fits = [
        ((e - w) * (n - s), name)
        for name, (w, s, e, n) in BOXES.items()
        if w < lon - dx and e > lon + dx and s < lat - d and n > lat + d
    ]
    return min(fits)[1] if fits else "Global"


def geo(lat, lon, a, b):
    y, z, x = map(math.radians, (lat, a, b - lon))
    h = math.sin((z - y) / 2) ** 2 + math.cos(y) * math.cos(z) * math.sin(x / 2) ** 2
    angle = math.atan2(
        math.sin(x) * math.cos(z),
        math.cos(y) * math.sin(z) - math.sin(y) * math.cos(z) * math.cos(x),
    )
    return 2 * R * math.asin(math.sqrt(min(1, h))), math.degrees(angle) % 360


def number(v, low, high):
    if isinstance(v, bool):
        raise TypeError
    v = float(v)
    if not low <= v <= high:
        raise ValueError
    return v


def parse_csv(raw, source):
    reader = csv.DictReader(StringIO(raw.decode("utf-8-sig")), strict=True)
    if not {
        "latitude",
        "longitude",
        "acq_date",
        "acq_time",
        "satellite",
        "confidence",
        "frp",
    }.issubset(reader.fieldnames or ()):
        raise ValueError("schema")
    rows = []
    for r in reader:
        lat = number(r["latitude"], -90, 90)
        lon = number(r["longitude"], -180, 180)
        stamp = datetime.strptime(r["acq_date"] + r["acq_time"].zfill(4), "%Y-%m-%d%H%M").replace(
            tzinfo=UTC
        )
        sat = r["satellite"]
        conf = r["confidence"].lower()
        if source == "MODIS":
            if sat not in ("A", "T", "Aqua", "Terra"):
                raise ValueError
            conf = str(int(number(conf, 0, 100))) + "%"
        elif conf not in ("nominal", "high", "low", "n", "h", "l") or sat != "N" + source[-2:]:
            raise ValueError
        rows.append((int(stamp.timestamp()), lat, lon, sat, conf, number(r["frp"], 0, 1e7)))
    return rows


def nearby(rows, source, lat, lon, radius, now):
    out = {}
    for t, a, b, sat, conf, frp in rows:
        if t > now + 300:
            raise ValueError("future data")
        if t < now - DAY or abs(a - lat) > radius / 110:
            continue
        distance, direction = geo(lat, lon, a, b)
        if distance <= radius:
            uid = f"{sat}/{t}/{a}/{b}"
            out[uid] = {
                "id": uid,
                "t": t,
                "lat": a,
                "lon": b,
                "source": source,
                "sat": sat,
                "conf": conf,
                "frp": frp,
                "km": round(distance, 4),
                "deg": round(direction, 2),
            }
    return out


FIELDS = {
    "Weather": {
        "wind_speed_10m": (0, 600),
        "wind_direction_10m": (0, 360),
        "wind_gusts_10m": (0, 700),
        "temperature_2m": (-100, 75),
        "relative_humidity_2m": (0, 100),
        "precipitation": (0, 2000),
    },
    "Air": {"pm2_5": (0, 10000), "pm10": (0, 10000)},
}


def forecast(data, source, now, hours=12):
    h = data["hourly"]
    start = int(now // 3600) * 3600
    i = h["time"].index(start)
    output = []
    for j in range(i, i + hours):
        t = h["time"][j]
        if t != start + 3600 * (j - i):
            raise ValueError("hour gap")
        output.append(
            {"t": t, **{k: number(h[k][j], *bounds) for k, bounds in FIELDS[source].items()}}
        )
    return output


def fresh(meta, now):
    if meta and meta.get("context_until"):
        return meta["at"] <= now < meta["context_until"]
    return bool(
        meta
        and 0 <= now - meta["at"] <= min(3 * 3600, meta["interval"] + 1800)
        and now - meta["stamp"] <= 3 * 3600
    )


def available(meta, now):
    return fresh(meta, now) and not meta["error"]


def initialized(previous):
    return set(previous.get("sources", list(SAT) if previous.get("ready") else []))


def evaluate(data, now):
    health = data["health"]
    recent = [
        p
        for p in data["points"]
        if 0 <= now - p["t"] <= DAY and available(health.get(p["source"]), now)
    ]
    complete = all(fresh(health.get(s), now) and not health[s]["error"] for s in SAT)

    def hour(key):
        if fresh(health.get(key), now) and not health[key]["error"]:
            return next((r for r in data[key] if r["t"] <= now < r["t"] + 3600), None)

    w = hour("Weather")
    air = hour("Air")
    # Screen for wind FROM the direction of a recent observation, never a plume prediction.
    aligned = [
        p
        for p in recent
        if w
        and w["wind_speed_10m"] >= data.get("wind_min", 5)
        and now - p["t"] <= 21600
        and p["km"] <= 100
        and abs((p["deg"] - w["wind_direction_10m"] + 180) % 360 - 180) <= data.get("angle", 30)
    ]
    return {
        "detections": len(recent) if recent or complete else None,
        "nearest": min((p["km"] for p in recent), default=None),
        "smoke": True if aligned else False if complete and w and not data["limited"] else None,
        "wind": w and w["wind_speed_10m"],
        "pm25": air and air["pm2_5"],
        "coverage": complete and not data["limited"],
        "baseline": complete,
    }


def quiet_hour(settings, local_hour):
    start, end = settings["quiet_start"], settings["quiet_end"]
    return (local_hour - start) % 24 < (end - start) % 24


def notice(data, previous, now, local_hour, settings, capture=None):
    current = evaluate(data, now)
    ids = {
        p["id"]: p["t"]
        for p in data["points"]
        if p["t"] <= now and available(data["health"].get(p["source"]), now)
    }
    prior = previous.get("ids", {})
    healthy = {k for k in SAT if available(data["health"].get(k), now)}
    started = initialized(previous)
    new = [
        p
        for p in data["points"]
        if p["id"] in ids
        and p["source"] in started
        and p["id"] not in prior
        and now - p["t"] <= 21600
        and p["km"] <= settings["alert_radius"]
    ]
    smoke = current["smoke"]
    state = {
        "ids": {**{k: v for k, v in prior.items() if now - v <= DAY}, **ids},
        "smoke": previous.get("smoke") if smoke is None else smoke,
        "ready": bool(healthy or started),
        "sources": sorted(healthy | started),
    }
    if not previous.get("ready"):
        return state, None
    wind_edge = smoke and previous.get("smoke") is False
    if capture is not None and (new or wind_edge):
        capture.append(
            {
                "t": now,
                "key": "satellite",
                "nearest": min((p["km"] for p in new), default=None),
                "wind": bool(wind_edge),
            }
        )
    if quiet_hour(settings, local_hour):
        return state, None
    messages = []
    if new:
        messages.append(
            f"{len(new)} new satellite heat detection(s), nearest {min(p['km'] for p in new):.1f} km. Fire unconfirmed."
        )
    if wind_edge:
        messages.append("Wind aligns with recent heat. Smoke exposure is possible, unverified.")
    return state, " ".join(messages) or None
