"""Local review tools. Derived indications never change a physical alarm or an agency record."""

from datetime import date as calendar_date
from datetime import datetime, timedelta
from itertools import pairwise
from math import isfinite
from statistics import median

from .core import DAY, available, geo
from .evidence import inside


def unwrap(x, center):
    return center + (x - center + 180) % 360 - 180


def valid_zone(points, location, radius):
    if not isinstance(points, list) or not 3 <= len(points) <= 64:
        raise ValueError
    x = location["longitude"]
    ring = []
    for p in points:
        if (
            not isinstance(p, list)
            or len(p) != 2
            or not all(type(a) in (int, float) and isfinite(a) for a in p)
        ):
            raise ValueError
        lon, lat = p
        if (
            not -90 < lat < 90
            or not -180 <= lon <= 180
            or geo(location["latitude"], x, lat, lon)[0] > radius + 0.001
        ):
            raise ValueError
        ring.append((unwrap(lon, x), lat))

    def side(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    if len(set(ring)) != len(ring):
        raise ValueError
    edges = list(pairwise(ring + [ring[0]]))
    if abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in edges)) < 1e-12:
        raise ValueError
    for i, (a, b) in enumerate(edges):
        for u, v in edges[:i]:
            if a == v or b == u:
                continue
            if any(
                max(a[k], b[k]) < min(u[k], v[k]) or max(u[k], v[k]) < min(a[k], b[k])
                for k in (0, 1)
            ):
                continue
            if side(a, b, u) * side(a, b, v) <= 0 and side(u, v, a) * side(u, v, b) <= 0:
                raise ValueError
    return points


def validate_field(h, identity):
    """Reject unreadable local records before the next save can replace them."""

    def require(ok):
        if not ok:
            raise TypeError("Invalid saved field history")

    def number(x):
        return type(x) in (int, float) and isfinite(x)

    def readings(rows):
        require(isinstance(rows, list))
        for row in rows:
            require(isinstance(row, list) and len(row) == 2 and all(number(n) for n in row))

    require(isinstance(h, dict))
    for name in ("zones", "days", "rules", "zone_state", "samples", "meters", "context"):
        require(isinstance(h.get(name, {}), dict))
    require(number(h.get("tick", 0)))
    for name, width in (("journal", 4), ("signals", 2), ("disputes", 3), ("associations", 7)):
        rows = h.get(name, [])
        require(isinstance(rows, list))
        for row in rows:
            require(isinstance(row, list) and len(row) == width)
            if name == "associations":
                require(all(isinstance(x, str) for x in row[:3]))
            else:
                require(number(row[0]) and isinstance(row[1], str))
    for key, row in h.get("days", {}).items():
        require(isinstance(row, dict) and calendar_date.fromisoformat(key).isoformat() == key)
        require(
            all(
                number(row.get(k))
                for k in ("minutes", "indoor", "covered", "gap", "reports", "heat")
            )
        )
        require(number(row.get("peak", 0)))
    for key, sector in h.get("context", {}).items():
        require(str(int(key)) == key and type(sector) is int and 0 <= sector < 8)
    for rows in h.get("samples", {}).values():
        readings(rows)
    for key, meter in h.get("meters", {}).items():
        require(
            key in ("1", "2", "3", "4", "5")
            and isinstance(meter, dict)
            and isinstance(meter.get("id"), str)
        )
        readings(meter.get("rows"))
    for hits in h.get("zone_state", {}).values():
        require(isinstance(hits, list) and all(isinstance(k, str) for k in hits))
    require(len(h.get("zones", {})) <= 12 and len(h.get("rules", {})) <= 100)
    for z in h.get("zones", {}).values():
        require(isinstance(z, dict) and type(z.get("limit")) is int and 0 <= z["limit"] <= 100)
        require(isinstance(identity, list) and len(identity) == 3)
        location = {"latitude": identity[0], "longitude": identity[1]}
        valid_zone(z.get("ring"), location, identity[2])
        validate_policy(z)
        valid_holes(z["ring"], z.get("holes", []), location, identity[2])


def valid_holes(outer, holes, location, radius):
    if not isinstance(holes, list) or len(holes) > 4:
        raise ValueError
    x = location["longitude"]

    def project(r):
        return [(unwrap(a, x), b) for a, b in r]

    def crosses(a, b):
        def side(p, q, r):
            return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])

        for p, q in pairwise(a + [a[0]]):
            for u, v in pairwise(b + [b[0]]):
                if any(
                    max(p[i], q[i]) < min(u[i], v[i]) or max(u[i], v[i]) < min(p[i], q[i])
                    for i in [0, 1]
                ):
                    continue
                if side(p, q, u) * side(p, q, v) <= 0 and side(u, v, p) * side(u, v, q) <= 0:
                    return True
        return False

    ring = project(outer)
    seen = []
    for inner in holes:
        h = project(valid_zone(inner, location, radius))
        if (
            not inside(*h[0], ring)
            or crosses(h, ring)
            or any(inside(*h[0], a) or inside(*a[0], h) or crosses(a, h) for a in seen)
        ):
            raise ValueError
        seen.append(h)
    return holes


def validate_policy(z):
    if (
        z.get("tone", 0) not in range(4)
        or type(z.get("hold", 0)) is not int
        or not 0 <= z.get("hold", 0) <= 1440
        or not isinstance(z.get("route", []), list)
        or not all(type(n) is int and n > 0 for n in z.get("route", []))
    ):
        raise ValueError


def edit_field(d, msg, now):
    log = d["book"].setdefault("field", {})
    key = msg["uid"].strip()
    if not key or len(key) > 60:
        raise ValueError
    if msg["action"] == "associate":
        report = next((r for r in d["reports"] if r["id"] == key), None)
        group = msg.get("label", "")
        if not report or not any(p.get("group") == group for p in d["points"]):
            raise ValueError
        value = msg.get("delay")
        if value not in (-1, 0, 1):
            raise ValueError
        rules = log.setdefault("rules", {})
        token = key + "|" + group
        if value == 0:
            rules.pop(token, None)
        else:
            if len(rules) >= 100 and token not in rules:
                raise ValueError
            rules[token] = value
        log["journal"] = (
            log.get("journal", [])
            + [[now, key, group, {-1: "Dismissed", 1: "Linked locally", 0: "Automatic"}[value]]]
        )[-180:]
        log.pop("signature", None)
        return
    zones = log.setdefault("zones", {})
    mask = zones.get(key, {}).get("limit") == 0
    if msg["action"] == "remove_polygon":
        if key not in zones:
            raise ValueError
        del zones[key]
    else:
        if len(zones) >= 12 and key not in zones:
            raise ValueError
        limit = msg.get("delay")
        if type(limit) is not int or not 0 <= limit <= 100:
            raise ValueError
        route = msg.get("numbers", [])
        if any(n not in [a.get("history_number") for a in d.get("simulation", [])] for n in route):
            raise ValueError
        policy = {"tone": msg.get("tone", 0), "hold": msg.get("hold", 0), "route": route}
        validate_policy(policy)
        zones[key] = {
            **policy,
            "ring": valid_zone(msg.get("vertices"), d["location"], d["radius"]),
            "limit": limit,
            "since": now,
        }
        zones[key]["holes"] = valid_holes(
            zones[key]["ring"], msg.get("holes", []), d["location"], d["radius"]
        )
    for records in (d["book"].get("lens", {}).get("zones", {}), log.get("zone_state", {})):
        if mask or zones.get(key, {}).get("limit") == 0:
            records.clear()
        else:
            records.pop(key, None)


def polygon_counts(zones, points, now):
    shapes = []
    inner = {}
    for name, z in zones.items():
        center = z["ring"][0][0]
        inner[name] = [[(unwrap(a, center), b) for a, b in hole] for hole in z.get("holes", [])]
        shapes.append((name, z["limit"], center, [(unwrap(a, center), b) for a, b in z["ring"]]))
    hits = {name: [] for name, n, *_ in shapes if n}
    for p in points:
        if not 0 <= now - p["t"] <= DAY or "lon" not in p:
            continue
        matches = [
            (k, n)
            for k, n, x, ring in shapes
            if inside(unwrap(p["lon"], x), p["lat"], ring)
            and not any(inside(unwrap(p["lon"], x), p["lat"], h) for h in inner[k])
        ]
        if any(n == 0 for k, n in matches):
            continue
        for name, _ in matches:
            hits[name].append(p["id"])
    return hits


def associations(d, h, now):
    # Retain the explanation for each change, including user annotations.
    reports = d["reports"]
    key = [
        [
            (
                r["id"],
                r.get("status"),
                r.get("date"),
                r.get("missing"),
                r["out"],
                r.get("matches"),
                r.get("edge"),
                hash(str(r.get("rings"))),
                bool(r.get("expires") and now >= r["expires"]),
                available(d["health"].get(r["agency"]), now),
            )
            for r in reports
        ],
        [
            (p["id"], p.get("group"))
            for p in d["points"]
            if p.get("group")
            and 0 <= now - p["t"] < DAY
            and available(d["health"].get(p.get("source")), now)
        ],
    ]
    if key == h.get("signature"):
        return
    h["signature"] = key
    groups = {}
    valid = {k for k, _ in key[1]}
    for p in d["points"]:
        if p["id"] in valid and "lon" in p:
            groups.setdefault(p["group"], []).append(p)
    # Bound point-in-polygon work even on dense feeds. Skip expensive
    # boundary comparisons once the local tick budget is exhausted.
    budget = 180000
    links = []
    previous = {(r[0], r[1]): r[2] for r in h.get("associations", [])}
    for r in reports:
        if (
            r["missing"]
            or r["out"]
            or (r.get("expires") and now >= r["expires"])
            or not available(d["health"].get(r["agency"]), now)
        ):
            continue
        uid = r["id"]
        rings = r.get("rings") or []
        candidates = set(r.get("matches", []))
        overlaps = set()
        if rings:
            cost = sum(map(len, rings))
            for k, rows in list(groups.items())[:100]:
                if cost > budget:
                    break
                budget -= cost
                point = max(rows, key=lambda row: row["t"])
                if sum(inside(point["lon"], point["lat"], ring) for ring in rings) % 2:
                    overlaps.add(k)
            candidates.update(overlaps)
        candidates.update(k for k in groups if uid + "|" + k in h.get("rules", {}))
        for k in sorted(candidates):
            pts = groups.get(k)
            if not pts:
                continue
            p = max(pts, key=lambda p: p["t"])
            override = h.get("rules", {}).get(uid + "|" + k)
            overlap = k in overlaps
            near = bool(r.get("date") and abs(p["t"] - r["date"]) <= 21600)
            status = (
                "Linked locally"
                if override == 1
                else "Dismissed"
                if override == -1
                else "Multiple cues"
                if near and (overlap or len(pts) > 1)
                else "Spatial only"
            )
            links.append([uid, k, status, overlap, near, len(pts), p["t"]])
            if len(links) >= 120:
                break
        if len(links) >= 120:
            break
    journal = h.setdefault("journal", [])
    for uid, k, s, *_ in links:
        if s != previous.get((uid, k)) and s not in ("Dismissed", "Linked locally"):
            journal.append([now, uid, k, s])
    for a, b in previous.keys() - {(r[0], r[1]) for r in links}:
        journal.append([now, a, b, "No current comparison"])
    del journal[:-180]
    h["associations"] = links


def calibration(d, h, zone, now):
    # Save direction at the cut, never substitute observed wind.
    weather = (
        {r["t"]: r.get("wind_direction_10m") for r in d["Weather"]}
        if available(d["health"].get("Weather"), now)
        else {}
    )
    ctx = h.setdefault("context", {})
    # Only bind a bearing when the matching air forecast is collected.
    if available(d["health"].get("Air"), now):
        for row in d["Air"]:
            stamp = row["t"]
            if 3600 <= stamp - now < 7200 and row.get("pm2_5") is not None:
                angle = weather.get(stamp)
                if angle is None:
                    ctx.pop(str(stamp), None)
                else:
                    ctx[str(stamp)] = int((angle + 22.5) // 45) % 8
    for k in list(ctx):
        if not -7200 <= now - int(k) <= 90 * DAY:
            del ctx[k]
    buckets = {}

    def tags(t, angle):
        dt = datetime.fromtimestamp(t, zone)
        return [
            "Day" if 6 <= dt.hour < 18 else "Night",
            ["Dec–Feb", "Mar–May", "Jun–Aug", "Sep–Nov"][dt.month % 12 // 3],
        ] + ([("N", "NE", "E", "SE", "S", "SW", "W", "NW")[angle]] if angle is not None else [])

    for k, errors in d["book"]["journey"].get("errors", {}).items():
        if "1" in errors:
            for label in tags(int(k), ctx.get(k)):
                buckets.setdefault(label, []).append(errors["1"])
    return {k: [len(v), round(median(v), 2)] for k, v in buckets.items()}


def monitor_health(roll, h, now):
    records = h.setdefault("samples", {})
    problems = []
    for m in roll["channels"]:
        for i, v in enumerate(m["values"]):
            key = f"{m['slot']}.{i + 1}"
            values = records.setdefault(key, [])
            raw = v["value"]
            high = {
                "temp": 180 if v["unit"] == "°F" else 85,
                "pm25": 10000,
                "dust": 10000,
                "co2": 100000,
                "aqi": 1000,
            }.get(v["channel"])
            if raw is None or (high and raw > high):
                values.clear()
                v["quality"] = "Unavailable" if raw is None else "Check range"
                v["value"] = None
            else:
                if values and v["at"] - values[-1][0] > 1800:
                    values.clear()
                if not values or v["at"] > values[-1][0]:
                    values.append([v["at"], raw])
                values[:] = [x for x in values[-120:] if 0 <= now - x[0] <= DAY]
                fixed = (
                    len(values) >= 8
                    and values[-1][0] - values[0][0] >= 3600
                    and len({x[1] for x in values}) == 1
                    and v["channel"] in ("pm25", "co2", "temp", "rh")
                )
                v["quality"] = "Check constant" if fixed else "Reporting"
                v["cadence"] = (
                    int(median(b[0] - a[0] for a, b in pairwise(values)))
                    if len(values) > 1
                    else None
                )
            if v["quality"] != "Reporting":
                problems.append(key)
    for pair in roll["pairs"]:
        if pair["same"] or pair["disagree"]:
            problems.append(pair["pair"])
            log = h.setdefault("disputes", [])
            item = [now, pair["pair"], pair["delta"]]
            if not any(x[1:] == item[1:] and now - x[0] < 3600 for x in log):
                log.append(item)
            del log[:-96]
    return problems


def source_order(d):
    rows = d["room_quality"]
    outer = next((r for r in rows if r["key"] == "outdoor" and r["status"] == "current"), None)
    result = []
    if not outer:
        return result
    for i, r in enumerate(rows):
        if r["key"] == "outdoor" or r["status"] != "current":
            continue
        event = r.get("event")
        if not event or event["end"] - event["start"] < 900:
            continue
        if match := next((p for p in d["focus"]["possible"] if p["index"] == i), None):
            result.append([i, "Outside first", match["lag"], event["start"]])
        else:
            samples = [
                p for p in outer.get("spark", []) if event["start"] - 1800 <= p[0] <= event["end"]
            ]
            if (
                len(samples) >= 2
                and samples[0][0] <= event["start"]
                and samples[-1][0] >= event["end"] - 300
                and all(0 < b[0] - a[0] <= 1800 for a, b in pairwise(samples))
                and max(v for _, v in samples) < outer["limit"]
                and r.get("history")
                and r["history"][-1]["bounded"]
            ):
                result.append([i, "Indoor rise only", None, event["start"]])
    return result


def support(d, evidence, now):
    wind = evidence["outlook"][0]
    heat = any(
        0 <= now - p["t"] <= 21600
        and p["km"] <= 100
        and available(d["health"].get(p["source"]), now)
        for p in evidence["points"]
    )
    air = next(
        (r for r in d["room_quality"] if r["key"] == "outdoor" and r["status"] == "current"), None
    )
    facts = {
        "Recent heat": heat if heat or not d["focus"]["gaps"] and not d["limited"] else None,
        "Wind aligned": wind["aligned"],
        "Model PM": wind.get("pm") >= d["threshold"] if wind.get("pm") is not None else None,
        "Outdoor rise": air["value"] >= air["limit"] if air else None,
        "Paired rise": bool(d["focus"]["possible"])
        if air
        and any(r["key"] != "outdoor" and r["status"] == "current" for r in d["room_quality"])
        else None,
    }
    score = sum(v is True for v in facts.values())
    return facts, score


def daily(d, h, now, zone, facts):
    days = h.setdefault("days", {})

    def date(t):
        return datetime.fromtimestamp(t, zone).date().isoformat()

    today = date(now)
    row = days.setdefault(
        today, {"heat": 0, "reports": 0, "minutes": 0, "indoor": 0, "covered": 0, "gap": 0}
    )
    last = h.get("tick", 0)
    delta = now - last
    good = not d.get("limited") and not d["focus"]["gaps"] and facts["Wind aligned"] is not None

    def account(record, seconds):
        if delta <= 180 and good and h.get("good", False):
            record["covered"] += seconds
            if h.get("aligned") and facts["Wind aligned"]:
                record["minutes"] += seconds / 60
            if h.get("indoor") and any(
                r["key"] != "outdoor" and r.get("event") for r in d["room_quality"]
            ):
                record["indoor"] += seconds / 60
        else:
            record["gap"] += seconds

    if last and delta > 0:
        if date(last) != today:
            start = int(
                datetime.combine(
                    calendar_date.fromisoformat(today), datetime.min.time(), zone
                ).timestamp()
            )
            end = int(
                datetime.combine(
                    calendar_date.fromisoformat(date(last)) + timedelta(days=1),
                    datetime.min.time(),
                    zone,
                ).timestamp()
            )
            if prior := days.get(date(last)):
                account(prior, max(0, end - last))
            account(row, max(0, now - start))
        else:
            account(row, delta)
    h.update(
        tick=now,
        good=good,
        aligned=facts["Wind aligned"],
        indoor=any(r["key"] != "outdoor" and r.get("event") for r in d["room_quality"]),
    )
    row["heat"] = max(
        row["heat"],
        sum(date(p["t"]) == today for p in d["points"] if 0 <= now - p["t"] <= DAY + 3600),
    )
    row["reports"] = max(row["reports"], d["focus"]["agency_count"])
    outer = next(
        (r for r in d["room_quality"] if r["key"] == "outdoor" and r["status"] == "current"), None
    )
    if outer:
        row["peak"] = max(row.get("peak", 0), outer["value"])
    cutoff = (
        calendar_date.fromisoformat(today) - timedelta(days=364 if d["extended"] else 29)
    ).isoformat()
    for day in list(days):
        if day < cutoff:
            del days[day]
    return row


def fans(rt, h, now):
    d = rt.data
    sessions = d["evolution"]["sessions"]
    meters = h.setdefault("meters", {})
    states = getattr(rt.hass, "states", {})
    for k in list(meters):
        if meters[k]["id"] != rt.opt.get("meter" + str(int(k) + 1)):
            del meters[k]
    for i, fan in enumerate(d["review"]["devices"]):
        if i == 0:
            continue
        eid = rt.opt.get("meter" + str(i + 1))
        if not eid:
            continue
        if meters.get(str(i), {}).get("id") != eid:
            meters[str(i)] = {"id": eid, "rows": []}
        log = meters[str(i)]["rows"]
        s = states.get(eid)
        if s and not s.attributes.get("restored"):
            unit = s.attributes.get("unit_of_measurement")
            t = int((s.last_reported or s.last_updated).timestamp())
            try:
                v = float(s.state) * (1000 if unit == "kWh" else 1)
            except ValueError, TypeError:
                v = -1
            if (
                unit in ("Wh", "kWh")
                and isfinite(v)
                and v >= 0
                and 0 <= now - t <= 900
                and (not log or log[-1][0] < t)
            ):
                log.append([t, v])
                del log[:-2160]
        for a in sessions:
            if a["fan"] != i:
                continue
            points = [(t, v) for t, v in log if a["start"] <= t <= a["end"]]
            if (
                len(points) >= 2
                and points[0][0] - a["start"] <= 300
                and a["end"] - points[-1][0] <= 300
                and all(0 < y[0] - x[0] <= 1800 and y[1] >= x[1] for x, y in pairwise(points))
            ):
                a["wh"] = round(points[-1][1] - points[0][1], 2)
    grouped = {}
    for a in sessions:
        if a["wh"] is not None and a["wh"] > 0:
            price = rt.opt.get("tariff", 0)
            a.update(
                cost=round(price * a["wh"] / 1000, 3) if price else None,
                per=round(a["pct"] * 1000 / a["wh"], 1),
            )
        if now - a["end"] >= 1800:
            grouped.setdefault((a["fan"], a["index"]), []).append(a)
    trends = []
    for (fan, idx), runs in grouped.items():
        runs.sort(key=lambda a: a["end"])
        x = runs[-1]
        ref = [
            r["pct"]
            for r in runs[:-1]
            if abs((r["end"] - r["start"]) / (x["end"] - x["start"]) - 1) <= 0.25
            and r["outdoor"] is not None
            and x["outdoor"] is not None
            and abs(r["outdoor"] - x["outdoor"]) <= 10
        ]
        if len(ref) >= 3:
            trends.append([fan, idx, median(ref), x["pct"], x["end"]])
    return trends


def advance(rt, now, evidence, state, events):
    rt.weekly15 = ""
    d = rt.data
    opt = rt.opt
    h = d["book"].setdefault("field", {})
    local = datetime.fromtimestamp(now, rt.zone)
    today = local.date().isoformat()
    roll = d["evolution"]
    zones = h.get("zones", {})
    signals = []
    prior = getattr(rt, "last15", {})
    if not 0 <= now - prior.get("time", 0) <= 180:
        prior = {}

    def emit(name, **info):
        if prior:
            signals.append(name)
            d["event_fields"][name] = info

    facts, score = support(d, evidence, now)
    mask = [k for k, v in facts.items() if v is not None]
    complete = not d["limited"] and not d["focus"]["gaps"] and facts["Wind aligned"] is not None
    if complete and prior.get("complete") and mask == prior["mask"] and score != prior["score"]:
        emit(
            "support_gained" if score > prior["score"] else "support_lost",
            before=prior["score"],
            after=score,
        )
    order = source_order(d)
    current = {(i, kind, t) for i, kind, _, t in order}
    for label, key in (("Outside first", "outside_first"), ("Indoor rise only", "indoor_first")):
        gained = [
            i
            for i, k, t in current - prior.get("order", set())
            if k == label and t >= prior.get("start", now)
        ]
        if gained:
            emit(key, rooms=gained)
    bad = monitor_health(roll, h, now)
    # Count a failing monitor once, even if several channels are affected.
    roll["checks"] = sorted(
        set(roll["bad"])
        | {("monitor " + k.split(".")[0] if "." in k else "pair " + k) for k in bad}
    )
    if new := sorted(set(bad) - set(prior.get("bad", []))):
        emit("channel_decline", channels=new)
    trend = fans(rt, h, now)
    worse = {(i, j, t) for i, j, base, value, t in trend if base - value >= opt.get("loss", 20)}
    if lost := sorted(worse - prior.get("worse", set())):
        emit("filter_decline", sessions=lost)
    if (
        additional := d["event_fields"].get("additional_place")
        if "additional_place" in events
        else None
    ):
        active = getattr(rt, "active_peers", set())
        joined = [
            uid
            for uid in additional["reports"]
            if any(
                len({p for a, u, p in active if u == uid and a == agency}) >= 2
                for agency, u, _ in active
                if u == uid
            )
        ]
        if joined:
            emit("property_joined", reports=joined)
    counts = polygon_counts(
        zones,
        [p for p in evidence["points"] if available(d["health"].get(p.get("source")), now)],
        now,
    )
    counted = not d["focus"]["gaps"] and not d["limited"]
    if counted:
        before = h.get("zone_state")
        crossed = []
        for name, ids in counts.items():
            n = zones[name]["limit"]
            if (
                before is not None
                and name in before
                and len(before[name]) < n <= len(ids)
                and set(ids) - set(before[name])
            ):
                crossed.append(name)
        if crossed:
            emit("polygon_entry", zones=crossed)
        h["zone_state"] = counts
    else:
        h.pop("zone_state", None)
    day = daily(d, h, now, rt.zone, facts)
    threshold = opt.get("duration15", 120)
    if prior.get("date") == today and prior["minutes"] < threshold <= day["minutes"]:
        emit("duration_reached", minutes=int(day["minutes"]))
    due = [
        i + 1
        for i in range(len(d["review"]["devices"]))
        if opt.get(f"filter{i + 1}") and opt[f"filter{i + 1}"] <= today
    ]
    if new := sorted(set(due) - set(prior.get("due", []))):
        emit("filter_due", fans=new)
    rt.last15 = {
        "time": now,
        "start": prior.get("start", now),
        "mask": mask,
        "score": score,
        "complete": complete,
        "bad": bad,
        "order": set(sorted(prior.get("order", set()) | current, key=lambda row: row[2])[-96:]),
        "worse": worse,
        "due": due,
        "date": today,
        "minutes": day["minutes"],
    }
    stamp = len(h.get("journal", [])), h.get("journal", [])[-1:]
    associations(d, h, now)
    if (
        signals
        or not prior
        or stamp != (len(h.get("journal", [])), h.get("journal", [])[-1:])
        or today != prior.get("date")
        or now // 3600 != prior.get("time", 0) // 3600
    ):
        rt.revision += 1
    if signals:
        h["signals"] = (h.get("signals", []) + [[now, key] for key in signals])[-160:]
    calibration_rows = calibration(d, h, rt.zone, now)
    hours = d["review"]["screen"]["hours"]
    adjusted = None
    if len(hours) > 1 and opt.get("adjust") and hours[1][2] is not None and hours[1][3] is not None:
        sector = ("N", "NE", "E", "SE", "S", "SW", "W", "NW")[int((hours[1][3] + 22.5) // 45) % 8]
        n, bias = calibration_rows.get(sector, [0, None])
        if n >= 24:
            adjusted = [sector, n, hours[1][2], max(0, round(hours[1][2] - bias, 1))]
    week = local.strftime("%G-%V")
    recent = [
        v
        for k, v in sorted(h["days"].items())
        if 0 <= (local.date() - datetime.fromisoformat(k).date()).days < 7
    ]
    text = f"Last seven calendar days · {len(recent)} recorded. {round(sum(a['minutes'] for a in recent))} min of conditional wind alignment. Check data gaps."
    state["week15"] = rt.state.get("week15")
    d["studio"] = {
        "facts": facts,
        "score": score,
        "complete": complete,
        "today": day,
        "date": today,
        "bad": bad,
        "order": order,
        "trends": trend,
        "due": due,
        "bias": calibration_rows,
        "adjusted": adjusted,
        "zones": {
            k: {**z, "count": len(counts.get(k, [])) if counted else None} for k, z in zones.items()
        },
        "week": text,
        "weekly": bool(opt.get("weekly")),
        "combine": bool(opt.get("combine15")),
        "stage": opt.get("stage15", 0),
        "dates": [opt.get(f"filter{i + 1}") for i in range(len(d["review"]["devices"]))],
        "notes": [opt.get("note" + str(i), "")[:120] for i in range(1, 5)],
    }
    if (
        opt.get("weekly")
        and local.weekday() == 0
        and local.hour == opt.get("digest_hour", 8)
        and state["week15"] != week
        and prior
        and opt.get("phones")
        and (local.hour - opt["quiet_start"]) % 24 >= (opt["quiet_end"] - opt["quiet_start"]) % 24
    ):
        state["week15"] = week
        rt.weekly15 = text
    return signals
