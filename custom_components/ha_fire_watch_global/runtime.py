"""One place per entry. Store observations and alert watermarks locally."""

import asyncio
import logging
from datetime import datetime
from time import time
from zoneinfo import ZoneInfo

from .const import NAME
from .core import DAY, LIMIT, SAT, evaluate, notice, region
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
            self.data.update(points=old["points"], limited=old["limited"])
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
        history = {p["id"]: p for p in self.data["points"] if 0 <= now - p["t"] < 3 * DAY}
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
                history.update(value)
            else:
                self.data[key] = value or []
        rows = sorted(history.values(), key=lambda p: p["t"], reverse=True)
        self.data.update(
            points=rows[:LIMIT],
            limited=len(rows) > LIMIT or (self.data["limited"] and len(rows) >= LIMIT),
            updated=now,
        )
        await self.check_alerts(now, persist=True)

    async def check_alerts(self, now, persist):
        state, message = notice(
            self.data,
            self.state,
            now,
            datetime.fromtimestamp(now, self.zone).hour,
            self.opt,
        )
        if not persist and self.state == state and not self.data.get("storage_error"):
            return
        try:
            await self.store.async_save(
                {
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
        self.state = state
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
