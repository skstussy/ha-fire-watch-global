"""Catalogue and advisory context, deliberately separate from agency status."""

import itertools
import json
import re
from datetime import datetime
from statistics import median
from xml.etree import ElementTree as ET

from .core import DAY, available, geo, number
from .intelligence import samples
from .watchdesk import perimeter

EONET = (
    "https://eonet.gsfc.nasa.gov/api/v3/events?category=wildfires&status=open&days=30&limit=2000"
)
CAP = "https://api.emergency.wa.gov.au/v1/capau"


def utc(value):
    t = datetime.fromisoformat(value)
    if not t.tzinfo:
        raise ValueError
    return int(t.timestamp())


def catalogue(raw, now):
    events = json.loads(raw)["events"]
    if not isinstance(events, list):
        raise TypeError
    rows = []
    partial = len(events) >= 2000
    for e in events:
        try:
            if e.get("closed") or not any(c["id"] == "wildfires" for c in e["categories"]):
                continue
            if re.search(
                r"prescribed|controlled burn|planned burn|hazard reduction|\bRX\b",
                e["title"],
                re.IGNORECASE,
            ):
                continue
            if not re.fullmatch(r"EONET_\d+", e["id"]):
                raise ValueError
            g = max(
                (v for v in e["geometry"] if v["type"] == "Point"), key=lambda v: utc(v["date"])
            )
            t = utc(g["date"])
            if not 0 <= now - t < 30 * DAY:
                continue
            x, y = g["coordinates"][:2]
            rows.append(
                {
                    "id": e["id"],
                    "name": e["title"][:150],
                    "t": t,
                    "lat": number(y, -90, 90),
                    "lon": number(x, -180, 180),
                    "sources": [str(s["id"])[:30] for s in e["sources"][:5]],
                }
            )
        except IndexError, TypeError, KeyError, ValueError, OverflowError:
            partial = True
    return {"rows": rows, "partial": partial}


def wa(raw, now):
    if b"<!" in raw.replace(b"<![CDATA[", b""):
        raise ValueError
    xml = ET.fromstring(raw)
    if not xml.tag.endswith("}EDXLDistribution"):
        raise ValueError
    rows = []
    for a in xml.findall(".//{*}alert"):
        if (
            a.findtext("{*}status") != "Actual"
            or a.findtext("{*}scope") != "Public"
            or a.findtext("{*}msgType") not in ("Alert", "Update")
        ):
            continue
        for i in a.findall("{*}info"):
            if i.findtext("{*}event") != "Bushfire":
                continue
            sent = utc(a.findtext("{*}sent"))
            until = i.findtext("{*}expires")
            expires = utc(until) if until else None
            if sent > now or (expires and expires <= now):
                continue
            link = i.findtext("{*}web", "")
            if not re.fullmatch(
                "https://(?:www[.])?emergency[.]wa[.]gov[.]au/warnings/[A-Za-z0-9_-]+", link
            ):
                continue
            rings = []
            for p in i.findall(".//{*}polygon"):
                ring = []
                for v in (p.text or "").split():
                    lat, lon = v.split(",")
                    ring.append([number(lon, -180, 180), number(lat, -90, 90)])
                if len(ring) > 2:
                    rings.append(ring)
            if rings:
                rows.append(
                    {
                        "headline": i.findtext("{*}headline", "Bushfire"),
                        "link": link,
                        "t": sent,
                        "expires": expires,
                        "rings": rings,
                    }
                )
    return rows


def inside(x, y, ring):
    hit = False
    for (a, b), (u, v) in zip(ring, ring[1:] + ring[:1], strict=True):
        if (b > y) != (v > y) and x < a + (y - b) * (u - a) / (v - b):
            hit = not hit
    return hit


def locate(d, key, items):
    x, y = d["location"]["longitude"], d["location"]["latitude"]
    found = []
    if key == "WA":
        for a in items:
            if (
                any(inside(x, y, r) for r in a["rings"])
                or perimeter(y, x, a["rings"]) <= d["radius"]
            ):
                found.append({k: v for k, v in a.items() if k != "rings"})
        return found
    for r in items["rows"]:
        km, _ = geo(y, x, r["lat"], r["lon"])
        if km <= d["radius"]:
            found.append({**r, "km": round(km, 2)})
    return sorted(found, key=lambda a: a["km"])[:40]


def archive_edges(d, now):
    """Keep source snapshots with a firm point budget. Never interpolate missing frames."""
    snapshots = [s for s in d.get("frames", []) if 0 <= now - s["t"] < d.get("retention", 7) * DAY]
    shapes = []
    size = 0
    supported = any(k.endswith(" boundary") or k in ("NSW", "QLD") for k in d.get("health", {}))
    limited = (
        not supported
        or d.get("reports_limited", False)
        or any(
            not available(v, now)
            for k, v in d.get("health", {}).items()
            if k.split()[0] in ("US", "BC", "NSW", "QLD")
        )
    )
    for r in [*d.get("reports", []), *d.get("unlinked", [])]:
        if r.get("missing") or r.get("out") or not r["rings"]:
            continue
        cost = sum(len(v) for v in r["rings"])
        if cost + size > 2400:
            limited = True
            continue
        size += cost
        shapes.append(
            {"id": r["id"], "rings": r["rings"], "edge": r["edge"], "published": r.get("published")}
        )
    snapshots.append(
        {
            "t": now,
            "interval": d.get("interval", 10800),
            "size": size,
            "limited": limited,
            "unsupported": not supported,
            "shapes": shapes,
        }
    )
    total = 0
    keep = []
    for s in reversed(snapshots[-169:]):
        total += s["size"]
        if total > 24000:
            break
        keep.append(s)
    return keep[::-1]


def air_trend(log, now, threshold):
    rows = [(t, v) for t, v in log if 0 <= now - t <= DAY]
    if not rows or now - rows[-1][0] > 1800:
        return {}
    t, v = rows[-1]
    prior = [n for stamp, n in rows if t - stamp >= 3600]
    base = median(prior) if len(prior) >= 4 else None
    last = rows[-3:]
    continuous = len(last) == 3 and all(
        0 < b[0] - a[0] <= 1800 for a, b in itertools.pairwise(last)
    )
    return {
        "t": t,
        "baseline": base,
        "delta": v - base if base is not None else None,
        "rapid": v - rows[-2][1] >= 10 if len(rows) >= 2 and t - rows[-2][0] <= 1800 else None,
        "sustained": all(n >= threshold for _, n in last) if continuous else None,
    }


def future_turn(d, now):
    weather = samples(d, "Weather", now)
    start = now // 3600 * 3600
    for n in range(1, 48):
        t = start + 3600 * n
        a, b = weather.get(t - 3600), weather.get(t)
        if not a or not b or min(a["wind_speed_10m"], b["wind_speed_10m"]) < d.get("wind_min", 5):
            continue
        delta = abs((b["wind_direction_10m"] - a["wind_direction_10m"] + 180) % 360 - 180)
        if delta >= 120:
            return {"t": t, "angle": round(delta), "aligned": d["outlook"][n]["aligned"]}
    return None


def extra_events(d, now, last, state, opt):
    trend = d["trend"] = (
        air_trend(d["indoor_log"], now, opt.get("room_limit", 35))
        if any(r["key"] == "indoor" and r["value"] is not None for r in d["room"])
        else {}
    )
    turn = d["turn"] = future_turn(d, now)
    prev = last.get("extra", {})
    signals = []
    flags = {"sustained": trend.get("sustained"), "rapid": trend.get("rapid")}
    if turn and turn["t"] <= now + int(opt.get("lead", 6)) * 3600:
        if "turn" in prev and turn["t"] != prev["turn"]:
            signals.append("forecast_turn")
        flags["turn"] = turn["t"]
    elif not samples(d, "Weather", now):
        if "turn" in prev:
            flags["turn"] = prev["turn"]
    else:
        flags["turn"] = None
    for k in ("rapid", "sustained"):
        if flags[k] is True and prev.get(k) is False:
            signals.append(k)
        if flags[k] is None:
            flags[k] = prev.get(k)
    current = {
        r["id"]: r["edge"] for r in d.get("edges", []) if available(d["health"].get(r["feed"]), now)
    }
    times = prev.get("edge_times", {})
    earlier = {
        k: v
        for k, v in prev.get("edges", {}).items()
        if 0 <= now - times.get(k, now) <= 7 * DAY and not d.get("ledger", {}).get(k, {}).get("out")
    }
    if any(k in earlier and abs(v - earlier[k]) >= 1 for k, v in current.items()):
        signals.append("perimeter_change")
    flags["edges"] = {**earlier, **current}
    observations = {
        r["id"]: d["health"][r["feed"]]["at"] for r in d.get("edges", []) if r["id"] in current
    }
    flags["edge_times"] = {k: observations.get(k, times.get(k, now)) for k in flags["edges"]}
    state["extra"] = flags
    return signals


def watch_token(r):
    return [r["status"], r["level"], r["out"], r.get("edge")]


def revision(r):
    return [*watch_token(r), r.get("date"), r.get("published")]


def change(d, action, uid, now, expected=None):
    watch = d["watch"]
    if action in ("pause", "resume"):
        d["paused"] = now + 3600 if action == "pause" else 0
        return
    if action == "remove":
        watch.pop(uid, None)
        return
    report = next((r for r in d["reports"] if r["id"] == uid), None)
    if (
        not report
        or report["missing"]
        or (report.get("expires") and report["expires"] <= now)
        or not available(d["health"].get(report["agency"]), now)
        or (action == "watch" and report["out"])
    ):
        raise ValueError
    if action == "watch":
        if uid in watch:
            return
        if len(watch) >= 25:
            raise ValueError
        watch[uid] = {"name": report["name"], "token": watch_token(report), "ack": False, "at": now}
    elif (
        action == "ack"
        and uid in watch
        and not report["missing"]
        and expected == revision(report)
        and available(d["health"].get(report["agency"]), now)
        and (not report.get("expires") or report["expires"] > now)
    ):
        token = watch_token(report)
        if token[3] is None:
            token[3] = watch[uid]["token"][3]
        if watch[uid].get("due"):
            watch[uid]["due"] = 0
            watch[uid].pop("second", None)
        watch[uid].update(ack=True, at=now, token=token)
    else:
        raise ValueError


def review(d, opt, now, targets=None):
    changes = []
    reminders = []

    for r in d.get("reports", []):
        tracked = d["watch"].get(r["id"])
        if (
            not tracked
            or r["missing"]
            or not available(d["health"].get(r["agency"]), now)
            or (r.get("expires") and r["expires"] <= now)
        ):
            continue
        token = watch_token(r)
        prior = tracked["token"]
        if prior[:3] != token[:3] or (
            prior[3] is not None and token[3] is not None and abs(prior[3] - token[3]) >= 1
        ):
            changes.append(r["name"] + " · " + r["status"])
            if token[3] is None:
                token[3] = prior[3]
            if targets is not None:
                targets.setdefault("change", r)
                targets.setdefault("changes", []).append(r)
            tracked.update(ack=False, at=now, token=token)
            tracked.pop("repeated", None)
            tracked.pop("second", None)
            if tracked.get("escalate"):
                tracked["due"] = 0 if r["out"] else now + 60 * tracked["escalate"]
        else:
            if prior[3] is None and token[3] is not None:
                tracked["token"] = token
        delay = tracked.get("hours", opt.get("remind", 0)) * 3600
        due = tracked.get("due", 0)
        escalate = bool(due and now >= due)
        if (
            (escalate or (delay and now - tracked["at"] >= delay))
            and not tracked["ack"]
            and not r["out"]
        ):
            if not escalate and opt.get("repeat17"):
                if tracked.get("repeated", 0) >= opt["repeat17"]:
                    continue
                tracked["repeated"] = tracked.get("repeated", 0) + 1
            if escalate:
                follow = opt.get("stage15", 0)
                if follow and not tracked.get("second"):
                    tracked.update(second=True, due=now + 60 * follow)
                else:
                    tracked["due"] = 0
            tracked["at"] = now
            if targets is not None:
                targets.setdefault("reminder", r)
                targets.setdefault("reminders", []).append(r)
            reminders.append(("Awaiting acknowledgement · " if escalate else "") + r["name"])
    return changes, reminders
