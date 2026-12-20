"""FIRMS, forecast, international coverage, evidence and notifications."""

import asyncio
import time

import pytest

from custom_components.ha_fire_watch_global import core as c
from custom_components.ha_fire_watch_global.providers import Client, retry, urls


@pytest.mark.parametrize(
    "coords,label",
    [
        ((-33.92, 18.42), "Southern_Africa"),
        ((51.5, -0.12), "Europe"),
        ((35.68, 139.6), "Russia_Asia"),
        ((48.4, -123.3), "USA_contiguous_and_Hawaii"),
        ((61, -150), "Alaska"),
        ((57, -110), "Canada"),
        ((-33, 151), "Australia_NewZealand"),
        ((28.5, 77), "South_Asia"),
        ((0, 100), "SouthEast_Asia"),
        ((-22, -43), "South_America"),
        ((8, 0), "Northern_and_Central_Africa"),
        ((20, -100), "Central_America"),
        ((-15, 179.99), "Global"),
        ((89.99, -10), "Global"),
        ((0, 0), "Northern_and_Central_Africa"),
    ],
)
def test_coverage(coords, label):
    assert c.region(*coords, 50) == label


def test_dateline():
    km, deg = c.geo(0, 179.95, 0, -179.95)
    assert km == pytest.approx(11.12, abs=0.01) and deg == 90
    assert c.geo(90, 0, 90, 180)[0] < 0.001


HEADER = b"latitude,longitude,acq_date,acq_time,satellite,confidence,frp\n"


@pytest.mark.parametrize(
    "src,sat,conf",
    [("NOAA-20", "N20", "nominal"), ("NOAA-21", "N21", "high"), ("MODIS", "T", "90")],
)
def test_filter(src, sat, conf):
    rows = c.parse_csv(HEADER + f"0,-179.95,2026-10-10,0130,{sat},{conf},2\n".encode(), src)
    t = rows[0][0]
    assert len(c.nearby(rows + rows, src, 0, 179.95, 20, t)) == 1
    assert not c.nearby(rows, src, 0, 179.95, 1, t)
    assert not c.nearby(rows, src, 0, 179.95, 20, t + c.DAY + 1)
    with pytest.raises(ValueError):
        c.nearby(rows, src, 0, 0, 20, t - 3600)


@pytest.mark.parametrize(
    "data",
    [
        b"<html>offline",
        HEADER + b"nan,20,2026-10-10,0130,N20,high,1",
        HEADER + b"10,20,2026-10-10,0130,N20,high,inf",
        HEADER + b"10,20,2026-10-10,0130,N21,high,1",
    ],
)
def test_invalid(data):
    with pytest.raises(ValueError):
        c.parse_csv(data, "NOAA-20")


def test_forecast():
    h = {"time": list(range(0, 3600 * 12, 3600)), "pm2_5": [7] * 12, "pm10": [10] * 12}
    assert len(c.forecast({"hourly": h}, "Air", 1)) == 12
    h["pm10"][10] = -1
    with pytest.raises(ValueError):
        c.forecast({"hourly": h}, "Air", 1)
    with pytest.raises(ValueError):
        c.forecast({"hourly": h}, "Air", 86400)


def test_privacy():
    u = urls("Europe", {"models": False})
    assert len(u) == 3 and all("Europe_24h" in x for x in u.values())
    u = urls("Europe", {"models": True, "location": {"latitude": 51.51237, "longitude": -0.115}})
    assert "51.51&" in u["Weather"] and "cams_global" in u["Air"]


def sample(t):
    h = {"at": t, "stamp": t, "error": "", "interval": 3600}
    return {
        "health": dict.fromkeys([*c.SAT, "Weather"], h),
        "limited": False,
        "Weather": [{"t": t, "wind_speed_10m": 10, "wind_direction_10m": 350}],
        "Air": [],
        "points": [{"t": t - 400, "id": "1", "source": "MODIS", "km": 11, "deg": 5}],
    }


def test_smoke():
    d = sample(90000)
    assert c.evaluate(d, 90000)["smoke"]
    d["points"][0]["deg"] = 180
    assert c.evaluate(d, 90000)["smoke"] is False
    d["points"][0]["deg"] = 355
    d["Weather"][0]["wind_speed_10m"] = 3
    assert not c.evaluate(d, 90000)["smoke"]
    assert c.evaluate(d, 99000)["smoke"] is None
    assert c.evaluate(d, 99000)["detections"] is None
    d["points"] = []
    assert c.evaluate(d, 90000)["detections"] == 0
    d["health"]["MODIS"] = {"at": 0, "stamp": 0, "interval": 3600, "error": "Feed delayed"}
    assert c.evaluate(d, 90000)["detections"] is None


def test_restart_and_quiet():
    d = sample(90000)

    def run(state, hour=12):
        return c.notice(
            d, state, 90000, hour, {"quiet_start": 22, "quiet_end": 6, "alert_radius": 20}
        )

    state, msg = run({})
    assert msg is None
    assert run(state)[1] is None
    d["points"][0]["id"] = "2"
    state, msg = run(state, 23)
    assert msg is None and run(state)[1] is None
    d["points"][0]["id"] = "3"
    state, msg = run(state)
    assert "unconfirmed" in msg and run(state)[1] is None


async def test_cache():
    class Fake:
        async def async_add_executor_job(self, f, *args):
            return f(*args)

    client = Client(Fake(), None)
    calls = []

    async def read(*args):
        calls.append(1)
        await asyncio.sleep(0.001)
        return [], int(time.time()), "", 0

    client.read = read

    async def get():
        return await client.fetch(
            "MODIS",
            "x",
            {"interval": 60, "location": {"latitude": 1, "longitude": 1}, "radius": 20},
        )

    await asyncio.gather(get(), get())
    assert len(calls) == 1

    async def limited(*args):
        return None, 0, "HTTP 429", 9000

    client.cache["x"].due = 0
    client.read = limited
    meta, _ = await get()
    assert meta["error"] == "HTTP 429" and meta["due"] >= time.time() + 8998
    assert retry("Thu, 01 Jan 1970 01:00:00 GMT", 0) == 3600
