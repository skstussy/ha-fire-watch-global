"""One place per entry. Store observations and alert watermarks locally."""

import asyncio
import logging
from datetime import datetime
from time import time, time_ns
from zoneinfo import ZoneInfo

from . import briefing, lens, pulse
from .alerts import decision, deliver, previews, record, trace
from .analysis import calendar, forecast, particles, regional_warning
from .command import candidates, still_current, transitions, zones
from .core import DAY, LIMIT, SAT, available, evaluate, notice, region
from .evidence import archive_edges, extra_events, inside, locate, review
from .field import advance, validate_field
from .focus import monitor
from .insight import inspect_place, reference
from .intelligence import MESSAGES, changes, outlook, tracks, weather_log
from .international import discover, local_inpe, station_report
from .investigation import filter_heat, refresh
from .journey import briefs, summarise, validate
from .monitoring import context, indoor_log, profile, route_view, snapshot, windows
from .providers import urls
from .readiness import assess
from .regional import REGIONS, associate, hms_url, regional, routes
from .review import analyse
from .watchdesk import comparisons, events

_LOGGER = logging.getLogger(__name__)


class Watch:
    def __init__(self, hass, client, store, opt):
        self.hass, self.client, self.store, self.opt = hass, client, store, opt
        loc = opt["location"]
        self.area = region(loc["latitude"], loc["longitude"], opt["radius"])
        self.sources = urls(self.area, opt)
        self.identity = [loc["latitude"], loc["longitude"], opt["radius"]]
        self.data = {
            "location": loc,
            "radius": opt["radius"],
            "zone": opt["zone"],
            "region": self.area,
            "points": [],
            "health": {},
            "Weather": [],
            "Air": [],
            "models": opt["models"],
            "limited": False,
            "alarms": opt.get("alarms", []),
            "indoor": opt.get("indoor"),
            "delivery": "Off"
            if not opt.get("phones") or opt.get("mode") == "monitor"
            else "Opted in",
        }
        self.revision = time_ns() // 1000
        self.pending = set()
        self.deferred = []
        self.days = []
        self.retention = int(opt.get("retention", 7))
        self.data.update(
            retention=self.retention,
            interval=int(opt.get("interval", 60)) * 60,
            watch={},
            zones=zones(opt),
            labels={},
            screens=[],
            control_screens=[],
            extended=bool(opt.get("year")),
            decisions=[],
            policy={
                "cooldown": opt.get("cooldown", 60),
                "limit": opt["alert_radius"],
                "intelligent": bool(opt.get("intelligent")),
                "quiet": [opt["quiet_start"], opt["quiet_end"]],
            },
            failures={},
            measurements={},
            predictions=[],
            lifecycles={},
            book={},
            masks={},
            room_samples={},
            milestones=[],
            route_log=[],
            health_log={},
            feed_streak={},
            device_health={},
            simulation=previews(opt),
            targets=list(opt.get("phones", [])),
            paused=0,
            frames=[],
            wa=[],
            catalogue=[],
            outdoor=opt.get("outdoor"),
            remind=opt.get("remind", 0),
            batteries=opt.get("batteries", []),
            muted=opt.get("muted", []),
            profile={
                "phones": len(opt.get("phones", [])),
                "quiet": [opt["quiet_start"], opt["quiet_end"]],
                "escalate": bool(opt.get("escalation")),
                "agency": bool(opt.get("agency_alerts")),
            },
            reports=[],
            baselines=[],
            plumes=[],
            journal=[],
            indoor_log=[],
            room=[],
            summary={},
            authorities=opt.get("authorities", False),
            hms=opt.get("hms", False),
            multipoint=opt.get("multipoint", False),
            alarm_notify=opt.get("alarm_notify", False),
        )
        self.number_devices({})
        self.dispatch = None
        self.window = None
        self.data.update(
            archive=[],
            history_health=[],
            outlook=[],
            world={},
            country=opt.get("country", ""),
            threshold=opt.get("particles", 35),
            wind_min=opt.get("wind_min", 5),
            angle=opt.get("angle", 30),
        )
        self.zone = None
        self.state = {}
        self.readers20 = {}
        self.lock = asyncio.Lock()
        self.next = 0
        self.listeners = set()
        self.values = evaluate(self.data, int(time()))

    def number_devices(self, known):
        self.data["simulation"] = previews(self.opt)
        self.device_numbers = dict(known)
        for phone in self.opt.get("phones", []):
            self.device_numbers.setdefault(phone, max(self.device_numbers.values(), default=0) + 1)
        for row, phone in zip(
            self.data["simulation"], dict.fromkeys(self.opt.get("phones", [])), strict=True
        ):
            row["history_number"] = self.device_numbers[phone]

    async def restore(self):
        self.zone = await self.hass.async_add_executor_job(ZoneInfo, self.opt["zone"])
        old = await self.store.async_load() or {}
        if not isinstance(old, dict):
            raise TypeError("Unexpected Fire Watch storage format")
        if old.get("identity") == self.identity:
            if (
                not isinstance(old.get("state"), dict)
                or not isinstance(old.get("points"), list)
                or not isinstance(old.get("watch", {}), dict)
                or not isinstance(old.get("frames", []), list)
                or not isinstance(old.get("paused", 0), (int, float))
            ):
                raise TypeError("Invalid place history")
            validate_history(old)
            if old.get("history_schema", 1) not in (1, 2):
                raise ValueError("Unknown evidence format")
            readers = old.get("readers20")
            if isinstance(readers, dict):
                self.readers20 = {
                    u: [x for x in v[-12800:] if isinstance(x, str) and len(x) <= 128]
                    for u, v in readers.items()
                    if isinstance(v, list)
                }
            self.data["repaired_history"] = briefing.repair_history(
                old.get("book", {}).get("review17", {})
            )
            self.data.update(
                points=old["points"], limited=old["limited"], archive=old.get("archive", [])
            )
            self.data["history_health"] = old.get("history_health", [])
            self.state = old["state"]
            self.number_devices(old.get("device_numbers", {}))
            self.data["room_samples"] = {
                key: old.get("room_samples", {}).get(key, [])
                for key in self.opt.get("rooms", [])[:8]
            }
            if old.get("country") == self.data["country"]:
                self.data["lifecycles"] = old.get("lifecycles", {})
            self.data.update(book=old.get("book", {}), masks=old.get("masks", {}))
            prior_sources = old.get("journey_sources")
            sources = self.journey_sources()
            if prior_sources != sources:
                review17 = self.data["book"].get("review17", {})
                briefing.remap(review17.get("insights", {}), prior_sources, sources)
                if not isinstance(prior_sources, list) or any(
                    prior_sources[i : i + 1] != sources[i : i + 1] for i in (0, 1, 4, 9)
                ):
                    for key in ("pending", "frozen", "checks", "log"):
                        review17.pop(key, None)
                if not isinstance(prior_sources, list) or prior_sources[5:6] != sources[5:6]:
                    review17.pop("speed", None)
                for i in range(4):
                    if (
                        not isinstance(prior_sources, list)
                        or prior_sources[10 + i : 11 + i] != sources[10 + i : 11 + i]
                        or prior_sources[14 + i : 15 + i] != sources[14 + i : 15 + i]
                    ):
                        review17.get("meters", {}).pop(str(i + 1), None)
                memory = self.data["book"].get("lens", {})
                if not isinstance(prior_sources, list) or prior_sources[:5] != sources[:5]:
                    memory.pop("service_rooms", None)
                    if not isinstance(prior_sources, list) or prior_sources[1:2] != sources[1:2]:
                        memory.pop("density", None)
                        memory.pop("density_at", None)
                    for name in ["baseline", "lags"]:
                        memory.pop(name, None)
                if not isinstance(prior_sources, list) or prior_sources[5:6] != sources[5:6]:
                    memory.pop("service", None)
                    memory.pop("service_rooms", None)
            if prior_sources != sources:
                if isinstance(prior_sources, list) and prior_sources[:10] == sources[:10]:
                    log = self.data["book"].get("journey", {})
                    for i in range(4):
                        if any(
                            prior_sources[k : k + 1] != sources[k : k + 1] for k in (10 + i, 14 + i)
                        ):
                            for pair in list(log.get("pairs", {})):
                                if str(i + 1) in pair.split("-"):
                                    del log["pairs"][pair]
                else:
                    self.data["book"].pop("journey", None)
            field = self.data["book"].get("field", {})
            if old.get("journey_sources") != sources:
                previous = prior_sources if isinstance(prior_sources, list) else []
                for i in range(4):
                    slot = str(i + 1)
                    changed = previous[10 + i : 11 + i] != sources[10 + i : 11 + i]
                    if changed:
                        field["samples"] = {
                            k: v
                            for k, v in field.get("samples", {}).items()
                            if not k.startswith(slot + ".")
                        }
                    if changed or previous[14 + i : 15 + i] != sources[14 + i : 15 + i]:
                        field["disputes"] = [
                            r for r in field.get("disputes", []) if slot not in r[1].split("-")
                        ]
                if not isinstance(prior_sources, list) or sources[:5] != prior_sources[:5]:
                    for section in ("days", "tick", "context"):
                        field.pop(section, None)
            if self.opt.get("outdoor") != old.get("outdoor"):
                for key in ("scores", "graded_models", "graded_sample", "graded"):
                    self.data["book"].pop(key, None)
            self.data["milestones"] = old.get("milestones", [])[:80]
            self.data["health_log"] = old.get("health_log", {})
            self.data["feed_streak"] = old.get("feed_streak", {})
            self.data["device_health"] = old.get("device_health", {})
            self.data.update(labels=old.get("labels", {}), failures=old.get("failures", {}))
            cfg = [
                self.data["zones"],
                self.opt.get("edge_threshold"),
                self.opt.get("outdoor"),
                self.opt.get("indoor"),
                self.opt.get("particles"),
                self.data["country"],
            ]
            if cfg == old.get("command_settings"):
                self.data["screens"] = old.get("screens", [])
            else:
                self.state.pop("intelligence", None)
                self.state.pop("readiness", None)
                self.state.pop("focus", None)
            if (
                old.get("routing_limits") == [z["limit"] for z in self.data["zones"]]
                and old.get("country") == self.data["country"]
            ):
                self.data["route_log"] = old.get("route_log", [])[-200:]
            if old.get("brief_settings") != self.brief_settings():
                self.state.pop("readiness", None)
                self.state.pop("focus", None)
            if "focus" not in self.state or old.get("analysis_options") != [
                self.opt.get(k) for k in ("rise_delta", "hold_minutes")
            ]:
                self.state.pop("insights", None)
                self.data["book"].pop("active", None)
            if old.get("profile_sources") != [
                self.opt.get(k) for k in ("zone", "indoor", "outdoor", "rooms")
            ]:
                self.data["book"].pop("profiles", None)
                self.data["book"].pop("cadence", None)
                self.data["book"].pop("fan_samples", None)
                self.data["book"].pop("ventilation", None)
                self.state.pop("analysis12", None)
            if old.get("purifiers") != self.opt.get("purifiers"):
                self.data["book"].pop("ventilation", None)
            if "insights" not in self.state:
                self.state.pop("analysis12", None)
            self.data["predictions"] = old.get("predictions", [])
            for key in ("outdoor", "indoor"):
                if self.opt.get(key) and old.get(key) == self.opt[key]:
                    self.data["measurements"][key] = old.get("measurements", {}).get(key, [])
            if self.opt.get("outdoor") != old.get("outdoor"):
                self.state.pop("observed", None)
            span = 365 if self.data["extended"] else 30
            self.days = old.get("days", [])[-span:]
            self.data["decisions"] = old.get("decisions", [])[-200:]
            self.data["control_screens"] = (
                old.get("control_screens", []) if cfg == old.get("command_settings") else []
            )
            self.data["save_failures"] = old.get("save_failures", 0)
            self.data["paused"] = old.get("paused", 0)
            if self.opt.get("indoor") != old.get("indoor"):
                self.state.pop("extra", None)
            self.data.update(
                journal=old.get("journal", []),
                restored_count=len(old["points"]),
                indoor_log=old.get("indoor_log", [])
                if old.get("indoor") == self.opt.get("indoor")
                else [],
            )
            if old.get("country") == self.data["country"]:
                self.data.update(watch=old.get("watch", {}), versions=old.get("versions", {}))
            if self.opt.get("authorities") and old.get("country") == self.data["country"]:
                self.data.update(
                    reports=[{**r, "missing": True} for r in old.get("reports", [])],
                    baselines=old.get("baselines", []),
                    ledger=old.get("ledger", {}),
                    frames=old.get("frames", []),
                )

    async def supplemental(self, now):
        endpoints = routes(self.opt, now)
        paths = comparisons(self.data, now) if self.opt.get("multipoint") else {}
        if not self.opt.get("multi_route"):
            paths = {key: val for key, val in paths.items() if key == "Route"}
        self.data["paths"] = []
        self.data.update(warnings=[], wa=[], catalogue=[], catalogue_partial=False)
        for key in ("Route", "Route2", "Route3"):
            if key in paths:
                endpoints[key] = paths[key][1]
            else:
                self.data["health"].pop(key, None)
        stations = {}
        self.data.update(public_station=None, inpe=None, stations=[])
        agencies = {}
        results = await asyncio.gather(
            *(self.client.fetch(k, u, self.opt) for k, u in endpoints.items()),
            return_exceptions=True,
        )
        for k, result in zip(endpoints, results, strict=True):
            if isinstance(result, Exception):
                result = (
                    {
                        "error": "Unavailable",
                        "at": 0,
                        "stamp": 0,
                        "interval": 3600,
                        "due": self.next,
                    },
                    None,
                )
            meta, value = result
            if k == "NOAA" and meta["error"] == "HTTP 404":
                meta, value = await self.client.fetch(k, hms_url(now - DAY), self.opt)
            now = int(time())
            self.data["health"][k] = meta
            if not available(meta, now):
                continue
            if k in paths:
                self.data["paths"].append({**paths[k][0], "series": value, "key": k})
            elif k == "Discovery":
                self.data["stations"] = discover(self.opt, value, now)
            elif k == "INPE":
                self.data["inpe"] = await self.hass.async_add_executor_job(
                    local_inpe, self.data, value
                )
            elif k in ("OpenAQ", "Station"):
                stations[k] = value
            elif k == "EONET":
                self.data["catalogue"] = locate(self.data, k, value)
                self.data["catalogue_partial"] = (
                    value["partial"] or len(self.data["catalogue"]) == 40
                )
            elif k == "WA":
                self.data["wa"] = locate(self.data, k, value)
            elif k == "NWS":
                self.data["warnings"] = value
            elif k == "NOAA":
                self.data["plumes"] = [r for r in value if 0 <= now - r["t"] < DAY][:180]
                if not self.data["plumes"]:
                    meta["error"] = "Analysis older than 24 h"
            else:
                agencies[k] = value
        if len(stations) == 2:
            try:
                self.data["public_station"] = station_report(
                    self.opt, stations["Station"], stations["OpenAQ"], now
                )
            except ValueError, KeyError, TypeError, IndexError, AttributeError:
                self.data["health"]["OpenAQ"]["error"] = "No eligible recent PM2.5 reading"
        self.data["agency_sources"] = [k for k in endpoints if k.split()[0] in REGIONS]
        if "CA" in agencies and "BC" in agencies:
            codes = {r["id"].split("-", 1)[-1].strip().upper() for r in agencies["BC"]["rows"]}
            agencies["CA"] = {
                **agencies["CA"],
                "rows": [
                    r
                    for r in agencies["CA"]["rows"]
                    if not (
                        r["name"].startswith("BC · ") and r["name"][5:].strip().upper() in codes
                    )
                ],
            }
        previous = {r["id"]: r for r in self.data["reports"]}
        # Project published boundaries away from the Home Assistant event loop.
        report_data = {k: self.data.get(k) for k in ("location", "radius", "baselines")}
        report_data.update(watch=self.data["watch"], versions=self.data.get("versions", {}))
        report_data["ledger"] = self.data.get("ledger", {})
        self.pending = await self.hass.async_add_executor_job(
            regional, report_data, previous, agencies, now
        )
        self.data.update(report_data)
        await self.hass.async_add_executor_job(associate, self.data, now)
        if self.opt.get("authorities"):
            self.data["frames"] = archive_edges(self.data, now)
        self.data["overhead_until"] = max(
            (
                p["t"] + DAY
                for p in self.data["plumes"]
                if p["t"] + DAY > now
                and inside(
                    self.data["location"]["longitude"], self.data["location"]["latitude"], p["ring"]
                )
            ),
            default=0,
        )
        failed = {k for k, a in self.data["health"].items() if not available(a, now)}
        if (set(self.state.get("failed", [])) - failed) & self.data["health"].keys():
            self.pending.add("recovery")
        self.data["restored_feeds"] = sorted(
            (set(self.state.get("failed", [])) - failed) & self.data["health"].keys()
        )
        for kind in sorted(self.pending):
            record(self, now, kind, "Provider update")

    async def update(self, *_):
        if self.lock.locked():
            return
        async with self.lock:
            now = int(time())
            if now >= self.next:
                self.next = now + self.opt["interval"] * 60
                await self.refresh()
            else:
                await self.check_alerts(now, persist=False)
            self.values = evaluate(self.data, int(time()))
            for cb in list(self.listeners):
                cb()

    async def refresh(self):
        batch = await asyncio.gather(
            *(self.client.fetch(k, u, self.opt) for k, u in self.sources.items()),
            return_exceptions=True,
        )
        now = int(time())
        history = {
            p["id"]: p for p in self.data["points"] if 0 <= now - p["t"] < self.retention * DAY
        }
        for key, result in zip(self.sources, batch, strict=True):
            if isinstance(result, Exception):
                self.data["health"][key] = {
                    "at": 0,
                    "stamp": 0,
                    "due": self.next,
                    "interval": self.opt["interval"] * 60,
                    "error": "Unavailable",
                }
                continue
            meta, value = result
            self.data["health"][key] = meta
            if key in SAT:
                for uid, p in value.items():
                    if uid in history and history[uid].get("group"):
                        p["group"] = history[uid]["group"]
                    p = briefing.correction(history.get(uid, {}), p, now)
                    history[uid] = p
            else:
                self.data[key] = value or []
        rows = sorted(history.values(), key=lambda p: p["t"], reverse=True)
        self.data.update(
            points=await self.hass.async_add_executor_job(tracks, rows[:LIMIT]),
            limited=len(rows) > LIMIT or (self.data["limited"] and len(rows) >= LIMIT),
            updated=now,
        )
        # Keep six-hour threshold evidence independent of the display retention limit.
        self.window = [p for p in rows if now - p["t"] <= 21600] if len(rows) > LIMIT else None
        self.days = context({"days": self.days, **self.data}, rows, now)
        self.data["summary"] = profile({"days": self.days})
        await self.supplemental(now)
        self.revision += 1
        await self.check_alerts(int(time()), persist=True)
        if self.opt.get("world"):
            self.values = evaluate(self.data, int(time()))
            for cb in list(self.listeners):
                cb()
            world = urls("Global", {"models": False})
            results = await asyncio.gather(
                *(
                    self.client.fetch(k, url, {**self.opt, "aggregate": True})
                    for k, url in world.items()
                ),
                return_exceptions=True,
            )
            self.data["world"] = {
                k: {"meta": result[0], "cells": result[1]}
                for k, result in zip(world, results, strict=True)
                if not isinstance(result, Exception)
            }
            self.data["world_enabled"] = True
            self.revision += 1

    async def check_alerts(self, now, persist):
        self.data["edges"] = [
            r for r in self.data.get("edges", []) if not r.get("expires") or r["expires"] > now
        ]
        self.data.setdefault("edge_feeds", [])
        readings = snapshot(self.opt, getattr(self.hass, "states", {}), now)
        self.data["room"] = readings
        self.data["indoor_log"] = indoor_log(self.data, readings, now)
        hour = now // 3600
        if persist or self.data.get("hour") != hour:
            if not persist:
                self.revision += 1
            self.data.update(hour=hour, archive=weather_log(self.data, now))
        status = [s for s in SAT if available(self.data["health"].get(s), now)]
        health_log = {
            r["hour"]: r for r in self.data["history_health"] if hour - 168 <= r["hour"] <= hour
        }
        quality = {"hour": hour, "feeds": len(status), "limited": self.data["limited"]}
        old = health_log.get(hour)
        if old:
            quality["feeds"] = min(quality["feeds"], old["feeds"])
            quality["limited"] |= old["limited"]
        health_log[hour] = quality
        self.data["history_health"] = list(health_log.values())
        for summary in self.days:
            if summary["day"] == hour // 24:
                if quality["feeds"] < len(SAT) or quality["limited"]:
                    summary["partial"] = True
                summary["hours"] = sorted(
                    set(summary.get("hours", []))
                    | (
                        {hour % 24}
                        if quality["feeds"] == len(SAT) and not quality["limited"]
                        else set()
                    )
                )
        self.data["summary"] = profile({"days": self.days[-30:]})
        self.data["calendar"] = calendar(self.days, now, self.data["extended"])
        self.data["regional_warning"] = regional_warning(
            getattr(self.hass, "states", {}), self.opt.get("meteoalarm"), now
        )
        self.data["fwi"] = forecast(getattr(self.hass, "states", {}), self.opt.get("fwi"), now)
        self.data["outlook"] = outlook(self.data, now)
        self.data["windows"] = windows(self.data["outlook"])
        self.data["routes"] = [
            row
            for path in self.data.get("paths", [])
            if (row := route_view({**self.data, "path": path}, now))
        ]
        self.data["route"] = next(iter(self.data["routes"]), None)
        evidence = self.data if self.window is None else {**self.data, "points": self.window}
        kept, expired, hidden = filter_heat(evidence, self.opt, now)
        if hidden:
            evidence = {**evidence, "points": kept}
            evidence["outlook"] = outlook(evidence, now)
        captured = []
        state, message = notice(
            evidence,
            self.state,
            now,
            datetime.fromtimestamp(now, self.zone).hour,
            self.opt,
            capture=captured,
        )
        for edge in captured:
            self.data["route_log"].append({**edge, "paused": now < self.data["paused"]})
        state["ids"].update({p["id"]: p["t"] for p in hidden if 0 <= now - p["t"] <= DAY})
        signals = changes(evidence, now, self.opt, self.state, state)
        new_ids = tuple(
            sorted(set(state["ids"]) - self.state.get("ids", {}).keys() - {p["id"] for p in hidden})
        )
        signals += events(
            self.data, self.opt, now, self.state, state, getattr(self.hass, "states", {})
        )
        signals += extra_events(self.data, now, self.state, state, self.opt)
        last_sample = {k: (v[-1] if v else []) for k, v in self.data["measurements"].items()}
        signals += inspect_place(
            self.data,
            self.opt,
            getattr(self.hass, "states", {}),
            now,
            self.state,
            state,
            alert_outlook=evidence["outlook"],
        )
        self.data["comparison"] = particles(self.data, self.opt.get("room_limit", 35))
        if any(v and v[-1] != last_sample.get(k) for k, v in self.data["measurements"].items()):
            self.revision += 1
        for r in self.data["reports"]:
            r["ref"] = reference(r, getattr(self, "place_id", ""))
        events7 = transitions(self.data, self.opt, now, self.state, state, evidence)
        signals += assess(
            self.data,
            self.opt,
            getattr(self.hass, "states", {}),
            now,
            self.zone,
            self.state,
            state,
            evidence if self.opt.get("muted") or self.data["masks"] else None,
        )
        signals += monitor(
            self.data,
            self.opt,
            getattr(self.hass, "states", {}),
            now,
            self.zone,
            self.state,
            state,
            evidence,
        )
        signals += refresh(self.data, self.opt, now, self.state, state, expired, signals)
        signals += analyse(
            self.data,
            self.opt,
            getattr(self.hass, "states", {}),
            now,
            self.zone,
            self.state,
            state,
            evidence,
            signals,
            self,
        )
        signals += summarise(self, now, evidence, state)
        signals += advance(self, now, evidence, state, signals)
        signals += lens.inspect(self, now, evidence, signals)
        signals += pulse.evaluate(self, now, evidence)
        if self.state.get("readiness", {}).get("samples") != state["readiness"]["samples"]:
            self.revision += 1
        if signals or events7:
            self.revision += 1
        for key in self.data["unselected"] + [
            f"zone:{r['zone']}:{r['uid']}" for r in self.data["entries"]
        ]:
            self.data["route_log"].append(
                {
                    "key": key,
                    "t": now,
                    "paused": now < self.data["paused"],
                    "inward": key in self.data["inward"],
                }
            )
        self.data["route_log"] = [
            row
            for row in self.data["route_log"][-200:]
            if 0 <= now - row["t"] <= DAY * self.retention
        ]
        if persist:
            for k, meta in self.data["health"].items():
                stats = self.data["health_log"].setdefault(k, {"checks": 0, "usable": 0})
                streak = self.data["feed_streak"]
                streak[k] = 0 if available(meta, now) else min(3, streak.get(k, 0) + 1)
                stats["checks"] += 1
                stats["usable"] += int(available(meta, now))
                if not available(meta, now):
                    rec = self.data["failures"].setdefault(k, {"count": 0})
                    rec.update(t=now, count=rec["count"] + 1, reason=meta.get("error") or "Stale")
        degraded = sorted(k for k in self.data["health"] if self.data["feed_streak"].get(k, 0) >= 3)
        state["degraded"] = degraded
        self.data["focus"]["degraded"] = degraded
        if self.state and set(degraded) - set(self.state.get("degraded", [])):
            signals.append("provider_degraded")
        targets = {}
        changed, reminders = review(self.data, self.opt, now, targets)
        if changed:
            signals.append("watch_update")
        signals += [s for s in events7 if s != "zone_notify"]
        signals += sorted(self.pending)
        self.pending.clear()
        state["failed"] = sorted(k for k, a in self.data["health"].items() if not available(a, now))
        if signals:
            record(self, now, ", ".join(signals), "Automation event")
            for kind in sorted(set(signals)):
                trace(
                    self,
                    now,
                    kind,
                    "Trigger · "
                    + (
                        "snoozed"
                        if now < self.data["paused"]
                        else "phones off"
                        if not self.opt.get("phones")
                        else "quiet"
                        if (datetime.fromtimestamp(now, self.zone).hour - self.opt["quiet_start"])
                        % 24
                        < (self.opt["quiet_end"] - self.opt["quiet_start"]) % 24
                        else "evaluate rules"
                    ),
                )
        local = datetime.fromtimestamp(now, self.zone).hour
        start, end = self.opt["quiet_start"], self.opt["quiet_end"]
        if signals or reminders or message or not self.state:
            if not self.state:
                record(self, now, "Startup", "Establishing baseline")
            if (local - start) % 24 < (end - start) % 24:
                record(self, now, "Advisory", "Quiet hours")
            if not self.opt.get("phones"):
                record(self, now, "Routing", "Phone delivery off")
            if (
                changed or reminders or set(signals) & {"official", "revised", "resolved"}
            ) and not self.opt.get("agency_alerts"):
                record(self, now, "Agency", "Phone category off")
            if any(k in MESSAGES for k in signals) and not self.opt.get("escalation"):
                record(self, now, "Escalation", "Phone category off")
        parts = {"advisory": message}
        summary = " ".join(filter(None, [briefs(self, now, state, signals, local), self.weekly15]))
        if summary and (local - start) % 24 >= (end - start) % 24:
            parts["advisory"] = " ".join(filter(None, [message, summary]))
        if self.opt.get("escalation") and (local - start) % 24 >= (end - start) % 24:
            parts["escalated"] = " ".join(MESSAGES[s] for s in signals if s in MESSAGES)
        if (
            self.opt.get("agency_alerts")
            and (local - start) % 24 >= (end - start) % 24
            and any(k in signals for k in ("official", "revised", "resolved"))
        ):
            parts["official"] = (
                "Agency resolution reported. " if "resolved" in signals else ""
            ) + "Agency report updated. Review the official source."
        if (
            self.opt.get("agency_alerts")
            and (local - start) % 24 >= (end - start) % 24
            and (changed or reminders)
        ):
            lines = [parts.get("official", "")]
            for label, items in (("Watchlist", changed), ("Review", reminders)):
                if items:
                    more = f" (+{len(items) - 3} more)" if len(items) > 3 else ""
                    lines.append(label + " · " + "; ".join(v[:70] for v in items[:3]) + more)
            parts["official"] = " ".join(filter(None, lines))
        state["advisories"] = {
            target: {k: t for k, t in times.items() if 0 <= now - t < DAY}
            for target, times in self.state.get("advisories", {}).items()
            if target in self.opt.get("phones", []) and isinstance(times, dict)
        }
        if (
            self.opt.get("intelligent")
            and self.opt.get("phones")
            and now >= self.data["paused"]
            and (local - start) % 24 >= (end - start) % 24
        ):
            parts["intelligence"] = candidates(self.data, events7, self.opt)
            parts["intelligence"].update(self.notices16)
            if self.opt.get("stage_sat") and "multi_satellite" in signals:
                parts["intelligence"]["stage_sat"] = (
                    "Multiple satellite sources in a recent heat group. Fire unconfirmed."
                )
            if self.opt.get("stage_air") and "room_pair" in signals:
                parts["intelligence"]["stage_air"] = (
                    "Outdoor particles rose before indoor particles. Source unknown."
                )
        elif (
            self.opt.get("intelligent")
            and self.opt.get("phones")
            and self.opt.get("night17")
            and now >= self.data["paused"]
        ):
            parts["intelligence"] = {
                k: v
                for k, v in candidates(self.data, events7, self.opt).items()
                if k.startswith("zone:0:")
            }
        if now < self.data["paused"]:
            if any(parts.values()):
                record(self, now, "Advisory", "Snoozed")
            parts = {}
        for item in self.data["entries"]:
            ident = f"zone:{item['zone']}:{item['uid']}"
            if not parts.get("intelligence", {}).get(ident):
                reason = (
                    "Category off"
                    if not self.opt.get("intelligent")
                    else "Phones off"
                    if not self.opt.get("phones")
                    else "Snoozed"
                    if now < self.data["paused"]
                    else "Quiet hours"
                )
                trace(self, now, ident, reason)
        for r in self.data["unselected"]:
            trace(self, now, r, "Zone disabled")
        state["hour"] = hour
        state["quality"] = quality
        if (
            not persist
            and not self.notices16
            and not changed
            and not reminders
            and not signals
            and self.state == state
            and not self.data.get("storage_error")
        ):
            return
        support = {
            "stage_sat": set(state["readiness"]["many"])
            - set(self.state.get("readiness", {}).get("many", [])),
            "stage_air": {
                (v["index"], v["at"])
                for v in self.data["focus"]["possible"]
                if v["index"] in self.data["focus"]["pair_indices"]
            },
        }
        self.cooldowns(state, now)
        self.state = state
        if self.dispatch:
            for kind in signals:
                self.dispatch(kind)
        report = targets.get("change") or targets.get("reminder")
        subjects = {r["id"] for kind in ("changes", "reminders") for r in targets.get(kind, [])}
        included = {
            r["id"]: text[:70]
            for kind, items in (("changes", changed), ("reminders", reminders))
            for r, text in zip(targets.get(kind, [])[:3], items[:3], strict=False)
        }
        if not await self.save():
            if any(parts.values()) and self.opt.get("phones"):
                for ident in parts.get("intelligence", {}):
                    trace(self, now, ident, "Deferred · storage")
                refs = {
                    r["ref"]: kind
                    for kind in ("changes", "reminders")
                    for r in targets.get(kind, [])
                }
                self.deferred.append(
                    (
                        now,
                        parts,
                        refs,
                        self.state["ids"].keys() & set(new_ids),
                        set(self.data["inward"]),
                        support,
                    )
                )
                self.deferred = self.deferred[-20:]
            return
        delayed, self.deferred = self.deferred, []
        for ts, pieces, refs, queued_ids, inward, original in delayed:
            if (
                not 0 <= now - ts <= 900
                or (local - start) % 24 < (end - start) % 24
                or now < self.data["paused"]
            ):
                record(self, now, "Deferred", "Expired or suppressed")
                continue
            for key, value in pieces.items():
                if key == "intelligence":
                    for ident, line in value.items():
                        if ident in original:
                            current = (
                                set(state["readiness"]["many"])
                                if ident == "stage_sat"
                                else {(v["index"], v["at"]) for v in self.data["focus"]["possible"]}
                            )
                            valid = (
                                self.opt.get("intelligent")
                                and self.opt.get(ident)
                                and bool(original[ident] & current)
                            )
                        elif ident.startswith("area16:") or ident in ("arrival16", "restored16"):
                            valid = False
                        else:
                            valid = still_current(ident, self.data, state, now)
                        if valid:
                            if ident in inward and ident not in self.data["inward"]:
                                self.data["inward"].append(ident)
                            parts.setdefault(key, {}).setdefault(ident, "Delayed · " + line)
                        else:
                            trace(self, now, ident, "Evidence changed")
                            record(self, now, "Deferred", "Evidence changed")
                    continue
                if not value:
                    continue
                if key == "advisory":
                    delayed_points = [
                        p
                        for p in evidence["points"]
                        if p["id"] in queued_ids
                        and p["source"] in state["sources"]
                        and available(evidence["health"].get(p["source"]), now)
                        and 0 <= now - p["t"] <= 21600
                        and p["km"] <= self.opt["alert_radius"]
                    ]
                    lines = []
                    if delayed_points and "satellite heat" in value:
                        lines.append(
                            f"{len(delayed_points)} earlier satellite heat detection(s). Fire unconfirmed."
                        )
                    if "Wind aligns" in value and evaluate(evidence, now)["smoke"] is True:
                        lines.append(
                            "Wind aligns with recent heat. Smoke exposure is possible, unverified."
                        )
                    value = " ".join(lines)
                if (
                    key == "escalated"
                    and "Forecast wind" in value
                    and not any(
                        r.get("aligned")
                        for r in evidence["outlook"][1 : 1 + int(self.opt.get("lead", 6))]
                    )
                ):
                    value = value.replace(MESSAGES["outlook"], "").strip()
                if key == "official" and refs:
                    eligible = [
                        r
                        for r in self.data["reports"]
                        if r.get("ref") in refs
                        and not r["missing"]
                        and r["id"] in self.data["watch"]
                        and not self.data["watch"][r["id"]]["ack"]
                        and (not r.get("expires") or r["expires"] > now)
                        and available(self.data["health"].get(r["agency"]), now)
                    ]
                    if not eligible:
                        continue
                    subjects.update(r["id"] for r in eligible)
                    included.update({r["id"]: f"{r['name']} · {r['status']}" for r in eligible})
                    prior = eligible[0]
                    value = "; ".join(f"{r['name']} · {r['status']}" for r in eligible)
                elif key == "official":
                    prior = None
                if value:
                    parts[key] = (
                        (parts.get(key) or "")
                        + " Earlier advisory (delayed after save failure) · "
                        + value
                    )
                    if key == "official" and not report:
                        report = prior
        message = " ".join(
            " ".join(v.values()) if isinstance(v, dict) else v for v in parts.values() if v
        )
        if message and self.opt.get("phones"):
            signature = (
                ("heat", new_ids, tuple(signals))
                if new_ids
                else (self.identity[0], self.identity[1], tuple(signals), message)
            )
            # A digest has no single incident owner or acknowledgement target.
            await deliver(
                self,
                message,
                signature,
                now,
                parts=parts,
                subjects=subjects,
                included=included,
                report=report
                if len(subjects) == 1
                or (not self.opt.get("group_alerts") and len(targets.get("changes", [])) == 1)
                else None,
            )
            if parts.get("intelligence"):
                self.cooldowns(state, now)
            await self.save()

    def cooldowns(self, state, now):
        self.data["cooling"] = [
            {
                "device": self.device_numbers.get(phone),
                "count": sum(
                    decision(self.opt, k, state["advisories"], phone, now, self.data["watch"], True)
                    == "Cooldown"
                    for k in entries
                ),
            }
            for phone, entries in state["advisories"].items()
        ]

    def brief_settings(self):
        """Rebaseline derived events when input selection or thresholds change."""
        return [
            self.opt.get(k)
            for k in (
                "rooms",
                "room_limit",
                "meteoalarm",
                "change_count",
                "muted",
                "maintenance",
                "alarms",
            )
        ]

    def journey_sources(self):
        return [
            self.opt.get(k)
            for k in (
                "country",
                "zone",
                "indoor",
                "rooms",
                "outdoor",
                "purifiers",
                "fan_energy",
                "alarms",
                "batteries",
                "models",
                *(f"channels{i}" for i in range(1, 5)),
                *(f"compare{i}" for i in range(1, 5)),
            )
        ]

    async def save(self):
        """Commit alert state and the matching watchlist atomically."""
        try:
            payload = {
                "history_schema": 2,
                "readers20": self.readers20,
                "save_failures": self.data.get("save_failures", 0),
                "labels": self.data["labels"],
                "screens": self.data["screens"],
                "failures": self.data["failures"],
                "routing_limits": [z["limit"] for z in self.data["zones"]],
                "brief_settings": self.brief_settings(),
                "analysis_options": [self.opt.get(k) for k in ("rise_delta", "hold_minutes")],
                "masks": self.data["masks"],
                "book": self.data["book"],
                "journey_sources": self.journey_sources(),
                "profile_sources": [
                    self.opt.get(k) for k in ("zone", "indoor", "outdoor", "rooms")
                ],
                "purifiers": self.opt.get("purifiers"),
                "command_settings": [
                    self.data["zones"],
                    self.opt.get("edge_threshold"),
                    self.opt.get("outdoor"),
                    self.opt.get("indoor"),
                    self.opt.get("particles"),
                    self.data["country"],
                ],
                "history_health": self.data["history_health"],
                "archive": self.data["archive"],
                "reports": self.data["reports"],
                "baselines": self.data["baselines"],
                "versions": self.data.get("versions", {}),
                "ledger": self.data.get("ledger", {}),
                "country": self.data["country"],
                "days": self.days,
                "device_numbers": self.device_numbers,
                **{
                    key: self.data[key]
                    for key in (
                        "lifecycles",
                        "room_samples",
                        "milestones",
                        "route_log",
                        "health_log",
                        "feed_streak",
                        "device_health",
                    )
                },
                "decisions": self.data["decisions"],
                "control_screens": self.data["control_screens"],
                "journal": self.data["journal"],
                "indoor": self.opt.get("indoor"),
                "outdoor": self.opt.get("outdoor"),
                "predictions": self.data["predictions"],
                "measurements": self.data["measurements"],
                "indoor_log": self.data["indoor_log"],
                "watch": self.data["watch"],
                "paused": self.data["paused"],
                "frames": self.data["frames"],
                "points": self.data["points"],
                "limited": self.data["limited"],
                "identity": self.identity,
                "state": self.state,
            }
            await self.store.async_save(payload)
            hour = time_ns() // 3_600_000_000_000
            if getattr(self, "size_hour", None) != hour:
                from json import dumps

                def size():
                    return len(dumps(payload, default=str, separators=(",", ":")).encode())

                try:
                    n = await self.hass.async_add_executor_job(size)
                except AttributeError, TypeError, ValueError, RuntimeError:
                    n = None
                if type(n) is int:
                    self.data["growth18"] = [n, n - self.data.get("growth18", [n])[0]]
                    self.size_hour = hour
        except Exception:  # noqa: BLE001 - isolate external HA services
            record(self, int(time()), "Storage", "Save failed · phone delivery suspended")
            self.data["storage_error"] = True
            self.data["save_failures"] = self.data.get("save_failures", 0) + 1
            _LOGGER.warning("Cannot save Fire Watch Global history. Phone delivery suspended")
            return
        if self.data.get("storage_error"):
            record(self, int(time()), "Storage", "Recovered")
            if self.dispatch:
                self.dispatch("storage_recovered")
        self.data["storage_error"] = False
        self.data["saved_at"] = time_ns() // 1_000_000_000
        return True


def validate_history(doc):
    """Fail before writing over unreadable saved data. Allow missing optional v1 fields."""
    from math import isfinite

    for k in (
        "measurements",
        "room_samples",
        "device_health",
        "health_log",
        "lifecycles",
        "feed_streak",
        "ledger",
        "book",
        "masks",
    ):
        if not isinstance(doc.get(k, {}), dict):
            raise TypeError("Invalid saved collection")
    book = doc.get("book", {})
    validate(book.get("journey", {}))
    pulse.validate(book.get("review17", {}))
    lens.validate(book.get("lens", {}))
    validate_field(book.get("field", {}), doc.get("identity"))
    for key in (
        "days",
        "events",
        "scores",
        "graded_models",
        "health",
        "active",
        "tracks",
        "profiles",
        "ventilation",
        "cadence",
        "fan_samples",
    ):
        if not isinstance(book.get(key, {}), dict):
            raise TypeError("Invalid investigation history")
    for tracked in doc.get("watch", {}).values():
        if not isinstance(tracked, dict) or (
            "hours" in tracked
            and (type(tracked["hours"]) is not int or tracked["hours"] not in (0, 1, 3, 6, 12, 24))
        ):
            raise TypeError("Invalid reminder interval")
        if (
            type(tracked.get("repeated", 0)) is not int
            or not 0 <= tracked.get("repeated", 0) <= 12
            or type(tracked.get("escalate", 0)) is not int
            or tracked.get("escalate", 0) not in (0, 15, 30, 60, 120, 360)
            or type(tracked.get("due", 0)) is not int
        ):
            raise TypeError("Invalid escalation schedule")
    for track in book.get("tracks", {}).values():
        if not isinstance(track, dict) or type(track.get("last")) is not int:
            raise TypeError("Invalid track history")
    a = doc.get("state", {}).get("analysis12", {})
    if not isinstance(a, dict) or (
        a
        and (
            type(a.get("window")) is not int
            or a.get("rank", -1) not in (None, 0, 1, 2)
            or not all(
                isinstance(a.get(k), list)
                for k in ("inputs", "poor", "sustained", "gaps", "corroborated")
            )
            or any(not isinstance(i, str) for i in a["corroborated"] + a["gaps"])
            or any(type(i) is not int for i in a["poor"] + a["sustained"])
            or type(a.get("recovered_at", 0)) is not int
        )
    ):
        raise TypeError("Invalid saved analysis")
    for history in book.get("fan_samples", {}).values():
        if not isinstance(history, list) or any(
            not isinstance(row, list)
            or len(row) != 2
            or type(row[0]) is not int
            or not isinstance(row[1], (int, float))
            or not isfinite(row[1])
            for row in history
        ):
            raise TypeError("Invalid fan observations")
    for history in book.get("profiles", {}).values():
        if not isinstance(history, list) or any(
            not isinstance(row, list)
            or len(row) != 5
            or not all(isinstance(n, (int, float)) and isfinite(n) for n in row)
            for row in history
        ):
            raise TypeError("Invalid baseline history")
    for history in book.get("ventilation", {}).values():
        if not isinstance(history, list) or any(
            not isinstance(row, list)
            or len(row) != 2
            or not isinstance(row[0], int)
            or row[1] not in ("off", "on", "unknown")
            for row in history
        ):
            raise TypeError("Invalid fan history")
    for history in book.get("cadence", {}).values():
        if not isinstance(history, list) or not all(isinstance(t, int) for t in history):
            raise TypeError("Invalid report history")
    for stamp, model in book.get("graded_models", {}).items():
        int(stamp)
        if (
            not isinstance(model, list)
            or len(model) != 2
            or not isinstance(model[0], (int, float))
            or not isfinite(model[0])
            or (
                model[1] is not None
                and (not isinstance(model[1], (int, float)) or not isfinite(model[1]))
            )
        ):
            raise TypeError("Invalid model history")
    for score in book.get("scores", {}).values():
        if (
            not isinstance(score, list)
            or len(score) != 3
            or not isinstance(score[0], (int, float))
            or not isfinite(score[0])
            or (
                score[1] is not None
                and (not isinstance(score[1], (int, float)) or not isfinite(score[1]))
            )
            or type(score[2]) is not int
            or score[2] < 1
        ):
            raise TypeError("Invalid forecast score")
    for key in ("days", "scores"):
        for t in book.get(key, {}):
            int(t)
    for event in book.get("events", {}).values():
        if not isinstance(event, dict) or not all(
            isinstance(event.get(k), (float, int)) for k in ("start", "end", "peak")
        ):
            raise TypeError("Invalid particle episode")
    for area in doc.get("masks", {}).values():
        if not isinstance(area, dict) or not all(
            isinstance(area.get(k), (float, int)) and isfinite(area[k])
            for k in ("lat", "lon", "km", "until")
        ):
            raise TypeError("Invalid heat filter")
    for k in (
        "points",
        "frames",
        "route_log",
        "reports",
        "days",
        "milestones",
        "archive",
        "history_health",
        "decisions",
    ):
        rows = doc.get(k, [])
        if not isinstance(rows, list) or any(not isinstance(v, dict) for v in rows):
            raise TypeError("Invalid saved history")
    for s in doc.get("points", []):
        if not all(k in s for k in ("id", "t", "km", "source", "deg")):
            raise ValueError("Incomplete observation")
    for k in ("measurements", "room_samples"):
        for series in doc.get(k, {}).values():
            if not isinstance(series, list):
                raise TypeError("Invalid particle history")
            for row in series:
                if (
                    not isinstance(row, (list, tuple))
                    or len(row) != 2
                    or any(type(v) not in (int, float) or not isfinite(v) for v in row)
                ):
                    raise ValueError("Invalid particle sample")
    for r in doc.get("route_log", []):
        if (
            not {"key", "paused", "t"} <= r.keys()
            or not isinstance(r["key"], str)
            or not (
                r["key"].startswith(("zone:0:", "zone:1:", "zone:2:"))
                or r["key"] == "satellite"
                and {"nearest", "wind"} <= r.keys()
            )
        ):
            raise ValueError("Invalid saved routing event")
