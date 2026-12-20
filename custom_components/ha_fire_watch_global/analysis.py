"""Bounded UTC history. Only compare days with all hourly feed checks present."""

import itertools
from datetime import datetime
from statistics import median

from .core import DAY, number


def calendar(days, now, extended):
    today = now // DAY
    span = 365 if extended else 30
    rows = [
        {
            "day": r["day"],
            "count": r["count"],
            "hours": len(r.get("hours", [])),
            "partial": r["partial"] or len(r.get("hours", [])) < 24,
        }
        for r in days
        if today - span < r["day"] <= today
    ]
    rows.sort(key=lambda r: r["day"])
    # Match the most recent complete week with complete weeks in the same
    # rolling 13-week season. Never fill absent days with zero.
    full = {r["day"]: r["count"] for r in rows if not r["partial"] and r["day"] < today}
    weeks = []
    for n in range(13):
        block = [full.get(today - 7 * n - j) for j in range(1, 8)]
        weeks.append(None if None in block else sum(block))
    prior = [x for x in weeks[1:] if x is not None]
    return {
        "days": rows,
        "span": span,
        "week": weeks[0],
        "weeks": len(prior),
        "median": median(prior) if len(prior) >= 4 else None,
    }


def episodes(rows, limit):
    """Only integrate consecutive, elevated measurements at most 30 min apart."""
    result = []
    previous = None
    for t, value in rows:
        if value >= limit:
            if previous and 0 < t - previous[0] <= 1800 and previous[1] >= limit:
                result[-1]["end"] = t
            else:
                result.append(
                    {
                        "start": t,
                        "end": t,
                        "bounded": bool(previous and 0 < t - previous[0] <= 1800),
                    }
                )
        previous = (t, value)
    return result


def particles(d, indoor_limit):
    result = {}
    starts = {}
    for k, limit in (("indoor", indoor_limit), ("outdoor", d["threshold"])):
        rows = d["measurements"].get(k, [])
        spans = episodes(rows, limit)
        starts[k] = [r["start"] for r in spans if r["bounded"]]
        result[k] = {
            "n": len(rows),
            "limit": limit,
            "peak": max((v for t, v in rows), default=None),
            "seconds": sum(r["end"] - r["start"] for r in spans),
            "covered": sum(
                b[0] - a[0] for a, b in itertools.pairwise(rows) if 0 < b[0] - a[0] <= 1800
            ),
        }
    paired = []
    for inside in starts["indoor"]:
        before = [t for t in starts["outdoor"] if 0 < inside - t <= 7200]
        if not before:
            continue
        outside = before[-1]
        if any(
            not samples
            or any(
                b[0] - a[0] > 1800 and a[0] < inside and b[0] > outside
                for a, b in itertools.pairwise(samples)
            )
            or samples[0][0] > outside
            or samples[-1][0] < inside - 1800
            for samples in d["measurements"].values()
        ):
            continue
        paired.append({"t": inside, "lag": inside - outside})
        starts["outdoor"] = [t for t in starts["outdoor"] if t > outside]
    result["pairs"] = paired[-24:]
    return result


def explicit_time(value):
    stamp = datetime.fromisoformat(value)
    if stamp.utcoffset() is None:
        raise ValueError
    return int(stamp.timestamp())


def forecast(states, entity, now):
    """Optional user-selected dimensionless FWI series. No pixel-to-value conversion."""
    if not entity:
        return None
    obj = states.get(entity)
    try:
        attrs = obj.attributes
        updated = int(obj.last_updated.timestamp())
        if (
            obj.state in {"unknown", "unavailable"}
            or not 0 <= now - updated < DAY
            or attrs.get("unit_of_measurement") not in (None, "", "FWI", "1")
        ):
            raise ValueError
        rows = {}
        for r in attrs["forecast"][:64]:
            stamp = explicit_time(r["datetime"])
            if now <= stamp < now + 10 * DAY:
                rows[stamp] = number(r["fwi"], 0, 1000)
        if not rows:
            raise ValueError
        return {
            "source": str(
                attrs.get("attribution") or attrs.get("friendly_name") or "Home Assistant"
            )[:110],
            "updated": updated,
            "rows": [[k, rows[k]] for k in sorted(rows)[:10]],
        }
    except TypeError, ValueError, KeyError, AttributeError, OverflowError, OSError:
        return {"rows": []}


def regional_warning(states, entity, now):
    """Bridge HA MeteoAlarm current regional forest-fire CAP warnings only."""
    if not entity:
        return None
    obj = states.get(entity)
    try:
        a = obj.attributes
        if "meteoalarm" not in str(a.get("attribution", "")).lower():
            raise ValueError
        if a.get("restored"):
            raise ValueError
        if any(
            str(a.get(k, "")).strip().lower() in {"cancel", "cancelled", "canceled"}
            for k in ("message_type", "msg_type", "msgType", "messagetype", "status")
        ):
            refs = str(a.get("references", "")).replace(",", " ").split()
            return {"status": "Cancelled", "references": refs[:60]}
        if obj.state == "off":
            return {"status": "No active warning reported"}
        if obj.state != "on":
            raise ValueError
        if str(a["awareness_type"]).split(";")[0].strip() != "8":
            return {"status": "Different warning type"}
        start = explicit_time(a.get("onset") or a["effective"])
        end = explicit_time(a["expires"])
        if not start <= now < end or str(a.get("status", "Actual")).lower() != "actual":
            raise ValueError
        return {
            "status": "Active",
            "identifier": str(a.get("identifier") or "")[:180],
            "headline": str(a.get("headline") or a["event"])[:240],
            "expires": end,
            "start": start,
        }
    except TypeError, KeyError, AttributeError, ValueError, OverflowError, OSError:
        return {"status": "Unavailable or expired"}
