"""Bounded, local event and verification records for each place."""

from statistics import mean
from uuid import uuid4

from .core import DAY, available, geo, number

LABELS = {"Cooking", "Dust", "Fireplace", "Unknown", "Other"}


def modify(d, msg, now):
    key = msg["uid"]
    if msg["action"] == "annotate":
        if key not in d["book"].get("events", {}) or msg.get("label") not in LABELS:
            raise ValueError
        d["book"]["events"][key].update(label=msg["label"], note=msg.get("note", "").strip()[:240])
        return
    masks = d["masks"]
    if msg["action"] == "unmask":
        if key not in masks:
            raise ValueError
        d["book"]["filter_log"] = (
            d["book"].get("filter_log", []) + [[now, "removed", masks[key]["label"]]]
        )[-50:]
        del masks[key]
        return
    args = msg.get("area", [])
    if len(args) != 3 or len(masks) >= 20 or msg.get("delay") not in (1, 6, 24, 168):
        raise ValueError
    lat, lon, r = number(args[0], -90, 90), number(args[1], -180, 180), number(args[2], 0.1, 10)
    if geo(d["location"]["latitude"], d["location"]["longitude"], lat, lon)[0] > d["radius"]:
        raise ValueError
    d["book"]["filter_log"] = (
        d["book"].get("filter_log", []) + [[now, "created", msg.get("label", "")[:48]]]
    )[-50:]
    masks[uuid4().hex] = {
        "lat": lat,
        "lon": lon,
        "km": r,
        "label": msg.get("label", "").strip()[:48],
        "until": now + msg["delay"] * 3600,
    }


def filter_heat(d, options, now):
    expired = [k for k, m in d["masks"].items() if now >= m["until"]]
    for k in expired:
        d["book"]["filter_log"] = (
            d["book"].get("filter_log", []) + [[now, "expired", d["masks"][k].get("label", "")]]
        )[-50:]
        del d["masks"][k]
    muted = set(options.get("muted", []))
    if not muted and not d["masks"]:
        return d["points"], expired, []
    kept = []
    hidden = []
    for p in d["points"]:
        if "lat" in p and (
            f"{round(p['lat'], 2)},{round(p['lon'], 2)}" in muted
            or any(
                geo(m["lat"], m["lon"], p["lat"], p["lon"])[0] <= m["km"]
                for m in d["masks"].values()
            )
        ):
            hidden.append(p)
        else:
            kept.append(p)
    return kept, expired, hidden


def journal(d, now):
    b = d["book"]
    today = now // DAY
    days = b.setdefault("days", {})
    row = days.setdefault(str(today), {})
    hour = d["outlook"][0]
    for k, v in (
        ("wind", hour.get("speed")),
        ("pm", hour["pm"]),
        (
            "fwi",
            max(
                (v for t, v in (d.get("fwi") or {}).get("rows", []) if t // DAY == today),
                default=None,
            ),
        ),
    ):
        if v is not None:
            row[k] = max(row.get(k, v), v)
    if (d.get("regional_warning") or {}).get("status") == "Active":
        row["warning"] = True
    if d["focus"]["attention"] == "alarm":
        row["alarm"] = True
    if d["focus"]["gaps"]:
        row["gap"] = True
    row["agency"] = max(row.get("agency", 0), d["focus"]["agency_count"])
    row["paired"] = bool(row.get("paired") or d["focus"]["possible"])
    b["days"] = {k: v for k, v in days.items() if 0 <= today - int(k) < d["calendar"]["span"]}
    scores = b.setdefault("scores", {})
    outdoor = d["measurements"].get("outdoor", [])
    latest = outdoor[-1] if outdoor else None
    if b.get("graded") != now // 3600 or b.get("graded_sample") != latest:
        b["graded_sample"] = list(latest) if latest else None
        buckets = {}
        for t, v in d["measurements"].get("outdoor", []):
            if 0 <= v <= 10000:
                buckets.setdefault(t // 3600 * 3600, []).append(v)
        for p in d["predictions"]:
            t = p["t"]
            if t in buckets and t + 3600 <= now and p["saved"] <= t - 3600:
                prior = scores.get(str(t))
                if prior is None or len(buckets[t]) >= prior[2]:
                    frozen = b.setdefault("graded_models", {}).setdefault(
                        str(t), [p["pm"], p.get("wind")]
                    )
                    scores[str(t)] = [
                        round(frozen[0] - mean(buckets[t]), 2),
                        frozen[1],
                        len(buckets[t]),
                    ]
        b["graded_models"] = {
            k: v for k, v in b.get("graded_models", {}).items() if int(k) in buckets
        }
        b["scores"] = {
            k: v
            for k, v in scores.items()
            if 0 < now // 3600 * 3600 - int(k) <= DAY * (90 if d["extended"] else 30)
        }
        b["graded"] = now // 3600
    for feed, meta in d["health"].items():
        log = b.setdefault("health", {}).setdefault(feed, [])
        token = [
            meta.get("at"),
            meta.get("requests"),
            meta.get("retry"),
            meta.get("ms"),
            available(meta, now),
        ]
        if not log or log[-1][1:] != token:
            log.append([now, *token])
        del log[:-24]
    b["health"] = {k: v for k, v in b.get("health", {}).items() if k in d["health"]}
    events = b.setdefault("events", {})
    active = b.setdefault("active", {})
    for i, r in enumerate(d["room_quality"]):
        key = str(i)
        event = events.get(active.get(key))
        t = r["at"]
        if event and (
            now - event["end"] > 1800 and (not t or t - event["end"] > 1800 or now - t > 1800)
        ):
            event["gap"] = True
            active.pop(key)
            event = None
        if r["status"] != "current" or not t or t > now:
            continue
        if r["value"] < r["limit"]:
            if event and t > event["end"]:
                event["below"] = t
                active.pop(key)
            continue
        if not event:
            token = f"{i}-{t}"
            if token in events:
                # A new monitor may reuse the slot and the same report timestamp.

                token += "-" + uuid4().hex
            active[key] = token
            event = events[token] = {
                "start": t,
                "name": r["name"],
                "role": r["key"],
                "limit": r["limit"],
                "wind": hour.get("wind"),
                "heat": d["exposure"]["facts"]["heat"],
                "peak": r["value"],
                "end": t,
            }
        if t >= event["end"]:
            event.update(end=t, peak=max(event["peak"], r["value"]))
        if any(x["index"] == i for x in d["focus"]["possible"]):
            event["paired"] = True
        r["event"] = {k: event[k] for k in ("start", "peak", "end")}
    b["events"] = dict(
        sorted(
            ((k, v) for k, v in events.items() if 0 <= now - v["end"] <= d["retention"] * DAY),
            key=lambda x: -x[1]["end"],
        )[:256]
    )
    b["active"] = {k: v for k, v in active.items() if v in b["events"]}


def refresh(d, opt, now, last, state, expired, signals):
    old = last.get("insights", {})
    rooms = d["room_quality"]
    facts = dict(d["brief"]["facts"])
    facts["heat"] = (
        True
        if any(
            0 <= now - p["t"] <= 21600
            and p["km"] <= 100
            and available(d["health"].get(p["source"]), now)
            for p in d["points"]
        )
        else None
        if d["focus"]["gaps"]
        else False
    )
    facts["paired"] = (
        True
        if d["focus"]["possible"]
        else False
        if facts["outdoor"] is not None
        and any(r["key"] != "outdoor" and r["status"] == "current" for r in rooms)
        else None
    )
    clues = bool(facts["wind"] or facts["plume"])
    particles = bool(facts["model"] or facts["outdoor"])
    level = (
        "Multiple clues"
        if clues and particles
        else "Possible"
        if clues
        else "Limited data"
        if facts["wind"] is None
        or not any(facts[k] is not None for k in ("model", "outdoor", "plume"))
        else "No alignment signal"
    )
    d["exposure"] = {"level": level, "facts": facts}
    journal(d, now)
    high = [
        i
        for i, r in enumerate(rooms)
        if r["status"] == "current" and r["value"] >= r["limit"] and r["key"] != "outdoor"
    ]
    lost = [i for i, r in enumerate(rooms) if r["status"] != "current"]
    stale = [
        i
        for i, r in enumerate(d["focus"]["equipment"][: len(opt.get("alarms", []))])
        if r["status"] in ("stale", "last_alarm")
    ]
    edges = {}
    fresh_groups = set(state["readiness"]["many"]) - set(last.get("readiness", {}).get("many", []))
    matched = []
    previous_edges = old.get("edges", {})
    for uid, value in previous_edges.items():
        life = d.get("lifecycles", {}).get(uid, {})
        if not life.get("resolved") and 0 <= now - life.get("last", 0) <= d["retention"] * DAY:
            edges[uid] = value
    for r in d["reports"]:
        if r["id"] not in d["live_zones"] or r["out"]:
            continue
        if r.get("edge") is not None and available(
            d["health"].get(r.get("boundary") or r["agency"]), now
        ):
            edges[r["id"]] = r["edge"]
        if r["id"] in d["watch"] and set(r.get("matches", [])) & fresh_groups:
            matched.append(r["id"])
    rapid = old.get("rapid", 0)
    readings = d["measurements"].get("outdoor", [])
    previous = old.get("outside")
    latest = readings[-1] if readings else None
    rows = [previous, latest] if previous and latest else []
    if (
        len(rows) >= 2
        and 0 <= now - rows[-1][0] <= 1800
        and 0 < rows[-1][0] - rows[-2][0] <= 1800
        and rows[-1][1] - rows[-2][1] >= opt.get("rise_delta", 15)
        and any(r["key"] == "outdoor" and r["status"] == "current" for r in rooms)
    ):
        rapid = max(rapid, rows[-1][0])
    since = None
    if state["focus"]["attention"] == "priority":
        since = (old.get("since") if 0 <= now - d.get("continuous11", 0) <= 180 else None) or now
    held = bool(since and now - since >= 60 * opt.get("hold_minutes", 30))
    state["insights"] = {
        "since": since,
        "held": held,
        "edges": edges,
        "rapid": rapid,
        "outside": latest,
        "multi": len(high) >= 2
        or bool(
            old.get("multi") and len(high) + sum(rooms[i]["key"] != "outdoor" for i in lost) >= 2
        ),
        "lost": lost,
        "stale": stale,
    }
    d["continuous11"] = now
    d["focus"]["held_since"] = since
    d["event_fields"] = {}
    result = []

    def emit(kind, **payload):
        result.append(kind)
        d["event_fields"][kind] = payload

    if expired:
        emit("suppression_expired", areas=len(expired))
    if not old:
        return result
    if "possible_infiltration" in signals:
        emit("room_pair", rooms=[rooms[i]["name"] for i in d["focus"]["pair_indices"]])
    returned = [
        i
        for i, r in enumerate(rooms)
        if r["returned"]
        and 0 <= now - r["returned"]["t"] <= 1800
        and state["readiness"]["episodes"].get(str(i), 0)
        > last.get("readiness", {}).get("episodes", {}).get(str(i), 0)
    ]
    if returned:
        emit("room_return", rooms=[rooms[i]["name"] for i in returned], indices=returned)
    if rapid > old["rapid"]:
        emit("outdoor_jump", delta=round(rows[-1][1] - rows[-2][1], 2))
    if len(high) >= 2 and not old["multi"]:
        emit("multiple_rooms", rooms=[rooms[i]["name"] for i in high])
    for kind, key, indices, data in (
        ("monitor_lost", "lost", lost, rooms),
        ("alarm_stale", "stale", stale, d["focus"]["equipment"]),
    ):
        if new := sorted(set(indices) - set(old[key])):
            emit(kind, devices=[data[i]["name"] for i in new])
    if "multi_satellite" in signals and matched:
        emit("watch_support", reports=sorted(set(matched)))
    if closer := {k: v for k, v in edges.items() if old["edges"].get(k, v) - v >= 0.1}:
        emit("boundary_closer", distances_km=closer)
    if held and not old["held"]:
        emit("priority_held", minutes=(now - since) // 60)
    return result
