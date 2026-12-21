"""Property evidence, conditional transport checks and household comparisons."""

from collections import defaultdict
from datetime import datetime
from math import isfinite
from statistics import median

from . import briefing
from .analysis import explicit_time
from .core import DAY, available
from .lens import rank, wind_path

LABELS = ("Industrial", "Agricultural", "Other", "Unreviewed")


def timetable(state, now, identity):
    """Only consider operator-supplied site-specific schedules with explicit UTC offsets."""
    if not state or state.state in ("unknown", "unavailable") or state.attributes.get("restored"):
        return []
    try:
        attrs = state.attributes
        if not 0 <= now - int((state.last_reported or state.last_updated).timestamp()) <= DAY:
            return []
        if not all(
            abs(float(attrs[k]) - identity[i]) <= 0.02
            for i, k in enumerate(("latitude", "longitude"))
        ):
            return []
        rows = attrs["passes"]
        if not isinstance(rows, list):
            return []
    except KeyError, TypeError, ValueError, AttributeError, OverflowError, OSError:
        return []
    out = []
    for row in rows[:96]:
        try:
            stamp = explicit_time(row["at"])
            name = row["satellite"]
            if isinstance(name, str) and name.strip() and now < stamp <= now + 2 * DAY:
                out.append((stamp, name.strip()[:40]))
        except TypeError, ValueError, KeyError, OverflowError, OSError:
            continue
    return sorted(set(out))[:8]


def paths(d, points, now):
    if not d["lens"]["full"] or not available(d["health"].get("Weather"), now):
        return []
    met = {r["t"]: r for r in d["Weather"]}
    found = {}
    for p in sorted(points, key=rank):
        k = p.get("group") or p["id"]
        if k in found:
            continue
        if r := wind_path(p, met, now, d.get("angle", 30), d.get("wind_min", 5)):
            found[k] = r
    return sorted(found.values(), key=lambda v: v["start"])


def verify(h, now, windows, outside, enabled):
    """One prospectively frozen window at a time. Never count missing samples as misses."""
    log = h.setdefault("checks", [])
    pending = h.get("pending")
    rise = False
    if pending:
        start, end, at, base, _seen, hits = pending
        if outside and start <= outside[0] <= min(now, end) and outside[0] > at:
            pending[2] = outside[0]
            pending[4] += 1
            if outside[1] - base >= max(5, base * 0.25):
                rise = not hits
                pending[5] += 1
        if now > end:
            log.append([start, end, base, pending[4], pending[5]])
            del log[:-60]
            del h["pending"]
            h.pop("frozen", None)
    if (
        enabled
        and windows
        and "pending" not in h
        and outside
        and (not log or now - log[-1][1] >= 3600)
    ):
        r = windows[0]
        h["frozen"] = {k: r[k] for k in ("origin", "point", "source", "at") if k in r}
        h["pending"] = [r["start"], r["end"], *outside, 0, 0]
    good = [a for a in log if a[3] >= 2]
    return {
        "n": len(good),
        "higher": sum(a[4] >= 1 for a in good),
        "excluded": len(log) - len(good),
        "last": log[-5:],
        "next": h.get("pending"),
        "ranking": "earliest",
        "source": h.get("frozen", {}),
    }, rise


def sites(d, h):
    rows = defaultdict(list)
    for day, _, x, y, count in d["book"]["lens"].get("density", {}).values():
        rows[f"{x},{y}"].append((day, count))
    labels = h.setdefault("labels", {})
    return sorted(
        [
            [k, len(v), sum(x[1] for x in v), labels.get(k, LABELS[-1])]
            for k, v in rows.items()
            if len(v) >= 3
        ],
        key=lambda r: (-r[1], -r[2], r[0]),
    )[:20]


def classify(d, key, value):
    labels = d["book"]["review17"]["labels"]
    row = next((r for r in d["pulse"]["sites"] if r[0] == key), None)
    if not row or value not in LABELS:
        raise ValueError
    if value == LABELS[-1]:
        labels.pop(key, None)
    else:
        if key not in labels and len(labels) >= 100:
            raise ValueError
        labels[key] = value
    row[3] = value


def channels(d, h, now):
    results = []
    faults = []
    seen = set()
    limits = {"pm25": 100, "co2": 1000, "temp": 15, "rh": 35}
    for m in d["evolution"]["channels"]:
        key = str(m["slot"])
        rec = h.setdefault("meters", {}).setdefault(key, {"start": now, "hours": [], "last": {}})
        rec["hours"] = [x for x in rec["hours"] if 0 <= now // 3600 - x < 168]
        measured = set()
        changes = []
        flags = []
        ok = 0
        for i, v in enumerate(m["values"]):
            channel = v["channel"]
            value = v["value"]
            t = v.get("at")
            old = rec["last"].get(str(i))
            if channel in seen:
                flags.append([i, "Duplicate channel"])
            seen.add(channel)
            if channel == "unmapped":
                flags.append([i, "Unsupported"])
            elif v["quality"] != "Reporting" or value is None or not t:
                flags.append([i, v["quality"]])
            else:
                if not 0 <= now - t < 7 * DAY:
                    continue
                measured.add(t // 3600)
                ok += 1
                if old and old[2] == v["unit"] and 0 < t - old[0] <= 900:
                    delta = round(value - old[1], 3)
                    if abs(delta) >= limits.get(channel, float("inf")) and t - old[0] <= 300:
                        flags.append([i, "Check sudden change"])
                    if delta:
                        changes.append([channel, delta, v["unit"], t])
                rec["last"][str(i)] = [t, value, v["unit"]]
        seen.clear()
        if ok and ok == len(m["values"]) and len(measured) == 1:
            hour = measured.pop()
            if now // 3600 - hour < 168 and hour not in rec["hours"]:
                rec["hours"].append(hour)
        if any(x[0] == "pm25" and x[1] >= 5 for x in changes):
            rec["change"] = [now, changes]
        faults.extend(f"{key}.{i + 1} {label}" for i, label in flags)
        results.append(
            {
                "slot": m["slot"],
                "start": rec["start"],
                "hours": len(rec["hours"]),
                "flags": flags,
                "change": rec.get("change"),
                "ok": ok,
            }
        )
    faults.extend(d["studio"]["bad"])
    return results, sorted(set(faults))


def lab(d, h, states, opt, now):
    data = h.setdefault("speed", {})
    for i, eid in enumerate(opt.get("purifiers", [])):
        sensor = states.get(eid)
        pct = (
            sensor.attributes.get("percentage")
            if sensor and sensor.state == "on" and not sensor.attributes.get("restored")
            else None
        )
        series = data.setdefault(str(i), [])
        if type(pct) not in (int, float) or not 0 < pct <= 100:
            if series and series[-1][1] != 0:
                series.append([now, 0, now])
                del series[:-160]
            continue
        if series and series[-1][1] == pct and 0 <= now - series[-1][2] <= 180:
            series[-1][2] = now
        else:
            series.append([now, pct, now])
        del series[:-160]
    bins = defaultdict(list)
    for r in d["evolution"]["sessions"]:
        if r["end"] <= r["start"] or r.get("pct") is None:
            continue
        speed = next(
            (
                pct
                for start, pct, end in data.get(str(r["fan"]), [])
                if pct and start <= r["start"] and end >= r["end"] and end > start
            ),
            0,
        )
        bins[(r["fan"], r["index"], speed)].append(r)
    out = []
    for k, runs in bins.items():
        rates = [x["pct"] * 3600 / (x["end"] - x["start"]) for x in runs]
        ratios = [x["pct"] / x["wh"] for x in runs if (x.get("wh") or 0) > 0]
        out.append(
            [*k, len(runs), round(median(rates), 2), round(median(ratios), 2) if ratios else None]
        )
    return out[:48]


def evaluate(rt, now, evidence):
    d, opt = rt.data, rt.opt
    h = d["book"].setdefault("review17", {})
    states = getattr(rt.hass, "states", {})
    lens = d["lens"]
    points = [
        p
        for p in evidence["points"]
        if 0 <= now - p["t"] <= 21600 and available(d["health"].get(p["source"]), now)
    ]
    windows = paths(d, points, now)
    rooms = d["room_quality"]
    out = next(
        (
            [r["at"], r["value"]]
            for r in rooms
            if r["key"] == "outdoor"
            and r["status"] == "current"
            and r.get("at")
            and r.get("value") is not None
            and 0 <= now - r["at"] <= 1800
        ),
        None,
    )
    pending = list(h.get("pending", []))
    frozen = h.get("frozen", {})
    score, rise = verify(h, now, windows, out, True)
    monitors, flags = channels(d, h, now)
    reports = [
        r
        for r in d["reports"]
        if not r["missing"]
        and not r["out"]
        and available(d["health"].get(r["agency"]), now)
        and (not r.get("expires") or r["expires"] > now)
    ]
    nearest = min((p["km"] for p in points), default=None)
    high = [
        r["index"]
        for r in lens["rooms"]
        if (base := r["stats"][0][1]) is not None
        and (room := rooms[r["index"]])["status"] == "current"
        and room.get("value") is not None
        and room["value"] >= base + max(5, base / 2)
    ]
    issues = sorted(set(flags + d["evolution"]["bad"]))
    factors = []
    if points:
        factors.append("Recent heat")
    if nearest is not None and nearest <= opt.get("alert_radius", 5):
        factors.append("Inside alert radius")
    if windows:
        factors.append("Wind aligned")
    if lens["trend"]["label"] == "Increasing":
        factors.append("Activity rising")
    if reports:
        factors.append("Agency context")
    if high:
        factors.append("Above room baseline")
    if any(r["status"] == "current" and r.get("event") for r in rooms):
        factors.append("Elevated particles")
    gaps = []
    if not lens["full"]:
        gaps.append("Satellite coverage")
    meta = d["health"].get("Weather")
    wind_enabled = d.get("models", True)
    wind_status = (
        "disabled"
        if not wind_enabled
        else "unconfigured"
        if not meta
        else "failed"
        if meta.get("error")
        else "current"
        if available(meta, now)
        else "late"
    )
    if wind_enabled and (
        wind_status != "current"
        or not any(
            r["t"] <= now < r["t"] + 3600
            and r.get("wind_direction_10m") is not None
            and r.get("wind_speed_10m") is not None
            for r in d.get("Weather", [])
        )
    ):
        if wind_status == "current":
            wind_status = "late"
        gaps.append("Wind")
    if any(r["status"] != "current" for r in rooms) or issues:
        gaps.append("Household")
    if any(
        r["missing"]
        or (r.get("expires") and r["expires"] <= now)
        or not available(d["health"].get(r["agency"]), now)
        for r in d["reports"]
    ) or any(not available(d["health"].get(k), now) for k in d.get("baselines", [])):
        gaps.append("Agency updates")
    prior = getattr(rt, "last17", None)
    if prior and not 0 <= now - prior["t"] <= 180:
        prior = None
    previous = prior or {}
    lead = sorted(r["origin"] for r in windows if r["start"] - now <= lens["lead"] * 60)
    weak = [
        f"{r['fan'] + 1}.{r['room'] + 1}"
        for r in lens["devices"]
        if len(r["history"]) >= 4 and r["history"][-1] < min(r["history"][:-1])
    ]
    current = {
        "t": now,
        "near": lead,
        "enabled": wind_enabled,
        "rooms": {
            i: r["key"]
            for i, r in enumerate(rooms)
            if r["status"] == "current" and r.get("value") is not None
        },
        "above": high,
        "slow": d["evolution"]["late"],
        "weak": weak,
        "issues": issues,
        "flags": flags,
        "count": len(windows),
        "factors": factors,
        "gaps": gaps,
    }
    rt.last17 = current
    changes = h.setdefault("log", [])
    signals = []

    def emit(key, old, value):
        if prior:
            d["event_fields"][key] = {"at": now, "previous": old, "current": value}
            signals.append(key)

    comparable = prior and prior["enabled"] == wind_enabled and not gaps and not prior["gaps"]
    if comparable and len(factors) != len(prior["factors"]):
        emit(
            "assessment_up" if len(factors) > len(prior["factors"]) else "assessment_down",
            prior["factors"],
            factors,
        )
    if (
        prior
        and wind_enabled
        and prior["enabled"]
        and not any(k in gaps + prior["gaps"] for k in ("Satellite coverage", "Wind"))
    ):
        if len(windows) >= 2 > prior["count"]:
            emit("aligned_sources", prior["count"], len(windows))
        if set(lead) - set(prior["near"]):
            added = sorted(set(lead) - set(prior["near"]))
            emit(
                "source_near",
                prior["near"][:12],
                (added + [x for x in lead if x not in added])[:12],
            )
            d["event_fields"]["source_near"].update(
                added=added,
                total=len(lead),
                omitted=max(0, len(lead) - 12),
                ranking="all qualifying groups",
            )
    if rise and out:
        emit("window_rise", pending[3], out[1])
        if prior:
            d["event_fields"]["window_rise"].update(
                frozen=frozen,
                start=pending[0],
                end=pending[1],
                sample_at=out[0],
                gaps=gaps,
                provisional=bool(gaps or not frozen or not wind_enabled),
                ranking="earliest",
                attribution="unverified",
            )
    for key, topic in [
        ("above", "room_above"),
        ("slow", "room_slow"),
        ("weak", "fan_low"),
        ("flags", "sensor_conflict"),
        ("issues", "readiness_drop"),
    ]:
        if prior and set(current[key]) - set(previous[key]):
            if key in ("above", "slow"):
                eligible = [
                    i
                    for i in current[key]
                    if i in current["rooms"] and current["rooms"][i] == prior["rooms"].get(i)
                ]
                if not set(eligible) - set(previous[key]):
                    continue
                emit(topic, previous[key], eligible)
                continue
            emit(topic, previous[key], current[key])
    if not changes or changes[-1][1:] != [factors, gaps]:
        changes.append([now, factors, gaps])
        del changes[:-80]
        rt.revision += 1
    d["pulse"] = {
        "at": now,
        "wind_status": wind_status,
        "date": datetime.fromtimestamp(now, rt.zone).date().toordinal(),
        "factors": factors,
        "gaps": gaps,
        "log": changes[-4:],
        "nearest": nearest,
        "reports": len(reports),
        "windows": [{**r, "steps": r["steps"][:2]} for r in windows[:8]],
        "total": len(windows),
        "score": score,
        "sites": sites(d, h),
        "monitors": monitors,
        "issues": issues,
        "above": high,
        "lab": lab(d, h, states, opt, now),
        "passes": timetable(states.get(opt["pass17"]), now, rt.identity)
        if opt.get("pass17")
        else [],
        "repeat": opt.get("repeat17", 0),
    }
    briefing.update(rt, now, windows)
    return signals


def validate(h):
    """Only restore bounded, typed history. Bad input must never drive transitions."""

    def number(x):
        return type(x) in (int, float) and isfinite(x)

    def rows(values, n, cap):
        return (
            isinstance(values, list)
            and len(values) <= cap
            and all(isinstance(x, list) and len(x) == n and all(map(number, x)) for x in values)
        )

    try:
        frozen = h.get("frozen", {})
        if not isinstance(frozen, dict) or any(
            k not in ("origin", "source", "point", "at")
            or not (number(v) if k == "at" else isinstance(v, str))
            for k, v in frozen.items()
        ):
            raise ValueError
        if not rows(h.get("checks", []), 5, 60) or not rows(
            [h["pending"]] if "pending" in h else [], 6, 1
        ):
            raise ValueError
        if len(h.get("labels", {})) > 100 or any(
            v not in LABELS for v in h.get("labels", {}).values()
        ):
            raise ValueError
        if not all(rows(r, 3, 160) for r in h.get("speed", {}).values()):
            raise ValueError
        if not isinstance(h.get("log", []), list) or any(
            not isinstance(r, list)
            or len(r) != 3
            or not number(r[0])
            or not all(isinstance(a, list) and all(isinstance(k, str) for k in a) for a in r[1:])
            for r in h.get("log", [])
        ):
            raise ValueError
        for m in h.get("meters", {}).values():
            if (
                not number(m["start"])
                or not isinstance(m["hours"], list)
                or not all(map(number, m["hours"]))
            ):
                raise ValueError
            for t, value, unit in m["last"].values():
                if not number(t) or not number(value):
                    raise ValueError
            if "change" in m:
                t, changes = m["change"]
                if not number(t) or not isinstance(changes, list):
                    raise ValueError
                for k, v, u, a in changes:
                    if not isinstance(k, str) or not number(v) or not number(a):
                        raise ValueError
    except (TypeError, ValueError, KeyError, AttributeError) as err:
        raise TypeError("Invalid property history") from err
