"""Bounded, property-local evidence for Home, playback and dry-run review."""

from .core import DAY, SAT, available


def wind_support(point, met, now, angle, minimum, turn=0, scale=1):
    """Count consecutive supported hourly bins from now, with the first interruption."""
    for i in range(48):
        row = met.get((now // 3600 + i) * 3600, {})
        speed = row.get("wind_speed_10m")
        bearing = row.get("wind_direction_10m")
        if speed is None or bearing is None:
            return [i, "forecast gap"]
        if speed * scale < minimum or speed * scale <= 0 or speed * scale > 250:
            return [i, "speed outside limits"]
        if abs((bearing + turn - point["deg"] + 180) % 360 - 180) > min(angle, 60):
            return [i, "direction outside sector"]
    return [48, "forecast horizon"]


def compare_paths(d, windows, h, now):
    rows = {}
    met = {r["t"]: r for r in d.get("Weather", [])}
    points = {p["id"]: p for p in d["points"]}
    for w in windows[:8]:
        p = points.get(w["point"])
        if p:
            rows[w["point"]] = [
                wind_support(p, met, now, d.get("angle", 30), d.get("wind_min", 5), turn, scale)
                for turn, scale in ((0, 1), (-10, 1), (10, 1), (0, 0.9), (0, 1.1))
            ]
    lead = windows[0] if windows else None
    slot = met.get(now // 3600 * 3600, {})
    current = (
        (
            {k: lead[k] for k in ("origin", "point", "start", "end", "at")}
            | {"speed": slot.get("wind_speed_10m"), "bearing": slot.get("wind_direction_10m")}
        )
        if lead
        else {}
    )
    old = h.get("lead", {})
    if not isinstance(old, dict) or not all(
        isinstance(old.get(k), (int, float)) for k in ("at", "start", "end")
    ):
        old = {}
    reasons = []
    if old and not current:
        p = points.get(old.get("point")) if isinstance(old.get("point"), str) else None
        if d["pulse"]["wind_status"] != "current" or not d["lens"]["full"]:
            reasons.append("wind or satellite coverage incomplete")
        elif not p or now - old["at"] > 21600:
            reasons.append("observation no longer eligible")
        else:
            reasons.append(wind_support(p, met, now, d.get("angle", 30), d.get("wind_min", 5))[1])
    if old and current:
        if old.get("origin") != current["origin"]:
            reasons.append("earliest source changed")
        elif current["at"] > old["at"]:
            reasons.append("newer source observation")
        if old.get("bearing") != current["bearing"]:
            reasons.append("wind direction changed")
        if old.get("speed") != current["speed"]:
            reasons.append("wind speed changed")
        if not reasons and max(abs(current[k] - old[k]) for k in ("start", "end")) >= 900:
            reasons.append("timing changed with updated release or forecast")
    if current and not old and isinstance(h.get("shift"), dict) and h["shift"].get("next") == []:
        reasons.append("conditional window restored")
    if reasons:
        h["shift"] = {
            "at": now,
            "reasons": reasons,
            "prior": [old["start"], old["end"]] if old else [],
            "next": [current["start"], current["end"]] if current else [],
        }
    if not old or reasons:
        h["lead"] = current
    return rows


def log_equipment(d, h, opt, now):
    log = h.setdefault("equipment", {})
    out = {}
    for key in ("alarms", "batteries"):
        for i, eid in enumerate(opt.get(key, [])):
            k = key + str(i)
            if key == "alarms":
                info = d["brief18"]["detectors"][i]
                value = info["status"]
                at = info["at"]
            else:
                rows = d.get("focus", {}).get("equipment", [])
                index = len(opt.get("alarms", [])) + i
                s = rows[index] if index < len(rows) else None
                value = s.get("value") if s and s.get("status") in ("reporting", "low") else None
                at = s.get("at") if s else None
            rec = next(
                (
                    v
                    for name, v in log.items()
                    if name.startswith(key) and isinstance(v, dict) and v.get("id") == eid
                ),
                {},
            )
            rows = rec.get("rows", []) if isinstance(rec, dict) and rec.get("id") == eid else []
            rows = (
                [
                    r
                    for r in rows
                    if isinstance(r, list)
                    and len(r) == 3
                    and isinstance(r[0], (int, float))
                    and 0 <= now - r[0] <= 7 * DAY
                ]
                if isinstance(rows, list)
                else []
            )
            if not rows or rows[-1][1] != value or now - rows[-1][0] >= 21600:
                rows.append([now, value, at])
            out[k] = {"id": eid, "rows": rows[-48:]}
    h["equipment"] = out


def record(d, opt, h, now, windows):
    store = h.get("review19")
    if not isinstance(store, dict):
        store = {}
    h["review19"] = store
    if not isinstance(store.get("equipment"), dict):
        store["equipment"] = {}
    coverage = store.get("hours")
    if not isinstance(coverage, dict):
        coverage = {}
    hour = now // 3600
    mask = (
        int(all(available(d["health"].get(k), now) for k in SAT) and not d.get("limited"))
        | (int(d["pulse"]["wind_status"] == "current") << 1)
        | (
            int(
                bool(d.get("agency_sources"))
                and all(available(d["health"].get(k), now) for k in d.get("agency_sources", []))
            )
            << 2
        )
        | (
            int(
                bool(opt.get("alarms"))
                and all(x["status"] in ("current", "restored") for x in d["brief18"]["detectors"])
            )
            << 3
        )
    )
    coverage = {
        k: v
        for k, v in coverage.items()
        if isinstance(k, str)
        and len(k) < 12
        and k.isdecimal()
        and 0 <= hour - int(k) < 168
        and type(v) is int
    }
    coverage[str(hour)] = coverage.get(str(hour), 15) & mask
    store["hours"] = coverage
    support = compare_paths(d, windows, store, now)
    log_equipment(d, store, opt, now)
    shift = store.get("shift")
    d["review19"] = {
        "threshold": opt.get("alert_radius"),
        "support": support,
        "shift": shift
        if isinstance(shift, dict)
        and isinstance(shift.get("at"), (int, float))
        and 0 <= now - shift["at"] < DAY
        and isinstance(shift.get("reasons"), list)
        and isinstance(shift.get("prior"), list)
        and isinstance(shift.get("next"), list)
        else None,
    }
