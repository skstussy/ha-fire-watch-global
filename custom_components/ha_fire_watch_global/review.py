"""Local smoke outlook, ventilation history and incident evidence. No device control."""

import itertools
from collections import defaultdict
from datetime import datetime
from statistics import median

from .const import VERSION
from .core import DAY, available


def exposure(d, now, evidence):
    """Conditional hourly screening. Missing model data stays unknown."""
    hours = []
    for h in evidence["outlook"][:48]:
        wind = h["aligned"]
        pm = h.get("pm")
        high = None if pm is None else pm >= d["threshold"]
        rank = None if wind is None else 2 if wind and high else 1 if wind else 0
        hours.append([h["t"], rank, pm, h.get("wind"), h.get("speed")])
    facts = d["brief"]["facts"]
    rank = hours[0][1]
    if rank is not None and (rank or facts["plume"]):
        rank = 2 if rank == 2 or facts["outdoor"] or (facts["plume"] and facts["model"]) else 1
    windows = []
    for t, level, *_ in hours:
        if level:
            if windows and windows[-1]["end"] == t:
                windows[-1].update(end=t + 3600, peak=max(windows[-1]["peak"], level))
            else:
                windows.append({"start": t, "end": t + 3600, "peak": level})
    station = d.get("station")
    local = None
    if station and station["speed"] >= d["wind_min"]:
        local = any(
            0 <= now - p["t"] <= 21600
            and p["km"] <= 100
            and available(d["health"].get(p["source"]), now)
            and abs((p["deg"] - station["from"] + 180) % 360 - 180) <= d["angle"]
            for p in evidence["points"]
        )
        if not local and d["focus"]["gaps"]:
            local = None
    return {
        "hours": hours,
        "rank": rank,
        "windows": windows,
        "local": local,
        "conflict": local is not None and hours[0][1] is not None and bool(hours[0][1]) != local,
        "complete": sum(h[1] is not None and h[2] is not None for h in hours),
    }


def typical(samples, now, zone):
    local = datetime.fromtimestamp(now, zone)
    today = local.date()
    result = []
    for span in (7, 30, 90):
        values = list(
            {
                row[3]: row[1]
                for row in samples
                if row[2] == local.hour
                and 0 <= (today.toordinal() - row[3] - 1) < span
                and (row[4] == (local.weekday() >= 5) or span == 7)
            }.values()
        )
        result.append([span, round(median(values), 1) if len(values) >= 3 else None, len(values)])
    return result


def household(d, opt, states, now, zone):
    b = d["book"]
    saved = b.setdefault("profiles", {})
    cadence = b.setdefault("cadence", {})
    ids = [k for k in (opt.get("indoor"), opt.get("outdoor"), *opt.get("rooms", [])[:8]) if k]
    fine = b.setdefault("fan_samples", {})
    if not opt.get("purifiers"):
        fine.clear()
    metrics = []
    for i, r in enumerate(d["room_quality"]):
        k = str(i)
        history = saved.setdefault(k, [])
        t = r["at"]
        times = cadence.setdefault(k, [])
        if r["status"] == "current" and t and (not times or times[-1] < t):
            times.append(t)
            if opt.get("purifiers") and r["key"] != "outdoor":
                samples = fine.setdefault(k, [])
                if not samples or t > samples[-1][0]:
                    samples.append([t, r["value"]])
                del samples[:-2160]
        if (
            k in fine
            and fine[k]
            and (fine[k][0][0] < now - DAY * d["retention"] or fine[k][-1][0] > now)
        ):
            fine[k] = [p for p in fine[k] if 0 <= now - p[0] <= DAY * d["retention"]]
        times[:] = [v for v in times[-25:] if 0 <= now - v <= DAY]
        if len(times) >= 3:
            r["cadence"] = round(median(y - x for x, y in itertools.pairwise(times)))
        if history and (
            history[0][0] < now - (90 if d["extended"] else 30) * DAY or history[-1][0] > now
        ):
            history[:] = [
                v for v in history if 0 <= now - v[0] <= (90 if d["extended"] else 30) * DAY
            ]
        if r["status"] == "current" and t and (not history or t > history[-1][0]):
            at = datetime.fromtimestamp(t, zone)
            if history and history[-1][2:4] == [at.hour, at.date().toordinal()]:
                history.pop()
            history.append([t, r["value"], at.hour, at.date().toordinal(), at.weekday() >= 5])
            del history[:-2160]
        stats = typical(history, t or now, zone)[: 3 if d["extended"] else 2]
        base = next((v for _, v, _ in reversed(stats) if v is not None), None)
        current = r["status"] == "current"
        metrics.append(
            {
                "stats": stats,
                "unusual": bool(
                    current and base is not None and r["value"] >= base + max(10, base * 0.5)
                ),
                "delta": round(r["value"] - base, 1) if current and base is not None else None,
            }
        )
    devices = []
    logs = b.setdefault("ventilation", {})
    for i, key in enumerate(opt.get("purifiers", [])[:6]):
        s = states.get(key)
        stamp = int((s.last_reported or s.last_updated).timestamp()) if s else 0
        status = (
            s.state
            if s
            and not s.attributes.get("restored")
            and s.state in ("on", "off")
            and 0 <= now - stamp < DAY
            else "unknown"
        )
        log = logs.setdefault(str(i), [])
        if log and (not d.get("last_fan_check") or now - d["last_fan_check"] > 180):
            log.append([now, "unknown"])
        if not log or status != log[-1][1] or now < log[-1][0]:
            log.append([now, status])
        log[:] = [a for a in log[-100:] if 0 <= now - a[0] <= DAY * d["retention"]]
        periods = []
        for j in range(len(log) - 1, -1, -1):
            if len(periods) == 5:
                break
            start, v = log[j]
            if v != "on" or j == 0 or log[j - 1][1] != "off":
                continue
            closed = j + 1 < len(log)
            end = log[j + 1][0] if closed else now
            if closed and log[j + 1][1] != "off":
                continue
            readings = []
            for idx, r in enumerate(d["room_quality"]):
                if r["key"] == "outdoor":
                    continue
                series = (
                    d["room_samples"].get(ids[idx], [])
                    if r["key"] == "room"
                    else d["measurements"]["indoor"]
                )

                detailed = fine.get(str(idx), [])
                if detailed:
                    series = [p for p in series if p[0] < detailed[0][0]] + detailed

                def sample(a, z, series=series):
                    values = [v for t, v in series if a <= t < z and 0 <= v <= 10000]
                    return round(median(values), 1) if values else None

                readings.append(
                    [
                        idx,
                        sample(max(start - 1800, log[j - 1][0]), start),
                        sample(start, end),
                        sample(
                            end, min(end + 1800, log[j + 2][0] if j + 2 < len(log) else end + 1800)
                        )
                        if closed
                        else None,
                    ]
                )
            periods.append([start, end if closed else None, readings])
        devices.append(
            {
                "name": str(s.attributes.get("friendly_name") or key)[:80] if s else "Unavailable",
                "status": status,
                "periods": periods[::-1],
            }
        )
    d["last_fan_check"] = now
    return metrics, devices


def history(d, now, evidence):
    b = d["book"]
    records = b.setdefault("tracks", {})
    cut = now - d["retention"] * DAY
    seen = defaultdict(list)
    valid = {p["id"] for p in evidence["points"] if available(d["health"].get(p["source"]), now)}
    for p in d["points"]:
        if p.get("group") and cut <= p["t"] <= now:
            seen[p["group"]].append(p)
    associations = defaultdict(list)
    for r in d["reports"]:
        for key in r.get("matches", []):
            associations[key].append(r["id"])
    back = []
    for key, points in seen.items():
        prev = records.get(key, {})
        first = min(p["t"] for p in points)
        last = max(p["t"] for p in points)
        prior = prev.get("last")
        if (
            prior
            and last - prior >= 21600
            and not any(last - 21600 < p["t"] < last for p in points)
            and last >= now - 21600
            and any(p["id"] in valid and p["t"] == last for p in points)
        ):
            back.append(key)
        recent = sum(p["t"] > now - 21600 for p in points)
        older = sum(now - 43200 < p["t"] <= now - 21600 for p in points)
        bins = [
            sum(now - (i + 1) * 10800 < p["t"] <= now - i * 10800 for p in points) for i in range(4)
        ]
        status = (
            "Limited coverage"
            if not d["analysis"]["covered"]
            else "Observation gap"
            if not recent
            else "New"
            if first > now - 21600
            else "Intermittent"
            if not older or not bins[1] and bins[2]
            else "Increasing"
            if recent > older
            else "Decreasing"
            if recent < older
            else "Repeated"
        )
        records[key] = {
            "first": first,
            "last": last,
            "nearest": min(p["km"] for p in points),
            "sources": sorted({p["source"] for p in points}),
            "count": len(points),
            "reports": associations[key][:10],
            "status": status,
            "bins": bins[::-1],
        }
    b["tracks"] = dict(
        sorted(((k, v) for k, v in records.items() if k in seen), key=lambda kv: -kv[1]["last"])[
            :300
        ]
    )
    return sorted(back)[:50]


def analyse(d, opt, states, now, zone, last, state, evidence, changes, rt=None):
    old = last.get("analysis12", {})
    display = exposure(d, now, d)
    screen = display if evidence is d else exposure(d, now, evidence)
    metrics, devices = household(d, opt, states, now, zone)
    returned = history(d, now, evidence)
    pairs = d["focus"]["possible"]
    sustained = sorted(
        i for i in d["focus"]["sustained"] if d["room_quality"][i]["key"] != "outdoor"
    )
    poor = [
        i
        for i, r in enumerate(d["room_quality"])
        if r["status"] in ("constant", "range", "units", "invalid")
    ]
    active = next((w["start"] for w in screen["windows"] if now < w["start"] <= now + 10800), None)
    rank = screen["rank"]
    current = state["analysis12"] = {
        "window": active or old.get("window", 0),
        "rank": rank,
        "inputs": [
            screen["hours"][0][2] is not None,
            *(d["brief"]["facts"][k] is not None for k in ("plume", "outdoor")),
        ],
        "poor": poor,
        "sustained": sustained,
        "fans": [a["status"] for a in devices],
        "gaps": d["focus"]["gaps"],
        "corroborated": sorted(
            r["id"]
            for r in d["reports"]
            if r["id"] in d["live_zones"]
            and r["id"] in d["watch"]
            and not r["out"]
            and set(r.get("matches", [])) & set(state["readiness"]["many"])
            and r.get("edge") is not None
            and available(d["health"].get(r.get("boundary") or r["agency"]), now)
        ),
    }
    d["review"] = {
        "version": VERSION,
        "screen": display,
        "metrics": metrics,
        "devices": devices,
        "grouping": bool(opt.get("group_alerts")),
        "returned": returned,
        "total": sum(len(a) for a in d["book"]["profiles"].values()),
        "growth": sum(
            1 for rows in d["book"]["profiles"].values() for a in rows if a[0] // DAY == now // DAY
        ),
    }
    output = []

    def add(key, **fields):
        output.append(key)
        d["event_fields"][key] = fields

    if old:
        if active and active != old["window"]:
            add("approaching_window", start=active)
        if (
            rank is not None
            and old["rank"] is not None
            and old["inputs"] == current["inputs"]
            and rank != old["rank"]
        ):
            add(
                "exposure_up" if rank > old["rank"] else "exposure_down",
                previous=old["rank"],
                current=rank,
            )

        def names(indices):
            return [d["room_quality"][i]["name"] for i in indices]

        if "room_pair" in changes and display["rank"] and screen["rank"]:
            add(
                "paired_context",
                rooms=names(d["focus"]["pair_indices"]),
                lag=[v["lag"] for v in pairs if v["index"] in d["focus"]["pair_indices"]],
            )
        if len(sustained) >= 2 and len(old["sustained"]) < 2 and d["focus"]["duration_indices"]:
            add("rooms_sustained", rooms=names(sustained))
        if "room_return" in changes:
            candidates = d["event_fields"]["room_return"]["indices"]
            for i, r in enumerate(d["room_quality"]):
                if (
                    r["key"] != "outdoor"
                    and i in candidates
                    and metrics[i]["delta"] is not None
                    and metrics[i]["delta"] <= 5
                ):
                    add(
                        "typical_indoor",
                        rooms=[
                            r["name"]
                            for i, r in enumerate(d["room_quality"])
                            if i in candidates
                            and r["key"] != "outdoor"
                            and metrics[i]["delta"] is not None
                            and metrics[i]["delta"] <= 5
                        ],
                    )
                    break
        if returned:
            add("group_return", groups=returned)
        if gained := sorted(set(current["corroborated"]) - set(old["corroborated"])):
            add("watch_combined", reports=gained)
        if new := sorted(set(poor) - set(old["poor"])):
            add("monitor_unreliable", rooms=names(new))
        if not current["gaps"]:
            # Distinguish a stable recovery from a single successful check.
            if old["gaps"]:
                current.update(pending=old["gaps"], recovered_at=now)
            elif old.get("pending"):
                if now > old.get("recovered_at", now) and now - old["recovered_at"] <= 180:
                    add("essential_restored", sources=old["pending"])
                else:
                    current.update(pending=old["pending"], recovered_at=now)
    if rt:
        from .perspective import evaluate_local

        output += evaluate_local(rt, now, evidence, screen)
    return output
