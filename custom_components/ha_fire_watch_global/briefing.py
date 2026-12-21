"""Local-only review. Observations, model scenarios and official updates stay distinct."""

from collections import defaultdict
from itertools import pairwise
from statistics import median

from . import events, review19
from .core import DAY, available
from .lens import wind_path

H = 3600


def repair_history(h):
    """Quarantine invalid optional sections without dropping independent evidence."""
    from math import isfinite

    def num(x):
        return type(x) in (float, int) and isfinite(x)

    def case(r):
        return (
            isinstance(r, dict)
            and isinstance(r.get("origin"), str)
            and all(num(r.get(k)) for k in ("start", "end", "issued", "base"))
            and isinstance(r.get("revisions"), list)
            and len(r["revisions"]) <= 6
            and all(
                isinstance(v, list) and len(v) == 4 and all(map(num, v[:3])) for v in r["revisions"]
            )
        )

    if not isinstance(h.get("insights", {}), dict):
        h.pop("insights")
        return ["insights"]
    d = h.get("insights", {})
    broken = []
    tables = {
        "controls": (
            168,
            lambda r: (
                len(r) in (2, 4) and num(r[0]) and type(r[1]) is bool and all(map(num, r[2:]))
            ),
        ),
        "issued": (60, case),
        "agencies": (100, lambda r: len(r) in (9, 10) and num(r[0]) and isinstance(r[8], list)),
        "changes": (
            120,
            lambda r: len(r) == 3 and num(r[0]) and all(isinstance(x, str) for x in r[1:]),
        ),
    }
    for k, (cap, check) in tables.items():
        rows = d.get(k, [])
        if (
            not isinstance(rows, list)
            or len(rows) > cap
            or not all(isinstance(r, dict if k == "issued" else list) and check(r) for r in rows)
        ):
            broken.append(k)
        elif k == "controls":
            # Legacy single observations cannot establish an hour of coverage.
            d[k] = [r for r in rows if len(r) == 4]
    for k in ("receipts", "latest", "feeds", "counts", "last", "cadence"):
        obj = d.get(k, {})
        if (
            not isinstance(obj, dict)
            or k in ("counts", "receipts")
            and any(
                not isinstance(m, dict)
                or any(not str(t).isdecimal() or not num(v) for t, v in m.items())
                for m in obj.values()
            )
            or k == "cadence"
            and any(
                not isinstance(m, list) or len(m) > 33 or not all(map(num, m)) for m in obj.values()
            )
        ):
            broken.append(k)
    for k in broken:
        d.pop(k, None)
    return broken


def remap(h, previous, current):
    """Reset only evidence derived from a changed input."""
    old = previous if isinstance(previous, list) else []

    def changed(i):
        return old[i : i + 1] != current[i : i + 1]

    # Preserve actual provider checks and hardware reports across model changes.
    store = h.get("review19")
    if isinstance(store, dict) and any(changed(i) for i in (0, 1, 9)):
        for field in ("lead", "shift"):
            store.pop(field, None)
    if changed(0):
        for k in ("agencies", "latest", "feeds", "changes"):
            h.pop(k, None)
    if any(changed(i) for i in (0, 1, 4, 9)):
        if isinstance(store, dict):
            for field in ("matched20", "match_tick", "runs20"):
                store.pop(field, None)
        for k in ("issued", "controls"):
            h.pop(k, None)
    for i, k in ((2, "indoor"), (4, "outdoor")):
        if changed(i):
            h.get("receipts", {}).pop(k, None)
    for i in range(4):
        if changed(10 + i):
            for k in ("counts", "last", "cadence"):
                mapping = h.get(k, {})
                for channel in list(mapping):
                    if channel.startswith(str(i + 1) + "."):
                        del mapping[channel]


def readiness(states, ids, prior, now):
    rows = []
    for eid in ids:
        s = states.get(eid)
        old = prior.get(eid, {})
        at = (
            (getattr(s, "last_reported", None) or s.last_updated).timestamp()
            if s and getattr(s, "last_updated", None)
            else 0
        )
        valid = (
            s
            and not s.attributes.get("restored")
            and s.state in ("on", "off")
            and s.attributes.get("device_class") in ("gas", "smoke", "carbon_monoxide")
        )
        wait = old.get("wait", 0)
        if not valid:
            status = "offline" if old.get("at") or s else "starting"
            wait = max(now, old.get("at", 0))
        elif not 0 <= now - at <= DAY:
            status = "delayed"
            wait = now
        elif wait and at <= wait:
            status = "awaiting report"
        else:
            status = "restored" if wait else "current"
            wait = 0
        row = {
            "at": at or old.get("at", 0),
            "status": status,
            "wait": wait,
            "kind": s.attributes.get("device_class") if s else None,
        }
        prior[eid] = row
        rows.append(row)
    return rows


def sensitivity(d, w, now):
    if not w:
        return None
    met = {x["t"]: x for x in d["Weather"]}
    point = next((x for x in d["points"] if x["id"] == w.get("point")), None)
    if not point:
        return None
    tests = []
    for turn, scale in [(-10, 1), (10, 1), (0, 0.9), (0, 1.1)]:
        changed = {}
        for t, v in met.items():
            speed = v.get("wind_speed_10m")
            bearing = v.get("wind_direction_10m")
            if None not in (speed, bearing):
                changed[t] = {
                    **v,
                    "wind_speed_10m": speed * scale,
                    "wind_direction_10m": (bearing + turn) % 360,
                }
        result = wind_path(point, changed, now, d.get("angle", 30), d.get("wind_min", 5))
        tests.append(result["start"] if result else None)
    return tests


def matching(d, h, now, windows):
    # Freeze the first issued path. Never score revisions retrospectively.
    log = h.setdefault("issued", [])
    score = d["pulse"]["score"]
    active = score.get("next")
    source = score.get("source") or {}
    if active and source.get("origin"):
        if not log or log[-1]["start"] != active[0]:
            log.append(
                {
                    "origin": source["origin"],
                    "point": source.get("point"),
                    "start": active[0],
                    "end": active[1],
                    "issued": now,
                    "base": active[3],
                    "revisions": [],
                }
            )
        item = log[-1]
        w = next((w for w in windows if w["origin"] == item["origin"]), None)
        if w and now < item["start"]:
            recent = item["revisions"][-1][1:3] if item["revisions"] else active[:2]
            if max(abs(a - b) for a, b in zip(recent, [w["start"], w["end"]], strict=True)) >= 900:
                item["revisions"].append([now, w["start"], w["end"], w["point"]])
                del item["revisions"][:-6]
    del log[:-60]
    for item in log:
        if "result" in item:
            continue
        for start, end, _, n, hits in score["last"]:
            if (item["start"], item["end"]) == (start, end):
                item.update(result="excluded" if n < 2 else "rise" if hits else "no rise", n=n)
    controls = h.setdefault("controls", [])
    hour = now // H
    samples = d.get("measurements", {}).get("outdoor", [])
    reliable = (
        not d["pulse"]["gaps"]
        and d["pulse"]["wind_status"] == "current"
        and not windows
        and not active
    )
    if not controls or controls[-1][0] != hour:
        controls.append([hour, reliable and now % H <= 900, now, now])
    else:
        row = controls[-1]
        row[1] = row[1] and reliable and 0 <= now - row[3] <= 1200
        row[3] = now
    del controls[:-168]
    comparison = []
    for k, ok, first, last in controls:
        if first - k * H > 900 or last - k * H < 2700 or not ok or k >= hour or not log:
            continue
        rows = [(t, v) for t, v in samples if t // H == k]
        if len(rows) < 3 or rows[0][0] - k * H > 900 or rows[-1][0] - k * H < 2700:
            continue
        base = rows[0][1]
        if any(
            r.get("result") in ("rise", "no rise")
            and r["start"] // H % 24 == k % 24
            and abs(r["base"] - base) <= 5
            and r["start"] // H != k
            for r in log
        ):
            comparison.append(any(v - base >= max(5, base / 4) for _, v in rows[1:]))
    return {"cases": log[-8:], "controls": [sum(comparison), len(comparison)]}


def room_pairs(d, opt, now):
    series = []
    for eid in opt.get("rooms", []):
        rows = [(t, v) for t, v in d.get("room_samples", {}).get(eid, []) if 0 <= now - t < 7 * DAY]
        base = median(v for t, v in rows) if len(rows) >= 12 else None
        changes = {}
        if base is not None:
            start = last = None
            prev = None
            for t, v in rows:
                if last is None or t - last > 1800:
                    start = None
                if (
                    start is None
                    and v >= base + max(5, base / 2)
                    and last is not None
                    and t - last <= 1800
                    and prev < base + max(5, base / 2)
                ):
                    start = t
                    changes[t] = None
                elif start is not None and v <= base + 2:
                    changes[start] = round((t - start) / 60)
                    start = None
                last = t
                prev = v
        series.append((base, len(rows), changes))
    result = []
    for i, (a, n, x) in enumerate(series):
        for j, (b, m, y) in enumerate(series[:i]):
            pairs = []
            unused = set(y)
            for t in x:
                if not unused:
                    break
                u = min(unused, key=lambda k: (abs(k - t), k))
                if abs(t - u) <= 900:
                    unused.remove(u)
                    if None not in (x[t], y[u]):
                        pairs.append(x[t] - y[u])
            result.append(
                [
                    i,
                    j,
                    a,
                    b,
                    n,
                    m,
                    len(pairs),
                    median(pairs) if len(pairs) >= 3 else None,
                    [min(pairs), max(pairs)] if len(pairs) >= 3 else None,
                ]
            )
    return result


def matched_runs(d, h):
    groups = defaultdict(list)
    for s in d["evolution"]["sessions"]:
        if (
            s.get("before") is None
            or s.get("outdoor") is None
            or s.get("pct") is None
            or s["end"] <= s["start"]
        ):
            continue
        speed = next(
            (
                v
                for a, v, b in h.get("speed", {}).get(str(s["fan"]), [])
                if v and a <= s["start"] and b >= s["end"]
            ),
            None,
        )
        if speed:
            groups[
                (
                    s["fan"],
                    s["index"],
                    speed,
                    int(s["before"] // 10) * 10,
                    int(s["outdoor"] // 10) * 10,
                )
            ].append(s)
    out = []
    for key, runs in groups.items():
        covered = [r for r in runs if (r.get("wh") or 0) > 0]
        out.append(
            [
                *key,
                len(runs),
                len(runs) - len(covered),
                round(median(r["pct"] * H / (r["end"] - r["start"]) for r in runs), 1)
                if len(runs) >= 3
                else None,
                round(median(r["pct"] / r["wh"] for r in covered), 2)
                if len(covered) >= 3
                else None,
            ]
        )
    return sorted(out, key=lambda a: -a[5])[:24]


def cadence(d, h, now):
    logs = h.setdefault("cadence", {})
    out = []
    for m in d["evolution"]["channels"]:
        for i, v in enumerate(m["values"]):
            key = f"{m['slot']}.{i + 1}"
            rows = logs.setdefault(key, [])
            t = v.get("at")
            if (
                t
                and v["quality"] == "Reporting"
                and v["channel"] != "unmapped"
                and 0 <= now - t < DAY * 7
                and (not rows or t > rows[-1])
            ):
                rows.append(t)
            # Store hour totals and up to 32 exact intervals for cadence.
            counts = h.setdefault("counts", {}).setdefault(key, {})
            if rows:
                counts[str(rows[-1] // H)] = counts.get(str(rows[-1] // H), 0) + int(
                    h.setdefault("last", {}).get(key) != rows[-1]
                )
                h["last"][key] = rows[-1]
            h["counts"][key] = counts = {
                k: n for k, n in counts.items() if 0 <= now // H - int(k) < 168
            }
            logs[key] = rows = [t for t in rows if 0 <= now - t and 0 <= now // H - t // H < 168][
                -33:
            ]
            out.append(
                [
                    key,
                    v["channel"],
                    v.get("unit"),
                    v["quality"],
                    sum(counts.values()),
                    168 - len(counts),
                    median(b - a for a, b in pairwise(rows)) if len(rows) > 1 else None,
                ]
            )
    return out


def journal(d, h, now):
    # A gap in a poll is not an agency status transition.
    changes = h.setdefault("changes", [])
    agencies = h.setdefault("agencies", [])
    last = h.setdefault("latest", {})
    for r in d.get("reports", []):
        key = r["agency"] + "|" + r["id"]
        state = [r.get("date"), r.get("status"), r.get("out"), r.get("missing"), r.get("published")]
        state.append(r.get("level"))
        if last.get(key) == state:
            continue
        last[key] = state
        agencies.append(
            [now, r["agency"], r["id"], *state[:5], (r.get("matches") or [])[:8], state[5]]
        )
    del agencies[:-100]
    if len(last) > 250:
        h["latest"] = dict(list(last.items())[-250:])
    for name, meta in d["health"].items():
        ok = available(meta, now)
        previous = h.setdefault("feeds", {}).get(name)
        if previous is not None and previous != ok:
            changes.append([now, "Recovered" if ok else "Interrupted", name])
        h["feeds"][name] = ok
    del changes[:-120]
    return changes, agencies


def correction(old, p, now):
    if old and any(
        p.get(k) != old.get(k) for k in ("t", "km", "deg", "lat", "lon", "conf", "frp", "power")
    ):
        prior = {k: v for k, v in old.items() if k not in ("before", "editions")}
        editions = [*old.get("editions", []), *([old["before"]] if old.get("before") else [])]
        return {**p, "received": now, "corrected": now, "before": prior, "editions": editions[-6:]}
    return {
        **p,
        "received": old.get("received", now),
        **{k: old[k] for k in ("corrected", "before", "editions") if k in old},
    }


def update(rt, now, windows):
    d, opt = rt.data, rt.opt
    parent = d["book"]["review17"]
    h = parent.setdefault("insights", {})
    changes, agencies = journal(d, h, now)
    receipt = h.setdefault("receipts", {})
    for key in ("outdoor", "indoor"):
        old = receipt.get(key, {})
        receipt[key] = {
            str(t): old.get(str(t), now)
            for t, _ in d.get("measurements", {}).get(key, [])
            if 0 <= now - t < 7 * DAY
        }
    targets = opt.get("phones", [])
    d["brief18"] = {
        "detectors": readiness(
            getattr(rt.hass, "states", {}),
            opt.get("alarms", []),
            rt.__dict__.setdefault("device18", {}),
            now,
        ),
        "maintenance": opt.get("maintenance"),
        "changes": changes[-12:],
        "agencies": agencies[-15:],
        "policy": {
            "targets": len(targets),
            "exceptions": len(opt.get("night17", [])),
            "quiet": [opt.get("quiet_start", 0), opt.get("quiet_end", 0)],
            "mode": opt.get("mode", "home"),
        },
        "nearest": d["lens"].get("arrival"),
        "earliest": windows[0] if windows else None,
        "sensitivity": [
            sensitivity(d, w, now)
            for w in [d["lens"].get("arrival"), windows[0] if windows else None]
        ],
        "review": matching(d, h, now, windows),
        "channels": cadence(d, h, now),
        "pairs": room_pairs(d, opt, now),
        "matched": matched_runs(d, parent),
    }
    review19.record(d, opt, h, now, windows)
    events.record(d, h, windows, now)
