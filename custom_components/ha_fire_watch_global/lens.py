"""Local comparisons and advisory simulations. No provider I/O or device controls."""

from collections import Counter
from datetime import datetime
from math import cos, isfinite, radians
from statistics import median
from time import time

from .analysis import explicit_time
from .core import DAY, SAT, available

HOUR = 3600


def wind_path(p, weather, now, angle, minimum):
    """Screen a hypothetical release at 'now' using hourly, place-level surface winds."""
    target = p["km"]
    if not 0 < target <= 100 or not 0 <= now - p["t"] <= 21600:
        return None
    hour = now // HOUR * HOUR
    lo = hi = 0
    start = None
    steps = []
    for n in range(48):
        w = weather.get(hour + n * HOUR)
        if not w:
            break
        speed = w.get("wind_speed_10m")
        bearing = w.get("wind_direction_10m")
        if speed is None or bearing is None or not minimum <= speed <= 250 or speed <= 0:
            break
        diff = abs((bearing - p["deg"] + 180) % 360 - 180)
        if diff > min(60, angle):
            break
        t = max(now, w["t"])
        hours = (w["t"] + HOUR - t) / HOUR
        along = speed * cos(radians(diff))
        fast = along * 1.25
        slow = along * 0.75
        if start is None and hi + hours * fast >= target:
            start = t + round((target - hi) * HOUR / fast)
        steps.append([t, round(bearing), round(speed, 1)])
        if lo + slow * hours >= target and start is not None:
            return {
                "start": start,
                "end": t + round((target - lo) * HOUR / slow),
                "steps": steps,
                "source": p["source"],
                "km": round(target, 1),
                "deg": round(p["deg"]),
                "point": p["id"],
                "origin": p.get("group") or p["id"],
                "at": p["t"],
            }
        hi += hours * fast
        lo += hours * slow
    return None


def rank(p):
    return p["km"], -p["t"], p["source"], p["id"], p["deg"], p.get("group") or ""


def arrival(d, points, now, full):
    if not full or not available(d["health"].get("Weather"), now):
        return None
    weather = {r["t"]: r for r in d["Weather"]}
    for p in sorted(points, key=rank):
        if row := wind_path(p, weather, now, d.get("angle", 30), d.get("wind_min", 5)):
            return row
    return None


def activity(d, now):
    # Compare complete UTC days only, with matched satellites and acquisition blocks.
    day = now // DAY * DAY
    hist = {x["hour"] for x in d["history_health"] if x["feeds"] == len(SAT) and not x["limited"]}
    periods = [
        (t, sum(i in hist for i in range(t // HOUR, t // HOUR + 24)))
        for t in (day - 2 * DAY, day - DAY)
    ]
    rows = [p for p in d["points"] if day - 2 * DAY <= p["t"] < day]
    visits = Counter((p["t"] // DAY, p["sat"], p["t"] // 1800) for p in rows if p.get("sat"))
    blocks = [
        Counter((sat, slot % 48) for k, sat, slot in visits if k == date // DAY)
        for date, _ in periods
    ]
    counts = [sum(v for (k, _, _), v in visits.items() if k == date // DAY) for date, _ in periods]
    a, b = counts
    retained = d.get("retention", 7) * DAY >= now - day + 2 * DAY
    match = bool(
        retained and blocks[0] and blocks[0] == blocks[1] and all(n == 24 for _, n in periods)
    )
    label = "Insufficient comparison"
    if match:
        label = (
            "Increasing"
            if b - a >= max(2, a * 0.3)
            else "Decreasing"
            if a - b >= max(2, a * 0.3)
            else "Recurring"
        )
    elif retained and all(n == 24 for _, n in periods) and bool(a) != bool(b):
        label = "Intermittent observations"
    return {
        "label": label,
        "counts": counts,
        "hours": [n for _, n in periods],
        "blocks": [sum(x.values()) for x in blocks],
        "date": day,
        "matched": match,
        "retained": retained,
    }


def cadence(d, now):
    result = []
    for k in SAT:
        meta = d["health"].get(k) or {}
        rows = [p for p in d["points"] if p["source"] == k and 0 <= now - p["t"] < DAY]
        last = max(rows, key=lambda r: r["t"], default={})
        delay = [p["received"] - p["t"] for p in rows if p["t"] <= p.get("received", 0) <= now]
        result.append(
            [
                k,
                available(meta, now),
                meta.get("at"),
                last.get("t"),
                len({p["t"] // 1800 for p in rows}),
                int(median(delay)) if delay else None,
            ]
        )
    return result


def density(h, d, now, zone):
    """One maximum per local day and cell. Retain bounded summaries only."""
    log = h.setdefault("density", {})
    today = datetime.fromtimestamp(now, zone).date().toordinal()
    signature = [
        now // 3600,
        today,
        d.get("updated"),
        d["extended"],
        hash(tuple((p.get("lat"), p.get("lon"), p["t"]) for p in d["points"])),
    ]
    if h.get("density_at") == signature:
        return
    h["density_at"] = signature
    # Rebuild the open local day so corrections can move or remove a cell.
    if not d.get("limited"):
        log = {k: v for k, v in log.items() if v[0] != today}
    bins = Counter()
    for p in d["points"]:
        if "lat" in p and "lon" in p and 0 <= now - p["t"] <= DAY + 3600:
            date = datetime.fromtimestamp(p["t"], zone)
            bins[
                (
                    date.date().toordinal(),
                    date.month % 12 // 3,
                    round(p["lon"] * 20),
                    round(p["lat"] * 20),
                )
            ] += 1
    for (stamp, season, x, y), n in bins.items():
        key = f"{stamp}.{x}.{y}"
        log[key] = [stamp, season, x / 20, y / 20, max(n, log.get(key, [0])[-1])]
    days = 365 if d["extended"] else 30
    h["density"] = dict(
        sorted(
            ((k, v) for k, v in log.items() if 0 <= today - v[0] < days),
            key=lambda item: item[1][0],
        )[-2400:]
    )


def seasonal(h, i, r, zone, now, extended):
    key = str(i)
    series = h.setdefault("baseline", {}).setdefault(key, [])
    local = datetime.fromtimestamp(now, zone)
    day = local.date().toordinal()
    if (
        r["status"] == "current"
        and r.get("value") is not None
        and r.get("at")
        and 0 <= now - r["at"] <= 1800
    ):
        stamp = datetime.fromtimestamp(r.get("at") or now, zone)
        if stamp.date() == local.date() and stamp.hour == local.hour:
            value = [day, local.hour, local.weekday(), local.month % 12 // 3, r["value"]]
            if series and series[-1][:2] == value[:2]:
                series[-1] = value
            else:
                series.append(value)
    keep = 365 if extended else 30
    while series and day - series[0][0] >= keep:
        series.pop(0)
    eligible = [x for x in series if x[1] == local.hour and 0 < day - x[0] < keep]
    out = []
    for k, v in [(None, None), (2, local.weekday()), (3, local.month % 12 // 3)]:
        values = [a[4] for a in eligible if k is None or a[k] == v]
        out.append([len(values), round(median(values), 1) if len(values) >= 5 else None])
    return out


def rooms(h, d, now, zone):
    result = []
    for i, r in enumerate(d["room_quality"]):
        stats = seasonal(h, i, r, zone, now, d["extended"])
        if r["key"] == "outdoor":
            continue
        logs = h.setdefault("lags", {}).setdefault(str(i), [])
        for idx, label, lag, start in d["studio"]["order"]:
            if (
                idx == i
                and label == "Outside first"
                and lag is not None
                and not any(a == start for a, _ in logs)
            ):
                logs.append([start, lag])
        logs[:] = [row for row in logs if 0 <= now - row[0] < DAY * (365 if d["extended"] else 30)][
            -96:
        ]
        result.append(
            {
                "index": i,
                "stats": stats,
                "times": len(logs),
                "lag": median(x[1] for x in logs) if logs else None,
            }
        )
    return result


def equipment(d):
    result = []
    for fan, idx, base, pct, end in d["studio"]["trends"]:
        runs = [
            s
            for s in d["evolution"]["sessions"]
            if s["fan"] == fan and s["index"] == idx and s["end"] <= end and s["end"] > s["start"]
        ]
        runs.sort(key=lambda s: s["end"])
        if runs:
            s = runs[-1]
            result.append(
                {
                    "fan": fan,
                    "room": idx,
                    "speed": round(pct * HOUR / (end - s["start"]), 1),
                    "history": [round(x["pct"], 1) for x in runs[-8:]],
                    "delta": round(pct - base, 2),
                    "wh": s.get("wh"),
                    "cost": s.get("cost"),
                    "end": end,
                }
            )
    return result


def bulletins(states, ids, now):
    # Read existing HA CAP adapters only. Never promote warning text to an incident.
    result = []
    for eid in ids[:8]:
        s = states.get(eid)
        a = s.attributes if s else {}
        provider = str(a.get("attribution") or a.get("sender_name") or "Local HA input")[:90]
        status = "Unavailable"
        end = None
        try:
            if (
                s
                and not a.get("restored")
                and 0 <= now - int((s.last_reported or s.last_updated).timestamp()) <= 3600
            ):
                if s.state == "off":
                    status = "Inactive input"
                elif (
                    s.state == "on"
                    and a.get("status") == "Actual"
                    and a.get("msgType", a.get("message_type")) in ("Alert", "Update")
                ):
                    start = explicit_time(a.get("onset") or a["effective"])
                    end = explicit_time(a["expires"])
                    status = "Active warning" if start <= now < end else "Outside validity"
        except KeyError, TypeError, ValueError, OverflowError:
            pass
        result.append(
            [
                provider,
                status,
                str(a.get("event", ""))[:90] if status == "Active warning" else "",
                end,
            ]
        )
    return result


def validate(store):
    """Validate optional local aggregates during restore."""

    def number(x):
        return type(x) in (int, float) and isfinite(x)

    if not isinstance(store, dict):
        raise TypeError("Invalid comparison archive")
    for k, width in [("density", 5), ("baseline", 5), ("lags", 2), ("service", 2)]:
        data = store.get(k, {})
        if not isinstance(data, dict):
            raise TypeError(k)
        for rows in data.values():
            if not isinstance(rows, list):
                raise TypeError(k)
            for row in [rows] if k == "density" else rows:
                if (
                    not isinstance(row, list)
                    or len(row) != width
                    or not all(number(x) for x in row)
                ):
                    raise TypeError(k)
    tracked = store.get("service_rooms", {})
    if not isinstance(tracked, dict) or not all(
        isinstance(x, list) and all(type(i) is int and 0 <= i < 10 for i in x)
        for x in tracked.values()
    ):
        raise TypeError("service_rooms")
    for k in ("zones", "onsets"):
        if not isinstance(store.get(k, {}), dict) or not all(
            type(v) is int for v in store.get(k, {}).values()
        ):
            raise TypeError(k)
    for k in ("trail", "shared"):
        if not isinstance(store.get(k, []), list):
            raise TypeError(k)
        for row in store.get(k, []):
            if (
                not isinstance(row, list)
                or len(row) != 3
                or not number(row[0])
                or not isinstance(row[1], str)
                or not isinstance(row[2], str)
            ):
                raise TypeError(k)


def service(d, uid, now):
    idx = int(uid)
    if not 0 <= idx < len(d["review"]["devices"]):
        raise ValueError
    h = d["book"].setdefault("lens", {}).setdefault("service", {})
    log = h.setdefault(str(idx), [])
    if log and now - log[-1][0] < DAY:
        raise ValueError
    low = [
        room
        for a, room, base, value, _ in d["studio"]["trends"]
        if a == idx and base - value >= d["lens"]["loss"]
    ]
    d["book"]["lens"].setdefault("service_rooms", {})[str(idx)] = low
    log.append([now, int(bool(low))])
    del log[:-24]


def polygon_policy(d, h, now, pending, elapsed):
    armed = h.setdefault("zones", {})
    output = []
    for name, z in d["studio"]["zones"].items():
        if not z["limit"] or z["count"] is None or z["count"] < z["limit"] or not elapsed:
            armed.pop(name, None)
            continue
        if name in pending and z.get("route"):
            armed[name] = now
        if name in armed and now - armed[name] >= 60 * z.get("hold", 0):
            output.append(name)
            del armed[name]
    return output


def shared(rt, now, h):
    peers = vars(rt.client).get("active_reports", {})
    place = getattr(rt, "place_id", id(rt))
    previously = getattr(rt, "lens_peers", {})
    current = {}
    for agency, uid, k in getattr(rt, "active_peers", ()):
        row = peers.get(k, (None, {}))[1].get((agency, uid))
        if k != place and row:
            current.setdefault(uid, []).append(row[1])
    rt.lens_peers = current
    log = h.setdefault("shared", [])
    for uid, times in current.items():
        if len(times) != len(previously.get(uid, [])):
            log.append([now, uid, str(len(times) + 1)])
    for uid in previously.keys() - current.keys():
        log.append([now, uid, "Sharing unavailable"])
    del log[:-100]
    return {uid: sorted(times) for uid, times in current.items()}


def inspect(rt, now, evidence, events):
    d = rt.data
    opt = rt.opt
    h = d["book"].setdefault("lens", {})
    facts = d["studio"]
    points = [p for p in evidence["points"] if available(d["health"].get(p.get("source")), now)]
    feeds = cadence(d, now)
    full = all(x[1] for x in feeds) and not d["limited"] and not d["focus"]["gaps"]
    window = arrival(d, [p for p in points if 0 <= now - p["t"] <= 21600], now, full)
    trend = activity(d, now)
    density(h, d, now, rt.zone)
    mates = shared(rt, now, h)
    local = rooms(h, d, now, rt.zone)
    coverage = len([x for x in feeds if x[1]])
    previous = getattr(rt, "last16", {})
    if not 0 <= now - previous.get("time", 0) <= 180:
        previous = {}
    track = {
        "time": now,
        "full": full,
        "coverage": coverage,
        "arrival": window,
        "trend": trend,
        "bad": facts["bad"],
        "shared": mates,
    }
    old = previous.get("arrival")
    out = []

    def emit(key, **params):
        if previous:
            out.append(key)
            d["event_fields"][key] = params

    if not full and (previous.get("full") or coverage < previous.get("coverage", 0)):
        emit("coverage_declined", reporting=coverage)
    if full and previous.get("full") is False and facts["zones"]:
        emit("zone_coverage_restored", zones=list(facts["zones"]))
    notice = opt.get("arrival_lead", 120) * 60
    if window and previous.get("full") and available(d["health"].get("Weather"), now):
        same = old and old["origin"] == window["origin"]
        if (
            window["start"] - now <= notice
            and previous.get("wind")
            and (not same or old["start"] - previous["time"] > notice)
        ):
            emit(
                "arrival_soon",
                ranking="nearest",
                origin=window["origin"],
                start=window["start"],
                end=window["end"],
            )
        if (
            same
            and max(abs(old[k] - window[k]) for k in ("start", "end"))
            >= opt.get("revision_min", 30) * 60
        ):
            emit(
                "arrival_changed",
                ranking="nearest",
                origin=window["origin"],
                before=old["start"],
                start=window["start"],
                end=window["end"],
            )
    track["wind"] = available(d["health"].get("Weather"), now)
    if (
        full
        and previous.get("full")
        and trend["label"] == "Increasing"
        and (
            previous["trend"]["date"] != trend["date"] or previous["trend"]["label"] != "Increasing"
        )
        and h.get("rise_day") != trend["date"]
    ):
        emit("activity_rising", counts=trend["counts"])
        h["rise_day"] = trend["date"]
    paired = [(i, t) for i, k, _, t in facts["order"] if k == "Outside first"]
    track["paired"] = list(dict.fromkeys(previous.get("paired", []) + paired))[-96:]
    if joined := [
        i
        for i, t in paired
        if (i, t) not in previous.get("paired", []) and t >= previous.get("since", now)
    ]:
        emit("ingress_review", rooms=joined)
    track["since"] = previous.get("since", now)
    elevated = [
        i
        for i in d["focus"]["sustained"]
        if d["room_quality"][i]["key"] != "outdoor" and d["room_quality"][i]["status"] == "current"
    ]
    # Missing measurements cannot establish recovery.
    unknown = {i for i, r in enumerate(d["room_quality"]) if r["status"] != "current"}
    track["elevated"] = list(set(elevated) | (unknown & set(previous.get("elevated", []))))
    track["multi"] = len(elevated) >= 2 or (
        previous.get("multi", False) and len(track["elevated"]) >= 2
    )
    if len(elevated) >= 2 and not previous.get("multi"):
        emit("rooms_elevated", rooms=elevated)
    healthy = {
        f"{m['slot']}.{i + 1}"
        for m in d["evolution"]["channels"]
        for i, v in enumerate(m["values"])
        if v["quality"] == "Reporting"
    }
    if restored := sorted(healthy.intersection(previous.get("bad", []))):
        emit("channel_restored", channels=restored)
    if gained := [
        uid
        for uid, times in mates.items()
        if uid in previous.get("shared", {})
        and len(times) > len(previous["shared"][uid])
        and uid in getattr(rt, "new_peers", set())
    ]:
        emit("shared_expanded", reports=gained)
    loss = opt.get("loss", 20)
    for idx, room, base, value, end in facts["trends"]:
        log = h.get("service", {}).get(str(idx), [])
        if (
            log
            and log[-1][1]
            and room in h.get("service_rooms", {}).get(str(idx), [])
            and end > log[-1][0]
            and base - value < loss
            and previous
            and any(
                s["fan"] == idx
                and s["index"] == room
                and s["end"] == end
                and s["start"] >= log[-1][0]
                for s in d["evolution"]["sessions"]
            )
        ):
            pending = h["service_rooms"][str(idx)]
            pending.remove(room)
            if not pending:
                emit("service_recovery", fan=idx + 1, room=room)
                log[-1][1] = 0
            break
    names = (
        d["event_fields"].get("polygon_entry", {}).get("zones", [])
        if "polygon_entry" in events
        else []
    )
    routed = polygon_policy(d, h, now, names, bool(previous))
    rt.notices16 = {
        "area16:" + name: f"Custom zone {name} · threshold reached. Heat is unconfirmed."
        for name in routed
    }
    if opt.get("restore_notice") and full and previous.get("full") is False:
        rt.notices16["restored16"] = (
            "Satellite feeds reporting again. Review gaps and current conditions."
        )
    if opt.get("arrival_notice") and "arrival_soon" in out:
        rt.notices16["arrival16"] = (
            "Conditional transport window approaching. Smoke unverified. Review wind and measurements."
        )
    if routed or previous.get("shared") != mates:
        rt.revision += 1
    rt.last16 = track
    trail = h.setdefault("trail", [])
    for key in out:
        trail.append([now, key, str(d["event_fields"][key])[:160]])
    del trail[:-180]
    d["lens"] = {
        "override": bool(opt.get("override")),
        "arrival": window,
        "full": full,
        "feeds": feeds,
        "trend": trend,
        "rooms": local,
        "devices": equipment(d),
        "shared": mates,
        "loss": loss,
        "service": h.get("service", {}),
        "bulletins": bulletins(getattr(rt.hass, "states", {}), opt.get("bulletins", []), now),
        "arrivalNotice": bool(opt.get("arrival_notice")),
        "restoreNotice": bool(opt.get("restore_notice")),
        "lead": notice // 60,
    }
    return out


def suggest(states, entities, now=None):
    """Suggest at most one current entity per supported measurement."""
    from .monitoring import METRICS

    now = int(time()) if now is None else now
    found = {}
    for eid in sorted(entities):
        state = states.get(eid)
        if not state or not eid.startswith("sensor.") or state.attributes.get("restored"):
            continue
        try:
            if not isfinite(float(state.state)):
                continue
        except ValueError, TypeError:
            continue
        attr = state.attributes
        kind = attr.get("device_class")
        unit = attr.get("unit_of_measurement")
        stamp = int((state.last_reported or state.last_updated).timestamp())
        if not 0 <= now - stamp <= (DAY if kind == "battery" else 1800):
            continue
        if kind == "battery" and unit == "%":
            found.setdefault("battery", eid)
        for key, (device, units) in METRICS.items():
            if unit in units and (
                (device and device == kind)
                or (
                    key == "formaldehyde"
                    and (not kind or kind == "formaldehyde")
                    and any(x in eid.lower() for x in ("formaldehyde", "hcho"))
                )
            ):
                found.setdefault(device or key, eid)
    return list(dict.fromkeys(found.values()))[:12]
