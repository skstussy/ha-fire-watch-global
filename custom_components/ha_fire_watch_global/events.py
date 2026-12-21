"""Property-local forecast evidence. No I/O, device actions or alert dispatch."""

from math import isfinite

from .core import DAY
from .lens import wind_path

SCENARIOS = ((0, 1), (-10, 1), (10, 1), (0, 0.9), (0, 1.1))


def paths(point, met, now, angle, minimum):
    """Recompute travel for each variation, including the partial first hour."""
    result = []
    for turn, scale in SCENARIOS:
        rows = {}
        for stamp, r in met.items():
            speed = r.get("wind_speed_10m")
            direction = r.get("wind_direction_10m")
            if speed is None or direction is None:
                continue
            rows[stamp] = {
                "t": stamp,
                "wind_direction_10m": (direction + turn) % 360,
                "wind_speed_10m": speed * scale,
            }
        path = wind_path(point, rows, now, angle, minimum)
        result.append([path["start"], path["end"]] if path else [])
    return result


def series(samples, start, end):
    """Require a baseline and a measurement in every third of the interval."""
    baseline = next(((t, x) for t, x in reversed(samples) if start - 1800 <= t < start), None)
    if baseline is None:
        return None
    values = [[], [], []]
    for t, x in samples:
        if start <= t < end:
            values[int((t - start) * 3 // (end - start))].append(x)
    if not all(values):
        return None
    base = baseline[1]
    return base, any(max(v) - base >= max(5, base / 4) for v in values)


def matched(d, h, now):
    """One reference of identical duration per frozen case. Never reuse a reference."""
    cases = h.get("issued", [])
    samples = d.get("measurements", {}).get("outdoor", [])
    controls = {
        k
        for k, ok, first, last in h.get("controls", [])
        if ok and first - k * 3600 <= 900 and last - k * 3600 >= 2700 and (k + 1) * 3600 <= now
    }
    used = set()
    pairs = []
    excluded = {}

    def skip(reason):
        excluded[reason] = excluded.get(reason, 0) + 1

    for case in reversed(cases):
        a, b = case["start"], case["end"]
        if not now - 7 * DAY <= a < b <= now:
            skip("Pending or outside history")
            continue
        if case.get("result") not in ("rise", "no rise"):
            skip("No completed evaluation")
            continue
        actual = series(samples, a, b)
        if not actual:
            skip("Incomplete measured interval")
            continue
        options = []
        for offset in range(-7, 8):
            x, y = a + offset * DAY, b + offset * DAY
            if not offset or x < now - 7 * DAY or y > now:
                continue
            slots = set(range(int(x // 3600), int((y - 1) // 3600) + 1))
            if not slots <= controls or slots & used:
                continue
            ref = series(samples, x, y)
            if ref and abs(ref[0] - actual[0]) <= 5:
                options.append((abs(ref[0] - actual[0]), abs(offset), x, ref, slots))
        if not options:
            skip("No comparable unused reference")
            continue
        _, _, x, ref, slots = min(options)
        used.update(slots)
        pairs.append([a, b, x, *actual, *ref])
    return {"pairs": pairs, "excluded": excluded}


def record(d, h, windows, now):
    store = h["review19"]
    rows = store.get("runs20", [])
    rows = (
        [
            r
            for r in rows
            if isinstance(r, dict)
            and type(r.get("at")) in (int, float)
            and 0 <= now - r["at"] <= 7 * DAY
            and isinstance(r.get("inputs"), list)
            and isinstance(r.get("source"), str)
            and all(
                type(r.get(k)) in (float, int)
                for k in ("angle", "start", "end", "km", "deg", "obs")
            )
        ]
        if isinstance(rows, list)
        else []
    )
    store["runs20"] = rows
    if windows:
        met = {x["t"]: x for x in d.get("Weather", []) if x["t"] >= now // 3600 * 3600}
        points = {x["id"]: x for x in d["points"]}
        angle, minimum = d.get("angle", 30), d.get("wind_min", 5)
        lead = windows[0]
        point = points.get(lead["point"])
        if point:
            prior = rows[-1] if rows else {}
            change = store.get("shift")
            if (
                not prior
                or prior.get("id") != point["id"]
                or prior.get("obs") != point["t"]
                or prior.get("origin") != lead["origin"]
                or (isinstance(change, dict) and change.get("at") == now and prior["at"] != now)
                or prior["at"] // 3600 != now // 3600
            ):
                rows.append(
                    {
                        "at": now,
                        "origin": lead["origin"],
                        "id": point["id"],
                        "obs": point["t"],
                        "km": point["km"],
                        "deg": point["deg"],
                        "source": point["source"],
                        "start": lead["start"],
                        "end": lead["end"],
                        "angle": angle,
                        "minimum": minimum,
                        "stamp": d["health"].get("Weather", {}).get("stamp"),
                        "inputs": [
                            [x["t"], x.get("wind_direction_10m"), x.get("wind_speed_10m")]
                            for x in sorted(met.values(), key=lambda x: x["t"])[:48]
                        ],
                        "gaps": d["pulse"].get("gaps", [])[:12],
                    }
                )
                del rows[:-96]
        d["review19"]["paths20"] = {
            w["point"]: paths(points[w["point"]], met, now, angle, minimum)
            for w in windows[:8]
            if w["point"] in points
        }
    if store.get("match_tick") != now // 300 or not isinstance(store.get("matched20"), dict):
        store["matched20"] = matched(d, h, now)
        store["match_tick"] = now // 300


def consent_channel(state, placement, now):
    from .monitoring import snapshot

    if placement not in ("indoor", "outdoor") or not state:
        return False
    value = snapshot({placement: "candidate"}, {"candidate": state}, now)[0]["value"]
    return value is not None and isfinite(value)
