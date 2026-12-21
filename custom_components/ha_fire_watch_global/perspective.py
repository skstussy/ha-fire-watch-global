"""Local, conditional forecasts and evidence transitions. No provider or device I/O."""

import itertools
from statistics import mean, median

from .core import DAY, SAT, available


def forecast_quality(d, screen, now):
    rows = []
    for key in SAT:
        meta = d["health"].get(key)
        stamps = [p["t"] for p in d["points"] if p["source"] == key and p["t"] <= now]
        rows.append(
            {
                "key": key,
                "healthy": bool(available(meta, now)),
                "latest": max(stamps, default=None),
                "count": sum(now - t < DAY for t in stamps),
            }
        )
    reasons = []
    if d["limited"] or not all(r["healthy"] for r in rows):
        reasons.append("Satellite coverage incomplete")
    if screen["complete"] < 48:
        reasons.append("Incomplete hourly model")
    if screen["conflict"]:
        reasons.append("Station and model differ")
    if screen["local"] is None:
        reasons.append("Local wind unverified")
    outside = next(
        (r for r in d["room_quality"] if r["key"] == "outdoor" and r["status"] == "current"), None
    )
    if not outside:
        reasons.append("Outdoor monitor unavailable")
    grade = (
        0
        if screen["hours"][0][1] is None or screen["complete"] < 12
        else 1
        if len(reasons) >= 3 or screen["conflict"]
        else 2
        if reasons
        else 3
    )
    return {"grade": grade, "reasons": reasons, "sources": rows}, outside


def accuracy(d, now):
    scores = d["book"].get("scores", {})
    results = []
    for days in [7, 30, 90] if d["extended"] else [7, 30]:
        errors = [v[0] for t, v in scores.items() if 0 < now // 3600 * 3600 - int(t) <= days * DAY]
        results.append(
            {
                "days": days,
                "n": len(errors),
                "bias": round(mean(errors), 1) if errors else None,
                "mae": round(mean(abs(x) for x in errors), 1) if errors else None,
            }
        )
    return results


def response(d, now):
    rooms = []
    for i, r in enumerate(d["room_quality"]):
        if r["key"] == "outdoor":
            continue
        lag = next((p["lag"] for p in d["focus"]["possible"] if p["index"] == i), None)
        recent = [(t, v) for t, v in r["spark"] if 0 <= now - t <= DAY]
        gains = [
            (round(v - u, 1), t)
            for (a, u), (t, v) in itertools.pairwise(recent)
            if 0 < t - a <= 1800 and v > u
        ]
        rise, at = max(gains, default=(None, None))
        rooms.append(
            {
                "index": i,
                "lag": lag,
                "rise": rise,
                "time": at,
                "recovery": r["returned"]["duration"] if r["returned"] else None,
                "first": next((t for t, v in recent if v >= r["limit"]), None),
            }
        )
    return rooms


def episodes(d):
    for fan_idx, fan in enumerate(d["review"]["devices"]):
        summary = []
        for i, r in enumerate(d["room_quality"]):
            if r["key"] == "outdoor":
                continue
            sessions = []
            for start, end, measurements in fan["periods"]:
                if not end or end <= start:
                    continue
                for index, before, during, after in measurements:
                    if index != i or None in (before, during, after):
                        continue
                    fine = d["book"]["fan_samples"].get(str(i), [])
                    covered = [t for t, _ in fine if start <= t < end]
                    if (
                        len(covered) < 2
                        or covered[0] - start > 1800
                        or end - covered[-1] > 1800
                        or any(b - a > 1800 for a, b in itertools.pairwise(covered))
                    ):
                        continue
                    next_change = next(
                        (t for t, _ in d["book"]["ventilation"].get(str(fan_idx), []) if t > end),
                        end + 1800,
                    )
                    recovery = next(
                        (
                            t - start
                            for t, v in fine
                            if start <= t < min(end + 1800, next_change)
                            and during > before
                            and v <= before
                            and t >= end
                        ),
                        None,
                    )
                    sessions.append(
                        [start, end, round(during - before, 1), round(after - before, 1), recovery]
                    )
            if sessions:
                summary.append(
                    {
                        "index": i,
                        "sessions": sessions,
                        "delta": round(median(x[3] for x in sessions), 1),
                        "runtime": sum(x[1] - x[0] for x in sessions),
                    }
                )
        fan["summary"] = summary


def shared(rt, now):
    # Exchange agency IDs only between active entries of this HA instance.
    own = {
        (r["agency"], r["id"]): min(r.get("expires") or now + 181, now + 181)
        for r in rt.data["reports"]
        if not r["missing"]
        and not r["out"]
        and (not r.get("expires") or r["expires"] > now)
        and available(rt.data["health"].get(r["agency"]), now)
    }
    peers = vars(rt.client).setdefault("active_reports", {})
    key = getattr(rt, "place_id", id(rt))
    previous = peers.get(key, (0, {}))[1]
    peers[key] = (
        now,
        {
            token: (until, previous[token][1] if token in previous else now)
            for token, until in own.items()
        },
    )
    active = {
        (agency, uid, k)
        for k, (stamp, reports) in peers.items()
        if k != key and 0 <= now - stamp <= 180
        for (agency, uid), (until, _) in reports.items()
        if until > now and (agency, uid) in own
    }
    # Current availability and remembered membership have different lifetimes.
    closed = {(r["agency"], r["id"]) for r in rt.data["reports"] if r["out"]}
    known = {
        k: t
        for k, t in getattr(rt, "peer_memory", {}).items()
        if k[:2] not in closed and 0 <= now - t < DAY
    }
    # Simultaneous startup reports belong to the initial shared baseline.
    prior_tokens = {pair[:2] for pair in known}
    rt.new_peers = {
        uid
        for agency, uid, k in active - known.keys()
        if (agency, uid) not in prior_tokens
        or peers[k][1][(agency, uid)][1] > peers[key][1][(agency, uid)][1]
    }
    known.update(dict.fromkeys(active, now))
    rt.active_peers = active
    rt.peer_memory = known
    return sorted({uid for _, uid, _ in active})


def align(row, point, d):
    return (
        row[3] is not None
        and row[4] is not None
        and row[4] >= d["wind_min"]
        and abs((point["deg"] - row[3] + 180) % 360 - 180) <= d["angle"]
    )


def match_windows(before, after):
    """Associate overlapping intervals once, preferring the most shared hours."""
    common = sorted(
        (-(min(b, y) - max(a, x)), i, j)
        for i, (a, b) in enumerate(before)
        for j, (x, y) in enumerate(after)
        if min(b, y) > max(a, x)
    )
    matched = {}
    for _, i, j in common:
        if j not in matched and i not in matched.values():
            matched[j] = i
    return matched


def evaluate_local(rt, now, evidence, alert_screen):
    d = rt.data
    opt = rt.opt
    screen = d["review"]["screen"]
    quality, outside = forecast_quality(d, screen, now)
    for window in screen["windows"]:
        data = [
            (h[2], h[0])
            for h in screen["hours"]
            if window["start"] <= h[0] < window["end"] and h[2] is not None
        ]
        window["highest"], window["at"] = max(data, default=(None, None))
    rooms = response(d, now)
    episodes(d)
    alarms = d["focus"]["equipment"][: len(opt.get("alarms", []))]
    shared_ids = shared(rt, now)
    d["insight13"] = {
        "quality": quality,
        "scores": accuracy(d, now),
        "rooms": rooms,
        "alarms": len(alarms),
        "reporting": sum(a["status"] in ("alarm", "reporting") for a in alarms),
        "shared": shared_ids,
    }
    old = getattr(rt, "last_snapshot13", {})
    windows = [(w["start"], w["end"]) for w in alert_screen["windows"]]
    if not 0 <= now - old.get("time", now) <= 180:
        old = {}
    comparable = alert_screen["local"] is not None and alert_screen["hours"][0][1] is not None
    wind = alert_screen["hours"][0]
    points = [
        p
        for p in evidence["points"]
        if 0 <= now - p["t"] <= 21600
        and p["km"] <= 100
        and available(d["health"].get(p["source"]), now)
    ]
    predicted = next(
        (
            p["pm"]
            for p in d["predictions"]
            if outside and p["t"] == outside["at"] // 3600 * 3600 and p["saved"] <= p["t"] - 3600
        ),
        None,
    )
    error = (outside["value"] - predicted) if predicted is not None else None
    d["insight13"].update(error=error, predicted=predicted)
    lagged = [p for p in d["focus"]["possible"] if p["lag"] >= opt.get("lag_minutes", 15) * 60]
    unusual = [
        i
        for i, m in enumerate(d["review"]["metrics"])
        if m["unusual"] and d["room_quality"][i]["key"] != "outdoor"
    ]
    ready = {
        str(i): max(x[0] for room in fan["summary"] for x in room["sessions"])
        for i, fan in enumerate(d["review"]["devices"])
        if fan["summary"]
    }
    current = rt.last_snapshot13 = {
        "time": now,
        "windows": windows,
        "wind": wind[3:5],
        "aligned": wind[1] is not None,
        "conflict": alert_screen["conflict"] if comparable else old.get("conflict", False),
        "error": old.get("error")
        if error is None and now - old.get("sample", 0) <= 1800
        else None
        if error is None
        else error >= opt.get("excess_pm", 10),
        "sample": now if error is not None else old.get("sample", 0),
        "unusual": unusual,
        "reporting": d["insight13"]["reporting"],
        "alarms": len(alarms),
        "shared": sorted({v[1] for v in rt.peer_memory}) if old else [],
        "grade": quality["grade"],
        "fans": ready,
        "pairs": {str(p["index"]): p["at"] for p in lagged},
    }
    signals = []

    def emit(key, **fields):
        signals.append(key)
        d["event_fields"][key] = fields

    if not old or not 0 <= now - old["time"] <= 180:
        return signals
    for j, i in sorted(match_windows(old["windows"], windows).items()):
        previous = old["windows"][i][0]
        if previous - windows[j][0] >= 3600:
            emit("window_earlier", start=windows[j][0], previous=previous)
            break
    if (
        old["aligned"]
        and wind[1]
        and None not in old["wind"]
        and old["wind"][1] >= d["wind_min"]
        and old["wind"][0] != wind[3]
    ):
        turned = [
            p["id"]
            for p in points
            if p["t"] <= old["time"]
            and p.get("received", p["t"]) <= old["time"]
            and align(wind, p, d)
            and not align([None] * 3 + old["wind"], p, d)
        ]
        if turned:
            emit("wind_turns", count=len(turned), direction=wind[3])
    if comparable and current["conflict"] and not old["conflict"]:
        emit("wind_disagreement", direction=wind[3])
    if (
        error is not None
        and current["error"]
        and old["error"] is False
        and now - old["sample"] <= 1800
    ):
        emit("forecast_exceeded", delta=error)
    if gained := [
        p
        for p in lagged
        if p["at"] > old["pairs"].get(str(p["index"]), 0)
        and p["index"] in d["focus"]["pair_indices"]
    ]:
        emit("timed_entry", indices=[p["index"] for p in gained], lags=[p["lag"] for p in gained])
    if len(unusual) >= 2 and len(old["unusual"]) < 2:
        emit("rooms_unusual", indices=unusual)
    if finished := [int(k) for k, t in ready.items() if t > old["fans"].get(k, 0)]:
        emit("fan_measured", indices=finished)
    if len(alarms) == old["alarms"] == old["reporting"] and current["reporting"] < len(alarms):
        emit("detector_gap", reporting=current["reporting"])
    if gained := sorted(set(shared_ids) - set(old["shared"])):
        emit("shared_report", reports=gained)
    if current["grade"] < old["grade"] and current["grade"] <= 1:
        emit("quality_fell", grade=current["grade"])
    return signals
