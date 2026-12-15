"""Live check against Open-Meteo: fetch real data for three places and score it."""

import asyncio
from datetime import date
import sys
import time

import aiohttp

sys.path.insert(0, ".")
from custom_components.foraging_conditions.api import OpenMeteoClient
from custom_components.foraging_conditions.const import ALL_GROUPS
from custom_components.foraging_conditions.model import (
    Series,
    best_day,
    compute,
    next_flush,
    season_start,
)


async def main(lat, lon):
    async with aiohttp.ClientSession(trust_env=True) as s:
        c = OpenMeteoClient(s)
        today = date.today()
        fc = await c.async_get_forecast(lat, lon, today)
        start = season_start(today, lat)
        from datetime import timedelta

        ar = (
            await c.async_get_archive(lat, lon, start, fc[0].day - timedelta(days=1))
            if start < fc[0].day
            else []
        )
        ser = Series([d for d in ar if d.day < fc[0].day] + fc, lat)
        i = ser.index_of(today)
        print(lat, lon, "days", len(ser.days), "archive", len(ar), "today", ser.days[i])
        print(
            " rain14",
            round(ser.rain(i, 14), 1),
            "dd",
            round(ser.degree_days(i)),
            "soil7",
            ser.mean_soil(i, 7),
            "frost14",
            ser.frost_nights(i, 14),
        )
        for g in ALL_GROUPS:
            r = compute(g, ser, i)
            b = best_day(g, ser, i)
            print(" ", g, r.score, r.in_season, "best", b.day, b.score)
        print("  flush", next_flush(ser, i))
        assert len(fc) >= 100, "expected 92 past + 16 forecast days"
        assert ser.days[i].temp_mean is not None
        assert any(d.ground_min is not None for d in fc), "no ground temperature"


async def fmi_check(lat, lon):
    from datetime import timedelta

    from custom_components.foraging_conditions.fmi import FmiClient

    async with aiohttp.ClientSession() as s:
        today = date.today()
        data = await FmiClient(s).async_get_daily(
            lat, lon, today - timedelta(days=14), today - timedelta(days=1)
        )
        print("FMI", lat, lon, "days", len(data.values), "nearest km", data.distances)
        for day in sorted(data.values)[-3:]:
            print("  ", day, data.values[day])
        assert len(data.values) >= 10, "expected about 14 days of FMI data"
        assert "rrday" in data.distances, "no FMI rain station nearby"


for lat, lon in ((61.5, 25.0), (47.0, 8.0), (-41.0, 175.0)):
    asyncio.run(main(lat, lon))
    time.sleep(2)

asyncio.run(fmi_check(61.5, 25.0))
