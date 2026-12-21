"""Thirty-day summaries, measured indoor context and wind-path comparisons."""

from urllib.parse import urlencode

from .core import DAY, available, number

METRICS = {
    "outdoor": ("pm25", {"µg/m³", "μg/m³", "ug/m³"}),
    "indoor": ("pm25", {"µg/m³", "μg/m³", "ug/m³"}),
    "dust": ("pm10", {"µg/m³", "μg/m³", "ug/m³"}),
    "aqi": ("aqi", {None, "", "AQI"}),
    "co": ("carbon_monoxide", {"ppm"}),
    "co2": ("carbon_dioxide", {"ppm"}),
    "temp": ("temperature", {"°C", "°F"}),
    "rh": ("humidity", {"%"}),
    "voc": ("volatile_organic_compounds", {"µg/m³", "μg/m³", "mg/m³"}),
    "formaldehyde": (None, {"µg/m³", "μg/m³", "mg/m³", "ppm", "ppb"}),
}


def snapshot(opts, states, now):
    output = []
    for k, (kind, units) in METRICS.items():
        eid = opts.get(k)
        if not eid:
            continue
        row = {"key": k, "entity": eid, "value": None}
        output.append(row)
        obj = states.get(eid)
        if not obj or obj.attributes.get("restored"):
            continue
        a = obj.attributes
        u = a.get("unit_of_measurement")
        t = int((obj.last_reported or obj.last_updated).timestamp())
        row["t"] = t
        if kind and a.get("device_class") != kind or u not in units or not 0 <= now - t <= 1800:
            continue
        try:
            value = number(obj.state, -100 if k == "temp" else 0, 100 if k == "rh" else 1e6)
        except TypeError, ValueError:
            continue
        row.update(unit=u, value=value)
    return output


def indoor_log(data, readings, now):
    points = [p for p in data.get("indoor_log", []) if now - DAY <= p[0] <= now]
    current = next((r for r in readings if r["key"] == "indoor"), None)
    if current and current["value"] is not None and (not points or points[-1][0] < current["t"]):
        if points and points[-1][0] // 900 == current["t"] // 900:
            points.pop()
        points.append([current["t"], current["value"]])
    return points[-97:]


def context(data, points, now):
    """Count each observation by its own UTC day. Take maxima to avoid re-counting repeated polls."""
    day = now // DAY
    summaries = {
        s["day"]: s
        for s in data.get("days", [])
        if day - (364 if data.get("extended") else 29) <= s["day"] <= day
    }
    bins = {}
    for p in points:
        n = p["t"] // DAY
        if not day - (364 if data.get("extended") else 29) <= n <= day or p["t"] > now:
            continue
        s = bins.setdefault(n, {"day": n, "count": 0, "sites": set()})
        s["count"] += 1
        s["sites"].add((round(p["lat"], 2), round(p["lon"], 2)))
    bins.setdefault(day, {"day": day, "count": 0, "sites": set()})
    for n, b in bins.items():
        old = summaries.get(n, {})
        sites = sorted(set(old.get("sites", [])) | {f"{x},{y}" for x, y in b["sites"]})
        summaries[n] = {
            "day": n,
            "count": max(b["count"], old.get("count", 0)),
            "sites": sites[:500],
            "hours": old.get("hours", []),
            "partial": bool(
                old.get("partial")
                or len(sites) > 500
                or data["limited"]
                or n == day
                and any(
                    not available(data["health"].get(k), now)
                    for k in ("MODIS", "NOAA-20", "NOAA-21")
                )
            ),
        }
    for n, row in summaries.items():
        if day - n >= 30:
            row["sites"] = []
    return list(summaries.values())


def profile(data):
    days = data.get("days", [])
    site_days = {}
    for entry in days:
        for cell in entry["sites"]:
            site_days[cell] = site_days.get(cell, 0) + 1
    return {
        "days": [
            {
                "day": row["day"],
                "count": row["count"],
                "partial": row["partial"] or len(row.get("hours", [])) < 24,
            }
            for row in days
        ],
        "repeat": {k: v for k, v in site_days.items() if v >= 3},
    }


def windows(rows):
    slots = []
    for row in rows:
        if not row["aligned"]:
            continue
        if slots and slots[-1]["end"] == row["t"]:
            slots[-1]["end"] += 3600
        else:
            slots.append({"start": row["t"], "end": row["t"] + 3600})
    return slots


def pathway(data, now):
    if not data.get("models"):
        return None
    eligible = [
        p
        for p in data["points"]
        if 0 <= now - p["t"] <= 21600
        and 1 <= p["km"] <= 100
        and available(data["health"].get(p["source"]), now)
    ]
    if not eligible:
        return None
    p = min(eligible, key=lambda x: x["km"])
    y, x = data["location"]["latitude"], data["location"]["longitude"]
    lat, lon = p["lat"], p["lon"]
    delta = (lon - x + 180) % 360 - 180

    def series(values):
        return ",".join(str(round(v, 2)) for v in values)

    query = urlencode(
        {
            "latitude": series([lat, (lat + y) / 2, y]),
            "longitude": series([lon, ((x + delta / 2 + 180) % 360) - 180, x]),
            "hourly": "wind_speed_10m,wind_direction_10m",
            "forecast_days": 4,
            "timeformat": "unixtime",
            "wind_speed_unit": "kmh",
        }
    )
    return p, "https://api.open-meteo.com/v1/forecast?" + query


def path_hours(items, now):
    if len(items) != 3:
        raise ValueError
    result = []
    start = now // 3600 * 3600
    for item in items:
        h = item["hourly"]
        i = h["time"].index(start)
        times = h["time"][i : i + 51]
        if len(times) < 24 or times != [start + n * 3600 for n in range(len(times))]:
            raise ValueError
        result.append(
            [
                [
                    t,
                    number(h["wind_speed_10m"][i + n], 0, 600),
                    number(h["wind_direction_10m"][i + n], 0, 360),
                ]
                for n, t in enumerate(times)
            ]
        )
    return result


def route_view(data, now):
    path = data.get("path")
    if (
        not path
        or not available(data["health"].get(path.get("key", "Route")), now)
        or not available(data["health"].get(path["source"]), now)
        or not 0 <= now - path["t"] <= 21600
    ):
        return None
    parts = [
        next((r for r in series if r[0] <= now < r[0] + 3600), None) for series in path["series"]
    ]
    if not all(parts):
        return None
    return {
        "id": path["id"],
        "key": path.get("key", "Route"),
        "km": path.get("km"),
        "deg": path["deg"],
        "readings": parts,
        "agree": sum(
            r[1] >= data["wind_min"]
            and abs((r[2] - path["deg"] + 180) % 360 - 180) <= data["angle"]
            for r in parts
        ),
    }
