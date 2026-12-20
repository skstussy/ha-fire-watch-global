"""Optional international sources. Separate heat, station readings and agency reports."""

import csv
import json
from datetime import UTC, datetime, timedelta
from io import StringIO
from xml.etree import ElementTree as ET

from .analysis import explicit_time
from .core import DAY, geo, number

CANADA = (
    "https://api.cwfif.nrcan.gc.ca/reported-fire-stats/fire-list?paginate=false&active_only=true"
)
SOUTH_AUSTRALIA = "https://data.eso.sa.gov.au/feeds/prod/cap-au.xml"
INPE = "https://dataserver-coids.inpe.br/queimadas/queimadas/focos/csv/diario/America_Sul/"
STATIONS = "https://api.openaq.org/v3/locations/"


def context_urls(opt, now):
    y, x = opt["location"]["latitude"], opt["location"]["longitude"]
    result = {}
    if opt.get("inpe") and -56 <= y <= 14 and -83 <= x <= -32:
        date = datetime.fromtimestamp(now, UTC) - timedelta(days=1)
        result["INPE"] = INPE + date.strftime("focos_diario_%Y%m%d.csv")
    if opt.get("discover") and opt.get("openaq_key"):
        result["Discovery"] = (
            STATIONS.rstrip("/")
            + f"?coordinates={y:.2f},{x:.2f}&radius={min(25000, int(opt['radius'] * 1000) + 800)}&parameters_id=2&limit=100"
        )
    station = opt.get("openaq_station")
    if station and opt.get("openaq_key") and str(station).isdigit():
        result["Station"] = STATIONS + str(station)
        result["OpenAQ"] = result["Station"] + "/latest"
    return result


def point(code, agency, name, status, when, lon, lat, level):
    if not code or not name or not status:
        raise ValueError
    return {
        "id": agency + ":" + code,
        "agency": agency,
        "name": name[:120],
        "status": status[:80],
        "level": level,
        "date": when,
        "point": [number(lon, -180, 180), number(lat, -90, 90)],
        "out": False,
        "rings": [],
        "expires": None,
    }


def national(raw, now):
    data = json.loads(raw)
    if not isinstance(data, list):
        raise TypeError
    rows = []
    skipped = 0
    for r in data:
        try:
            if r.get("fire_was_prescribed") == 1:
                continue
            stage = r["stage_of_control"]
            if stage not in ("out_of_control", "under_control", "being_held"):
                raise ValueError
            # Offset-free status timestamps have day precision in our display.
            date = datetime.fromisoformat(r["status_date"][:10]).replace(tzinfo=UTC)
            if date.timestamp() > now + DAY:
                raise ValueError
            rows.append(
                point(
                    r["national_fire_id"],
                    "CA",
                    r["agency_code"] + " · " + r["agency_fire_id"],
                    stage.replace("_", " ").capitalize(),
                    int(date.timestamp()),
                    r["longitude"],
                    r["latitude"],
                    "Federal listing",
                )
            )
        except ValueError, KeyError, TypeError, AttributeError:
            skipped += 1
    if skipped and not rows:
        raise ValueError
    return {"rows": rows, "partial": bool(skipped)}


def south(raw, now):
    if b"<!" in raw:
        raise ValueError
    feed = ET.fromstring(raw)
    if feed.tag != "{http://www.w3.org/2005/Atom}feed":
        raise ValueError
    updated = int(datetime.fromisoformat(feed.findtext("{*}updated")).timestamp())
    if not -300 <= now - updated <= 10800:
        raise ValueError
    rows = []
    partial = False
    for alert in feed.findall(".//{*}alert"):
        if (
            alert.findtext("{*}status") != "Actual"
            or alert.findtext("{*}scope") != "Public"
            or alert.findtext("{*}msgType") not in ("Alert", "Update")
        ):
            continue
        for info in alert.findall("{*}info"):
            if info.findtext("{*}event", "").lower() not in (
                "bushfire",
                "bush fire",
                "grass fire",
                "scrub fire",
                "forest fire",
                "vegetation fire",
            ):
                continue
            try:
                values = {
                    p.findtext("{*}valueName"): p.findtext("{*}value")
                    for p in info.findall("{*}parameter")
                }
                uid = alert.findtext("{*}incidents").split()[0]
                if not uid.startswith("F-"):
                    raise ValueError
                lat, lon = info.findtext(".//{*}circle").split()[0].split(",")
                ts = int(datetime.fromisoformat(alert.findtext("{*}sent")).timestamp())
                if ts > now + 300:
                    raise ValueError
                row = point(
                    uid,
                    "SA",
                    values["IncidentName"],
                    values["Status"],
                    ts,
                    lon,
                    lat,
                    values.get("WarningLevel", "Incident"),
                )
                expires = info.findtext("{*}expires")
                if expires:
                    row["expires"] = int(datetime.fromisoformat(expires).timestamp())
                rows.append(row)
            except TypeError, ValueError, AttributeError, IndexError, KeyError:
                partial = True
    if partial and not rows:
        raise ValueError
    return {"rows": rows, "partial": partial, "issued": updated}


def inpe(raw, now):
    reader = csv.DictReader(StringIO(raw.decode("utf-8-sig")), strict=True)
    if not {"lat", "lon", "data_hora_gmt", "satelite"} <= set(reader.fieldnames or []):
        raise ValueError
    result = []
    for row in reader:
        if row["satelite"] != "GOES-19":
            continue
        t = int(datetime.fromisoformat(row["data_hora_gmt"]).replace(tzinfo=UTC).timestamp())
        if t // DAY == now // DAY - 1:
            result.append([t, number(row["lat"], -90, 90), number(row["lon"], -180, 180)])
    if not result:
        raise ValueError("No verified previous-day GOES-19 samples")
    return result


def local_inpe(d, rows):
    loc = d["location"]
    hits = []
    for t, y, x in rows:
        km, deg = geo(loc["latitude"], loc["longitude"], y, x)
        if km <= d["radius"]:
            hits.append({"t": t, "km": round(km, 2), "deg": round(deg), "lat": y, "lon": x})
    return {"count": len(hits), "points": sorted(hits, key=lambda p: -p["t"])[:80]}


def station_report(opt, info, latest, now):
    row = info[0]
    if (
        str(row["id"]) != str(opt["openaq_station"])
        or row.get("isMobile") is not False
        or not row.get("licenses")
    ):
        raise ValueError
    loc = opt["location"]
    coords = row["coordinates"]
    km, _ = geo(
        loc["latitude"],
        loc["longitude"],
        number(coords["latitude"], -90, 90),
        number(coords["longitude"], -180, 180),
    )
    if km > min(100, opt["radius"]):
        raise ValueError
    ids = {
        s["id"]
        for s in row["sensors"]
        if s["parameter"]["name"] == "pm25"
        and s["parameter"]["units"] in ("µg/m³", "μg/m³", "ug/m3")
    }
    t, v = max(
        (
            explicit_time(s["datetime"]["utc"]),
            number(s["value"], 0, 10000),
        )
        for s in latest
        if s["sensorsId"] in ids and s["locationsId"] == row["id"]
    )
    if not 0 <= now - t <= 7200:
        raise ValueError
    date = datetime.fromtimestamp(t, UTC).date().isoformat()
    licenses = [
        s
        for s in row["licenses"]
        if (s.get("dateFrom") or "") <= date <= (s.get("dateTo") or "9999-12-31")
    ]
    if not licenses:
        raise ValueError
    return {
        "t": t,
        "value": v,
        "km": round(km, 1),
        "name": row["name"][:100],
        "provider": row["provider"]["name"][:100],
        "owner": row["owner"]["name"][:100],
        "license": ", ".join(
            s["name"] + " " + str((s.get("attribution") or {}).get("name") or "") for s in licenses
        )[:320],
        "id": row["id"],
    }


def discover(opt, rows, now):
    """Offer nearby fixed PM stations. Latest location timestamp may describe another metric."""
    places = []
    for row in rows[:100]:
        try:
            stamp = explicit_time(row["datetimeLast"]["utc"])
            if (
                row.get("isMobile") is not False
                or not row["licenses"]
                or not 0 <= now - stamp <= 7 * DAY
            ):
                continue
            date = datetime.fromtimestamp(now, UTC).date().isoformat()
            current = [
                lic
                for lic in row["licenses"]
                if (lic.get("dateFrom") or "")[:10]
                <= date
                <= (lic.get("dateTo") or "9999-12-31")[:10]
            ]
            if not current:
                continue
            if not any(
                s["parameter"]["name"] == "pm25"
                and s["parameter"]["units"] in ("µg/m³", "μg/m³", "ug/m3")
                for s in row["sensors"]
            ):
                continue
            coords = row["coordinates"]
            km, _ = geo(
                opt["location"]["latitude"],
                opt["location"]["longitude"],
                number(coords["latitude"], -90, 90),
                number(coords["longitude"], -180, 180),
            )
            if km > min(opt["radius"], 25):
                continue
            places.append(
                {
                    "name": row["name"][:90],
                    "id": int(row["id"]),
                    "km": round(km, 2),
                    "t": stamp,
                    "provider": row["provider"]["name"][:90],
                    "license": ", ".join(l["name"] for l in current)[:125],
                }
            )
        except ValueError, KeyError, TypeError, AttributeError, IndexError, OverflowError, OSError:
            continue
    return sorted(places, key=lambda x: x["km"])[:10]
