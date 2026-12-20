"""One place per entry. Store observations and alert watermarks locally."""

import asyncio
import logging
from datetime import datetime
from time import time
from zoneinfo import ZoneInfo

from .const import NAME
from .core import DAY, LIMIT, SAT, available, evaluate, notice, region
from .intelligence import MESSAGES, changes, outlook, tracks, weather_log
from .providers import urls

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
            "delivery": "Off" if not opt.get("phones") else "Opted in",
        }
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
        self.lock = asyncio.Lock()
        self.next = 0
        self.listeners = set()
        self.values = evaluate(self.data, int(time()))

    async def restore(self):
        self.zone = await self.hass.async_add_executor_job(ZoneInfo, self.opt["zone"])
        old = await self.store.async_load() or {}
        if old.get("identity") == self.identity:
            self.data.update(
                points=old["points"], limited=old["limited"], archive=old.get("archive", [])
            )
            self.data["history_health"] = old.get("history_health", [])
            self.state = old["state"]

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
        history = {p["id"]: p for p in self.data["points"] if 0 <= now - p["t"] < 7 * DAY}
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
        await self.check_alerts(now, persist=True)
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

    async def check_alerts(self, now, persist):
        hour = now // 3600
        if persist or self.data.get("hour") != hour:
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
        self.data["outlook"] = outlook(self.data, now)
        evidence = self.data if self.window is None else {**self.data, "points": self.window}
        state, message = notice(
            evidence,
            self.state,
            now,
            datetime.fromtimestamp(now, self.zone).hour,
            self.opt,
        )
        signals = changes(evidence, now, self.opt, self.state, state)
        local = datetime.fromtimestamp(now, self.zone).hour
        start, end = self.opt["quiet_start"], self.opt["quiet_end"]
        if self.opt.get("escalation") and (local - start) % 24 >= (end - start) % 24:
            message = " ".join(
                filter(None, [message, *[MESSAGES[s] for s in signals if s in MESSAGES]])
            )
        state["hour"] = hour
        state["quality"] = quality
        if not persist and self.state == state and not self.data.get("storage_error"):
            return
        self.state = state
        if self.dispatch:
            for kind in signals:
                self.dispatch(kind)
        try:
            await self.store.async_save(
                {
                    "history_health": self.data["history_health"],
                    "archive": self.data["archive"],
                    "points": self.data["points"],
                    "limited": self.data["limited"],
                    "identity": self.identity,
                    "state": state,
                }
            )
        except Exception:  # noqa: BLE001 - isolate external HA services
            self.data["storage_error"] = True
            _LOGGER.warning("Cannot save Fire Watch Global history. Phone delivery suspended")
            return
        self.data["storage_error"] = False
        if message and self.opt.get("phones"):
            failed = False
            for target in self.opt.get("phones", []):
                if not target.startswith("mobile_app_"):
                    continue
                payload = {"title": NAME + " · " + self.opt["name"], "message": message}
                if self.opt["sound"]:
                    payload["data"] = {"push": {"sound": "default"}, "channel": "Fire Watch Global"}
                try:
                    await self.hass.services.async_call("notify", target, payload, blocking=True)
                except Exception:  # noqa: BLE001 - isolate external HA services
                    failed = True
                    _LOGGER.warning("Companion notification service failed")
            self.data["delivery"] = "Service error" if failed else "Service called"
