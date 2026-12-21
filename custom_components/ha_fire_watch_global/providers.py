"""Installation-wide request sharing with per-resource backoff."""

import asyncio
import json
from dataclasses import dataclass, field
from email.utils import parsedate_to_datetime
from time import monotonic, time
from urllib.parse import urlencode

from .core import FIELDS, SAT, forecast, nearby, parse_csv
from .evidence import catalogue, wa
from .intelligence import world_cells
from .international import STATIONS, inpe, national, south
from .monitoring import path_hours
from .regional import parse_hms, parse_incidents
from .watchdesk import warnings


def urls(area, opt):
    base = "https://firms.modaps.eosdis.nasa.gov/data/active_fire/"
    result = {s: f"{base}{path}_{area}_24h.csv" for s, path in SAT.items()}
    if opt["models"]:
        loc = opt["location"]
        for key, origin in (
            ("Weather", "https://api.open-meteo.com/v1/forecast"),
            ("Air", "https://air-quality-api.open-meteo.com/v1/air-quality"),
        ):
            args = {
                "latitude": round(loc["latitude"], 2),
                "longitude": round(loc["longitude"], 2),
                "hourly": ",".join(FIELDS[key]),
                "forecast_days": 4,
                "timeformat": "unixtime",
                "timezone": "GMT",
            }
            if key == "Weather":
                args["wind_speed_unit"] = "kmh"
            else:
                args["domains"] = "cams_global"
                if opt.get("aerosols"):
                    args["hourly"] += ",dust,aerosol_optical_depth"
            result[key] = origin + "?" + urlencode(args)
    return result


def extended(data, key, now, count):
    rows = forecast(data, key, now, 24)
    start = now // 3600 * 3600
    for n in range(24, count):
        try:
            rows.extend(forecast(data, key, start + n * 3600, 1))
        except IndexError, ValueError, TypeError, KeyError:
            continue
    return rows


def retry(header, now):
    try:
        return max(0, int(header))
    except ValueError, TypeError:
        try:
            return max(0, int(parsedate_to_datetime(header).timestamp() - now))
        except ValueError, TypeError, OverflowError, AttributeError:
            return 0


@dataclass
class Resource:
    lock: asyncio.Lock = field(default_factory=asyncio.Lock)
    value: object = None
    at: int = 0
    stamp: int = 0
    due: int = 0
    failures: int = 0
    retries: int = 0
    calls: int = 0
    hits: int = 0
    latency: int = 0
    cells: object = None
    error: str = ""


class Client:
    def __init__(self, hass, session):
        self.hass = hass
        self.session = session
        self.cache = {}
        self.slots = asyncio.Semaphore(3)

    async def read(self, url, key, now, api_key=None):
        if api_key and (
            not url.startswith(STATIONS.rstrip("/") + "?" if key == "Discovery" else STATIONS)
            or key not in ("Station", "OpenAQ", "Discovery")
        ):
            raise ValueError
        async with (
            self.slots,
            asyncio.timeout(55),
            self.session.get(
                url,
                allow_redirects=False,
                **(
                    {
                        "headers": {
                            "User-Agent": "FireWatchGlobal (https://github.com/skstussy/ha-fire-watch-global)"
                        }
                    }
                    if key == "NWS"
                    else {"headers": {"X-API-Key": api_key}}
                    if api_key
                    else {}
                ),
            ) as r,
        ):
            if r.status != 200:
                return None, 0, f"HTTP {r.status}", retry(r.headers.get("Retry-After"), now)
            raw = bytearray()
            async for block in r.content.iter_chunked(65536):
                raw.extend(block)
                if len(raw) > (32 * 1024 * 1024 if key not in FIELDS else 512 * 1024):
                    raise ValueError
            if key in SAT:
                stamp = int(parsedate_to_datetime(r.headers["Last-Modified"]).timestamp())
                if stamp > now + 300 or now - stamp > 10800:
                    return None, 0, "Feed delayed", 0
                parsed = await self.hass.async_add_executor_job(parse_csv, raw, key)
                if any(row[0] > now + 300 for row in parsed):
                    raise ValueError
                return parsed, stamp, "", 0
            if key in ("Station", "OpenAQ", "Discovery"):
                data = json.loads(raw)["results"]
                if not isinstance(data, list):
                    raise ValueError
                return data, now, "", 0
            if key in ("CA", "SA", "INPE"):
                decoder = {"CA": national, "SA": south, "INPE": inpe}[key]
                value = await self.hass.async_add_executor_job(decoder, raw, now)
                stamp = value["issued"] if key == "SA" else now
                return value, stamp, "", 0
            if key in ("EONET", "WA"):
                parsed = await self.hass.async_add_executor_job(
                    wa if key == "WA" else catalogue, raw, now
                )
                return parsed, now, "", 0
            if key == "NWS":
                return warnings(json.loads(raw), now), now, "", 0
            if key.startswith("Route"):
                return path_hours(json.loads(raw), now), now, "", 0
            if key == "NOAA":
                return await self.hass.async_add_executor_job(parse_hms, raw), now, "", 0
            if key not in FIELDS:
                return await self.hass.async_add_executor_job(parse_incidents, raw, key), now, "", 0
            data = json.loads(raw)
            hours = data["hourly"]["time"]
            count = min(51, len(hours) - hours.index(now // 3600 * 3600))
            if count < 24:
                raise ValueError
            rows = extended(data, key, now, count)
            if key == "Air":
                for row in rows:
                    i = hours.index(row["t"])
                    for metric in ("dust", "aerosol_optical_depth"):
                        vals = data["hourly"].get(metric)
                        if (
                            isinstance(vals, list)
                            and i < len(vals)
                            and type(vals[i]) in (int, float)
                            and 0 <= vals[i] < 1e6
                        ):
                            row[metric] = vals[i]
            return rows, now, "", 0

    async def fetch(self, key, url, opt):
        now = int(time())
        self.cache = {
            k: v for k, v in self.cache.items() if v.lock.locked() or v.due + 10800 >= now
        }
        from hashlib import sha256

        api_key = opt.get("openaq_key") if key in ("Station", "OpenAQ", "Discovery") else None
        cache_key = (url, sha256(api_key.encode()).digest()) if api_key else url
        slot = self.cache.setdefault(cache_key, Resource())
        interval = opt["interval"] * 60
        async with slot.lock:
            now = int(time())
            if now >= slot.due:
                start = monotonic()
                if slot.error:
                    slot.retries += 1
                slot.calls += 1
                try:
                    value, stamp, error, delay = (
                        await self.read(url, key, now, api_key)
                        if api_key
                        else await self.read(url, key, now)
                    )
                except ValueError, KeyError, TypeError, IndexError, AttributeError:
                    value, stamp, error, delay = None, 0, "Schema or timestamp rejected", 0
                except Exception:  # noqa: BLE001 - isolate provider failures and never log URLs
                    value, stamp, error, delay = None, 0, "Request or validation failed", 0
                slot.latency = round(1000 * (monotonic() - start))
                slot.error = error
                if error:
                    slot.failures += 1
                    slot.due = now + max(
                        3600, delay, min(86400, 3600 * 2 ** min(5, slot.failures - 1))
                    )
                else:
                    slot.cells = None
                    slot.value = value
                    slot.at = now
                    slot.stamp = stamp
                    slot.due = now + (
                        86400 if key == "Discovery" else 7200 if key == "CA" else 3600
                    )
                    if key == "INPE":
                        # Prior-day file is completed around midday UTC. Fetch again then.
                        start = now // 86400 * 86400
                        slot.due = max(
                            now + 3600, start + 46800 if now - start < 46800 else start + 86400
                        )
                    slot.failures = 0
            else:
                slot.hits += 1
            if opt.get("aggregate") and slot.cells is None:
                slot.cells = await self.hass.async_add_executor_job(
                    world_cells, slot.value or [], now
                )
            if key == "CA":
                interval = max(interval, 7200)
            meta = {
                "requests": slot.calls,
                "retries": slot.retries,
                "hits": slot.hits,
                "ms": slot.latency,
                "failures": slot.failures,
                "retry": slot.due if slot.error else 0,
                "at": slot.at,
                "stamp": slot.stamp,
                "interval": interval,
                "due": max(slot.due, now + interval),
                "error": slot.error,
            }
            if key == "Discovery":
                meta["context_until"] = slot.at + 86400
            if key == "INPE":
                meta["context_until"] = min(slot.at // 86400 * 86400 + 86400, slot.due + interval)
            if opt.get("aggregate"):
                return meta, slot.cells
            value = slot.value
        if key in SAT:
            loc = opt["location"]
            value = await self.hass.async_add_executor_job(
                nearby, value or [], key, loc["latitude"], loc["longitude"], opt["radius"], now
            )
        return meta, value
