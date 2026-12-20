"""Optional public incident feeds. Agency reports and satellite pixels remain separate."""

import json
import math
import re
from datetime import UTC, datetime
from urllib.parse import urlencode
from xml.etree import ElementTree as ET
from zoneinfo import ZoneInfo

from .core import DAY, available, geo, number
from .evidence import CAP, EONET
from .international import CANADA, SOUTH_AUSTRALIA, context_urls
from .watchdesk import perimeter, timeline

REGIONS = {
    "CA": ("CA", 41, -142, 84, -52),
    "SA": ("AU", -39, 129, -25, 141),
    "QLD": ("AU", -29.2, 137.9, -9, 154),
    "NSW": ("AU", -38, 140, -27, 154),
    "BC": ("CA", 48, -140, 61, -114),
    "US": ("US", 17, -180, 73, -65),
}
NIFC = "https://services3.arcgis.com/T4QMspbfLg3qTGWY/arcgis/rest/services/WFIGS_"
BC = "https://openmaps.gov.bc.ca/geo/pub/wfs"
HMS = "https://www.ospo.noaa.gov/pub/Land/HMS/Smoke_Polygons/KML/"


def routes(opt, now):
    loc = opt["location"]
    y, x = loc["latitude"], loc["longitude"]
    r = opt["radius"] / 110
    dx = r / max(0.15, math.cos(math.radians(abs(y) + r)))
    country = opt.get("country", "XX")
    box = ",".join(
        map(
            str,
            [
                max(-180, math.floor(x - dx)),
                max(-90, math.floor(y - r)),
                min(180, math.ceil(x + dx)),
                min(90, math.ceil(y + r)),
            ],
        )
    )
    result = context_urls(opt, now)
    if opt.get("authorities"):
        for key, (code, s, w, n, e) in REGIONS.items():
            if country != code and not (opt.get("cross_border") and code in ("CA", "US")):
                continue
            if y + r < s or y - r > n or x + dx < w or x - dx > e:
                continue
            if key == "CA":
                if opt.get("national"):
                    result[key] = CANADA
            elif key == "SA":
                if opt.get("south_au"):
                    result[key] = SOUTH_AUSTRALIA
            elif key == "QLD":
                result[key] = (
                    "https://publiccontent-gis-psba-qld-gov-au.s3.amazonaws.com/content/Feeds/BushfireCurrentIncidents/bushfireAlert.json"
                )
            elif key == "NSW":
                result[key] = "https://www.rfs.nsw.gov.au/feeds/majorIncidents.json"
            elif key == "BC":
                for kind, name in [("PNTS", "BC"), ("POLYS", "BC boundary")]:
                    result[name] = (
                        BC
                        + "?"
                        + urlencode(
                            {
                                "service": "WFS",
                                "version": "2.0.0",
                                "request": "GetFeature",
                                "typeNames": "pub:WHSE_LAND_AND_NATURAL_RESOURCE.PROT_CURRENT_FIRE_"
                                + kind
                                + "_SP",
                                "outputFormat": "application/json",
                                "srsName": "EPSG:4326",
                                "bbox": box + ",EPSG:4326",
                                "count": 2000,
                            }
                        )
                    )
            else:
                for kind, name in [
                    ("Incident_Locations", "US"),
                    ("Interagency_Perimeters", "US boundary"),
                ]:
                    result[name] = (
                        NIFC
                        + kind
                        + "_Current/FeatureServer/0/query?"
                        + urlencode(
                            {
                                "where": "1=1"
                                if name.endswith("boundary")
                                else "IncidentTypeCategory='WF'",
                                "geometry": box,
                                "geometryType": "esriGeometryEnvelope",
                                "inSR": 4326,
                                "spatialRel": "esriSpatialRelIntersects",
                                "outFields": "poly_IRWINID,poly_DateCurrent"
                                if name.endswith("boundary")
                                else "IrwinID,IncidentName,ModifiedOnDateTime_dt,FireOutDateTime,PercentContained,IncidentTypeCategory",
                                "outSR": 4326,
                                "f": "geojson",
                                "maxAllowableOffset": 0.001,
                            }
                        )
                    )
    if opt.get("eonet"):
        result["EONET"] = EONET
    if opt.get("wa") and country == "AU" and -36 - r <= y <= -13 + r and 112 - dx <= x <= 130 + dx:
        result["WA"] = CAP
    if opt.get("nws") and country == "US":
        result["NWS"] = f"https://api.weather.gov/alerts/active?point={y:.2f},{x:.2f}"
    if opt.get("hms") and -180 <= x <= -50 and 10 <= y <= 80:
        result["NOAA"] = hms_url(now)
    return result


def hms_url(now):
    return HMS + datetime.fromtimestamp(now, UTC).strftime("%Y/%m/hms_smoke%Y%m%d.kml")


def coordinates(point):
    return [number(point[0], -180, 180), number(point[1], -90, 90)]


def shapes(g):
    if not g:
        return [], []
    kind = g.get("type")
    coords = g.get("coordinates")
    if kind == "Point":
        return coordinates(coords), []
    if kind == "GeometryCollection":
        center = []
        rings = []
        for element in g.get("geometries", []):
            p, lines = shapes(element)
            center = center or p
            rings += lines
        return center, rings
    polys = [coords] if kind == "Polygon" else coords if kind == "MultiPolygon" else []
    return [], [[coordinates(p) for p in poly[0]] for poly in polys if poly and len(poly[0]) >= 3]


def text(value):
    return " ".join(str(value or "").split())[:120]


def stamp(value):
    if isinstance(value, (float, int)):
        return int(value / 1000)
    if not value:
        return None
    dt = datetime.fromisoformat(
        str(value).removesuffix("Z") if len(str(value)) == 11 else str(value)
    )
    return int((dt if dt.tzinfo else dt.replace(tzinfo=UTC)).timestamp())


def geometry(lat, lon, rings):
    """Compute distances before applying the frontend geometry budget."""
    ranked = sorted(
        (km, i) for i, ring in enumerate(rings) if (km := perimeter(lat, lon, [ring])) is not None
    )
    drawn = []
    for _, i in ranked[:24]:
        ring = rings[i]
        drawn.append(ring[:: max(1, math.ceil(len(ring) / 160))])
    return ranked[0][0] if ranked else None, drawn, len(ranked) > 24


def parse_incidents(raw, key):
    data = json.loads(raw)
    if data.get("type") != "FeatureCollection" or not isinstance(data.get("features"), list):
        raise ValueError("schema")
    reports = []
    boundary = key.endswith("boundary")
    partial = bool(
        data.get("exceededTransferLimit")
        or (data.get("properties") or {}).get("exceededTransferLimit")
        or len(data["features"]) >= 2000
    )
    dropped = 0
    for f in data["features"]:
        try:
            a = f["properties"]
            p, lines = shapes(f.get("geometry"))
            closed = False
            level = ""
            expires = None
            if key == "QLD":
                if (
                    not p
                    or a.get("GroupedType") != "FIRE VEGETATION"
                    or a.get("EventType") != "Fire"
                    or a.get("WarningLevel") != "Information"
                    or re.search(
                        "planned|permit|hazard reduction|prescribed",
                        str(a.get("WarningTitle")),
                        re.IGNORECASE,
                    )
                ):
                    continue
                code = text(a["UniqueID"])
                name = text(a["WarningTitle"])
                status = "Vegetation fire report"
                level = "Information"
                updated = int(datetime.fromisoformat(a["ItemDateTimeLocal_ISO"]).timestamp())
                expires = int(datetime.fromisoformat(a["ItemExpiryDateTimeLocal_ISO"]).timestamp())
            elif key == "NSW":
                parts = {
                    k.strip().upper(): v.strip()
                    for k, v in (
                        line.split(":", 1)
                        for line in re.split(r"<br\s*/?>", a["description"])
                        if ":" in line
                    )
                }
                if parts.get("FIRE", "").lower() != "yes" or parts.get("TYPE", "").lower() not in (
                    "bush fire",
                    "grass fire",
                    "forest fire",
                    "vegetation fire",
                ):
                    continue
                code = text(a["guid"]).rstrip("/").split("/")[-1]
                name = text(a["title"])
                status = text(parts["STATUS"])
                level = text(a["category"])
                updated = int(
                    datetime.strptime(parts["UPDATED"], "%d %b %Y %H:%M")
                    .replace(tzinfo=ZoneInfo("Australia/Sydney"))
                    .timestamp()
                )
                closed = status.lower() in ("extinguished", "out")
            elif key.startswith("BC"):
                code = f"{a['FIRE_YEAR']}-{a['FIRE_NUMBER']}"
                name = text(a.get("INCIDENT_NAME") or a.get("GEOGRAPHIC_DESCRIPTION") or code)
                status = text(a["FIRE_STATUS"])
                closed = status.lower() == "out" or bool(a.get("FIRE_OUT_DATE"))
                updated = stamp(
                    a.get("TRACK_DATE")
                    if boundary
                    else a.get("FIRE_OUT_DATE") or a.get("IGNITION_DATE")
                )
            else:
                code = text(a.get("poly_IRWINID" if boundary else "IrwinID")).lower()
                if not boundary and a["IncidentTypeCategory"] != "WF":
                    continue
                name = text(a.get("IncidentName") or code)
                updated = stamp(
                    a.get("poly_DateCurrent") if boundary else a.get("ModifiedOnDateTime_dt")
                )
                closed = bool(a.get("FireOutDateTime"))
                status = "Out" if closed else "Reported"
                if a.get("PercentContained") is not None:
                    level = f"{number(a['PercentContained'], 0, 100):g}% contained"
            if not code or (not p and not boundary):
                raise ValueError
            reports.append(
                {
                    "id": key.split()[0] + ":" + code,
                    "agency": key.split()[0],
                    "name": name,
                    "point": p,
                    "rings": lines,
                    "status": status,
                    "out": closed,
                    "level": level,
                    "date": updated,
                    "expires": expires,
                }
            )
        except ValueError, TypeError, KeyError, IndexError, OverflowError:
            dropped += 1
    if dropped and dropped == len(data["features"]):
        raise ValueError("invalid records")
    return {"rows": reports, "partial": partial or bool(dropped)}


def parse_hms(raw):
    if b"<!" in raw.replace(b"<![CDATA[", b""):
        raise ValueError("unsupported markup")
    root = ET.fromstring(raw)
    if root.tag.split("}")[-1] != "kml":
        raise ValueError
    plumes = []
    for node in root.findall(".//{*}Placemark"):
        info = node.findtext("{*}description", "")
        end = re.search(r"End Time:\s*(\d{7} \d{4})", info)
        kind = re.search(r"Density:\s*(Light|Medium|Heavy)", info)
        if not end or not kind:
            continue
        t = int(datetime.strptime(end[1], "%Y%j %H%M").replace(tzinfo=UTC).timestamp())
        for ring in node.findall(".//{*}outerBoundaryIs//{*}coordinates"):
            pts = [coordinates(token.split(",")) for token in (ring.text or "").split()]
            if len(pts) > 2:
                plumes.append(
                    {"t": t, "density": kind[1], "ring": pts[:: max(1, math.ceil(len(pts) / 200))]}
                )
    if not plumes:
        raise ValueError("no analysis")
    return plumes


def regional(data, previous, payload, now):
    """Never promote a nearby pixel or disappearance into an official status."""
    lat, lon = data["location"]["latitude"], data["location"]["longitude"]
    seen = set()
    # Persist minimal status separately from the bounded map list.
    ledger = {
        uid: rec for uid, rec in data.get("ledger", {}).items() if 0 <= now - rec["seen"] <= 7 * DAY
    }
    reports = {}
    bounds = {}
    boundary_rows = {}
    data["edge_feeds"] = [key for key, value in payload.items() if not value.get("partial")]
    signals = set()
    active = {k for k in REGIONS if k in payload}
    versions = {k: v for k, v in data.get("versions", {}).items() if 0 <= now - v[1] <= 7 * DAY}
    data["versions"] = versions
    for agency, item in payload.items():
        if agency.endswith("boundary"):
            for poly in item["rows"]:
                uid = poly["id"]
                stamp = poly.get("date") or 0
                last = versions.get(uid, [0])[0]
                if stamp < last or stamp > now:
                    if uid not in boundary_rows:
                        data["edge_feeds"] = [k for k in data["edge_feeds"] if k != agency]
                    continue
                if stamp > last:
                    bounds[uid] = []
                versions[uid] = [stamp, now]
                boundary_rows[uid] = (agency, poly)
                bounds.setdefault(poly["id"], []).extend(poly["rings"])
    clipped = False
    data["outside_ids"] = []
    for agency in active:
        for item in sorted(payload[agency]["rows"], key=lambda r: r.get("date") or 0, reverse=True):
            x, y = item["point"]
            km, deg = geo(lat, lon, y, x)
            uid = item["id"]
            if item.get("expires") and not item["date"] <= now < item["expires"]:
                continue
            edge, rings, partial = geometry(lat, lon, item["rings"] or bounds.get(uid, []))
            tracked = uid in previous or uid in ledger or uid in data.get("watch", {})
            if (
                km > data["radius"]
                and (edge is None or edge > data["radius"])
                and not (tracked and item["out"])
            ):
                old = previous.get(uid) or ledger.get(uid)
                # Explicit, complete point updates can establish departure. An
                # absent feature, missing boundary or older revision cannot.
                if (
                    tracked
                    and not payload[agency].get("partial")
                    and not partial
                    and (item.get("date") or 0) >= ((old or {}).get("date") or 0)
                ):
                    data["outside_ids"].append([uid, agency, edge is not None])
                continue
            clipped |= partial
            if (
                item["out"]
                and uid not in previous
                and uid not in ledger
                and uid not in data.get("watch", {})
                and (not item["date"] or now - item["date"] > 7 * DAY)
            ):
                continue
            old = previous.get(uid) or ledger.get(uid)
            if uid in seen:
                continue
            if old and old.get("date") and (item.get("date") or 0) < old["date"]:
                if uid in previous:
                    reports[uid] = {**previous[uid], "missing": True, "rings": [], "edge": None}
                continue
            prior = old and old["status"]
            reports[uid] = {
                **item,
                "agency": agency,
                "date": item.get("date"),
                "km": round(km, 2),
                "deg": round(deg),
                "seen": now,
                "missing": False,
                "rings": rings,
                "edge": edge,
                "published": (item.get("date") if item["rings"] else versions.get(uid, [None])[0])
                if rings
                else None,
                "boundary": agency + " boundary" if rings and not item["rings"] else None,
                "history": timeline(old, item["status"], item["level"], now),
                "prior": prior if prior and prior != item["status"] else (old or {}).get("prior"),
            }
            if old and not old["out"] and item["out"]:
                signals.add("resolved")
            elif old and (old["status"], old["level"]) != (item["status"], item["level"]):
                signals.add("revised")
            elif not old and agency in data.get("baselines", []) and not item["out"]:
                signals.add("official")
            ledger[uid] = {
                k: reports[uid][k] for k in ("seen", "status", "out", "level", "history", "date")
            }
            seen.add(uid)
    for uid, old in previous.items():
        if uid not in seen and now - old["seen"] <= 7 * DAY:
            reports[uid] = {**old, "missing": True, "edge": None, "rings": []}
    data["baselines"] = sorted(set(data.get("baselines", [])) | active)
    ordered = sorted(
        reports.values(),
        key=lambda r: (
            r["missing"],
            r["out"],
            min(r["km"], r["edge"]) if r.get("edge") is not None else r["km"],
        ),
    )
    data["reports_limited"] = (
        clipped or len(ordered) > 100 or any(x.get("partial") for x in payload.values())
    )
    data["ledger"] = ledger
    # Evaluate proximity before applying the presentation limit.
    data["edges"] = [
        {
            "id": r["id"],
            "edge": r["edge"],
            "feed": r.get("boundary") or r["agency"],
            "expires": r.get("expires"),
        }
        for r in ordered
        if not r["out"] and not r["missing"] and r.get("edge") is not None
    ]
    data["unlinked"] = []
    for uid, (feed, poly) in boundary_rows.items():
        if uid in seen or poly.get("out") or ledger.get(uid, {}).get("out"):
            continue
        edge, rings, partial = geometry(lat, lon, bounds[uid])
        if edge is None or edge > data["radius"]:
            continue
        data["reports_limited"] |= partial
        entry = {"id": uid, "edge": edge, "feed": feed}
        data["edges"].append(entry)
        data["unlinked"].append({**entry, "published": poly.get("date"), "rings": rings})
    data["zone_rows"] = ordered
    watched = data.get("watch", {})
    data["reports"] = sorted(ordered, key=lambda r: r["id"] not in watched)[:100]
    return signals


def associate(data, now):
    for r in data.get("reports", []):
        r["matches"] = []
        r["match_until"] = {}
        if r["missing"] or r["out"] or now - r["seen"] > 10800:
            continue
        x, y = r["point"]
        r["matches"] = list(
            dict.fromkeys(
                p["group"]
                for p in data["points"]
                if p.get("group")
                and 0 <= now - p["t"] <= DAY
                and available(data["health"].get(p["source"]), now)
                and geo(y, x, p["lat"], p["lon"])[0] <= 5
            )
        )[:12]
        for p in data["points"]:
            group = p.get("group")
            if (
                group in r["matches"]
                and 0 <= now - p["t"] < DAY
                and available(data["health"].get(p["source"]), now)
                and geo(y, x, p["lat"], p["lon"])[0] <= 5
            ):
                r["match_until"][group] = max(r["match_until"].get(group, 0), p["t"] + DAY)
