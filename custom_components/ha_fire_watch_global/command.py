"""Place-scoped evidence, forecast checks and advisory transitions."""

from .core import DAY, SAT, available
from .evidence import air_trend
from .insight import aligned
from .intelligence import samples

LABELS = (
    "Industrial",
    "Agricultural",
    "Controlled burn",
    "Unknown",
    "Recurring",
    "Review",
    "Other",
)
ADVISORIES = {
    "zone_entry": "New agency report inside a configured zone. Review the agency record.",
    "edge_crossing": "Published boundary crossed the selected distance threshold. Verify the mapping date.",
    "evidence_overlap": "Wind alignment and measured particles coincide. Source unknown.",
    "outside_high": "Three recent outdoor particle samples are elevated.",
    "inside_after": "Indoor particles rose after an outdoor elevation. Cause unknown.",
    "source_recovered": "A monitored data source has recovered. Check current coverage.",
}


def zones(opt):
    total = opt["radius"]
    limits = [opt.get("zone_inner", min(5, total)), opt.get("zone_middle", min(20, total)), total]
    return [
        {"limit": k, "notify": bool(opt.get(key)), "name": name}
        for k, key, name in zip(
            limits,
            ("notify_inner", "notify_middle", "notify_outer"),
            ("Inner", "Middle", "Outer"),
            strict=True,
        )
    ]


def comparisons(d, now):
    """Compare two complete 6h acquisition windows, per instrument."""
    health = {r["hour"]: r for r in d["history_health"]}
    end = now // 3600
    covered = all(
        h in health and health[h]["feeds"] == len(SAT) and not health[h]["limited"]
        for h in range(end - 12, end)
    )
    rows = []
    for key in SAT:
        peaks = []
        for n in (12, 6):
            pts = [
                p
                for p in d["points"]
                if p["source"] == key and end - n <= p["t"] // 3600 < end - n + 6
            ]
            peaks.append(
                {
                    "count": len(pts),
                    "peak": max((p.get("frp", 0) for p in pts), default=None),
                    "passes": len({p["t"] for p in pts}),
                }
            )
        rows.append({"name": key, "previous": peaks[0], "recent": peaks[1]})
    return {"covered": covered and not d["limited"], "rows": rows, "end": end * 3600}


def performance(d, now):
    """Freeze the first forward alignment per hour and score only paired outdoor measurements."""
    history = {
        p["t"]: p
        for p in d.get("screens", [])
        if now - DAY * d["retention"] <= p["t"] <= now + 2 * DAY and p["saved"] <= now
    }
    controls = {
        p["t"]: p
        for p in d.get("control_screens", [])
        if now - DAY * d["retention"] <= p["t"] <= now + 2 * DAY and p["saved"] <= now
    }
    for r in d["outlook"][1:7]:
        if (
            r["aligned"] is not None
            and r["t"] not in controls
            and r["t"] not in history
            and r["t"] >= now + 3600
            and not d["limited"]
            and all(available(d["health"].get(k), now) for k in SAT)
        ):
            (history if r["aligned"] else controls).setdefault(r["t"], {"t": r["t"], "saved": now})
    d["screens"] = list(history.values())
    d["control_screens"] = list(controls.values())
    hours = {}
    for t, v in d["measurements"].get("outdoor", []):
        hours.setdefault(t // 3600 * 3600, []).append(v)

    def avg(t):
        return sum(hours[t]) / len(hours[t])

    def compare(history):
        pairs = [
            avg(t) - avg(t - 3600)
            for t in history
            if t + 3600 <= now and len(hours.get(t, [])) >= 2 and len(hours.get(t - 3600, [])) >= 2
        ]
        return {
            "eligible": sum(t + 3600 <= now for t in history),
            "paired": len(pairs),
            "rises": sum(v >= 10 for v in pairs),
        }

    d["coincidence"] = compare(history)
    d["control"] = compare(controls)


def trends(d, now):
    out = {}
    for k, rows in d["measurements"].items():
        recent = [v for t, v in rows if 0 <= now - t < 3600]
        prior = [v for t, v in rows if 3600 <= now - t < 7200]
        out[k] = {
            "n": len(recent),
            "delta": round(sum(recent) / len(recent) - sum(prior) / len(prior), 2)
            if min(len(recent), len(prior)) >= 2
            and 0 <= now - rows[-1][0] <= 1800
            and any(r["key"] == k and r.get("value") is not None for r in d.get("room", []))
            else None,
        }
    return out


def transitions(d, opt, now, last, state, muted):
    old = last.get("intelligence", {})
    new = state["intelligence"] = {}
    signals = []
    d["analysis"] = comparisons(d, now)
    d["trends"] = trends(d, now)
    performance(d, now)
    wind = samples(d, "Weather", now).get(now // 3600 * 3600)
    groups = {}
    if wind:
        for p in d["points"]:
            if (
                0 <= now - p["t"] <= 21600
                and p["km"] <= 100
                and available(d["health"].get(p["source"]), now)
                and aligned(d, p, wind)
            ):
                groups.setdefault(p.get("group") or p["id"], p["id"])
    d["candidates"] = list(groups.values())[:12]

    d["current_flags"] = {}

    def flip(name, value):
        d["current_flags"][name] = value
        if value and old and not old.get(name):
            signals.append(name)
        new[name] = value if value is not None else old.get(name)

    outside = next((r["value"] for r in d["room"] if r["key"] == "outdoor"), None)
    elevated = (
        air_trend(d["measurements"].get("outdoor", []), now, d["threshold"]).get("sustained")
        if outside is not None
        else None
    )
    flip("outside_high", elevated)
    matches = muted["outlook"][0]["aligned"]
    flip("evidence_overlap", elevated and matches if elevated is not None else None)
    stamp = next(
        (r.get("t", now) for r in d["room"] if r["key"] == "outdoor" and outside is not None), 0
    )
    continuous = bool(stamp and 0 <= stamp - old.get("outside_sample", 0) <= 1800)
    prior = old.get("outside_at", 0) if continuous else 0
    high = outside is not None and outside >= d["threshold"]
    if high and not (continuous and old.get("high")):
        prior = stamp
    new.update(outside_sample=stamp, outside_at=prior, high=high)
    rapid = d["trend"].get("rapid")
    flip(
        "inside_after",
        bool(prior and 0 < d["trend"]["t"] - prior <= 7200 and rapid)
        if rapid is not None
        else None,
    )
    active = sorted(k for k, v in d["health"].items() if not available(v, now))
    new["offline"] = active
    if "offline" in old:
        if set(active) - set(old["offline"]):
            signals.append("source_lost")
        if (set(old["offline"]) - set(active)) & d["health"].keys():
            signals.append("source_recovered")
    new["zones"] = dict(old.get("zones", {}))
    new["zone_feeds"] = sorted(set(old.get("zone_feeds", [])) | set(d.get("baselines", [])))
    d["live_zones"] = set()
    d["crossings"] = set()
    d["zone_counts"] = [0] * 3
    rows = d.get("zone_rows", d["reports"])
    d["entries"] = []
    d["unselected"] = []
    d["inward"] = []
    d["boundary_gap"] = False
    previous_edges = old.get("mapped", {})
    mapped = new["mapped"] = {}
    for uid, agency, has_edge in d.get("outside_ids", []):
        if available(d["health"].get(agency), now) and (uid not in previous_edges or has_edge):
            new["zones"].pop(uid, None)
    for r in rows:
        uid = r["id"]
        if uid in previous_edges:
            mapped[uid] = previous_edges[uid]
        if (
            r["missing"]
            or not available(d["health"].get(r["agency"]), now)
            or (r.get("expires") and r["expires"] <= now)
        ):
            continue
        uid = r["id"]
        prev = old.get("zones", {}).get(uid)
        if r["out"]:
            if uid in d["watch"] and (prev is not None or d["watch"][uid]["token"][2] is False):
                signals.append("watch_resolved")
            mapped.pop(uid, None)
            new["zones"].pop(uid, None)
            continue
        dist = r["km"]
        if r.get("edge") is not None and available(
            d["health"].get(r.get("boundary") or r["agency"]), now
        ):
            mapped[uid] = True
            dist = min(dist, r["edge"])
        elif uid in previous_edges and prev is not None and dist > d["zones"][prev]["limit"]:
            # A point-only fallback is not evidence of an outward boundary change.
            d["boundary_gap"] = True
            continue
        band = next((i for i, z in enumerate(d["zones"]) if dist <= z["limit"]), None)
        if band is None:
            continue
        d["live_zones"].add(uid)
        d["zone_counts"][band] += 1
        new["zones"][uid] = band
        if r["agency"] in old.get("zone_feeds", []) and (prev is None or band < prev):
            if prev is not None:
                d["inward"].append(f"zone:{band}:{uid}")
            signals.append("zone_entry")
            if d["zones"][band]["notify"]:
                signals.append("zone_notify")
                d["entries"].append(
                    {
                        "uid": uid,
                        "zone": band,
                        "prior": prev,
                        "name": r["name"],
                        "distance": dist,
                        "agency": r["agency"],
                    }
                )
            else:
                d["unselected"].append(f"zone:{band}:{uid}")
    retained = set(d["watch"]) | set(d.get("ledger", {})) | {r["id"] for r in rows}
    new["mapped"] = {
        k: True for k in set(previous_edges) | set(mapped) if k in retained and k in new["zones"]
    }
    new["zones"] = {k: v for k, v in new["zones"].items() if k in retained}
    threshold = opt.get("edge_threshold", opt.get("inner", 5))
    new["edges"] = {
        k: v
        for k, v in old.get("edges", {}).items()
        if k in state.get("extra", {}).get("edges", {})
    }
    for r in d.get("edges", []):
        if not available(d["health"].get(r["feed"]), now):
            continue
        close = r["edge"] <= threshold
        if close and new["edges"].get(r["id"]) is False:
            d["crossings"].add(r["id"])
            signals.append("edge_crossing")
        new["edges"][r["id"]] = close
    return list(dict.fromkeys(signals))


def candidates(d, signals, opt):
    result = {}
    for kind in signals:
        if kind == "zone_entry":
            for item in d["entries"]:
                zone = item["zone"]
                key = f"zone:{zone}:{item['uid']}"
                text = f"{item['uid']} · {item['name']} · {d['zones'][zone]['name']} zone · {item['distance']:.1f} km. Check agency update."
                if opt.get("closer") and item.get("prior") is not None and zone < item["prior"]:
                    text = (
                        f"Closer report · {d['zones'][item['prior']]['name']} → {d['zones'][zone]['name']}. "
                        + text
                    )
                result[key] = text
        elif kind == "edge_crossing":
            for r in d["edges"]:
                if r["id"] in d["crossings"]:
                    result["edge:" + r["id"]] = r["id"] + " · " + ADVISORIES[kind]
        elif kind in ADVISORIES and (kind != "source_recovered" or opt.get("recovery_alert")):
            result[kind] = ADVISORIES[kind]
    return result


def still_current(key, d, state, now):
    intel = state["intelligence"]
    if key.startswith("zone:"):
        _, index, uid = key.split(":", 2)
        return intel["zones"].get(uid) == int(index) and uid in d["live_zones"]
    if key.startswith("edge:"):
        uid = key[5:]
        return intel["edges"].get(uid) and any(
            r["id"] == uid and available(d["health"].get(r["feed"]), now) for r in d["edges"]
        )
    if key == "source_recovered":
        return not intel["offline"]
    return d["current_flags"].get(key) is True


def set_label(d, key, label):
    labels = dict(d.get("labels", {}))
    if key not in labels and key not in d.get("summary", {}).get("repeat", {}):
        raise ValueError
    if label and label not in LABELS:
        raise ValueError
    if label:
        labels[key] = label
    else:
        labels.pop(key, None)
    if len(labels) > 100:
        raise ValueError
    d["labels"] = labels
