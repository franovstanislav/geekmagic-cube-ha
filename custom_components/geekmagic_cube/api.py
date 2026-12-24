"""API client for GeekMagic Cube (local HTTP)."""
from __future__ import annotations

import asyncio
from typing import Any
from urllib.parse import quote

import aiohttp


class GeekMagicCubeApi:
    """Simple async API wrapper around the device HTTP endpoints."""

    def __init__(self, host: str, session: aiohttp.ClientSession) -> None:
        self._host = host.strip().rstrip("/")
        if not self._host.startswith("http://") and not self._host.startswith("https://"):
            self._host = f"http://{self._host}"
        self._session = session

    @property
    def host(self) -> str:
        return self._host

    async def _get_json(self, path: str) -> dict[str, Any]:
        url = f"{self._host}{path}"
        async with asyncio.timeout(10):
            async with self._session.get(url) as resp:
                resp.raise_for_status()
                # device sometimes returns text/json content-type inconsistently
                return await resp.json(content_type=None)

    async def _get_text(self, path: str) -> str:
        url = f"{self._host}{path}"
        async with asyncio.timeout(10):
            async with self._session.get(url) as resp:
                resp.raise_for_status()
                return await resp.text()

    async def get_state(self) -> dict[str, Any]:
        """Fetch all known state endpoints (best-effort)."""
        # Required-ish endpoints
        version = await self._get_json("/v.json")
        space = await self._get_json("/space.json")
        app = await self._get_json("/.sys/app.json")
        brt = await self._get_json("/.sys/brt.json")

        # Optional endpoints (older/newer firmware may differ)
        async def opt(path: str) -> dict[str, Any]:
            try:
                return await self._get_json(path)
            except Exception:
                return {}

        timebrt = await opt("/.sys/timebrt.json")
        city = await opt("/.sys/city.json")
        monitor = await opt("/.sys/monitor.json")
        album = await opt("/.sys/album.json")
        stock = await opt("/.sys/stock2.json")
        coin = await opt("/.sys/coin2.json")
        ntp = await opt("/.sys/ntp.json")
        timecolor = await opt("/.sys/timecolor.json")

        return {
            "version": version,
            "space": space,
            "app": app,
            "brightness": brt,
            "night": timebrt,
            "city": city,
            "monitor": monitor,
            "album": album,
            "stock": stock,
            "coin": coin,
            "ntp": ntp,
            "timecolor": timecolor,
        }

    async def send_set(self, params: dict[str, Any]) -> str:
        """Call /set with query params. Values are URL-encoded."""
        # Filter None values; keep 0/empty string when explicitly provided.
        parts: list[str] = []
        for k, v in params.items():
            if v is None:
                continue
            parts.append(f"{quote(str(k))}={quote(str(v))}")
        query = "&".join(parts)
        path = f"/set?{query}" if query else "/set"
        return await self._get_text(path)

    async def set_brightness(self, brightness: int) -> str:
        # Device expects 0-100 in the web UI.
        b = max(0, min(100, int(brightness)))
        return await self.send_set({"brt": b})

    async def save_brightness(self, brightness: int) -> str:
        """Re-send brightness and confirm it with Enter on the cube."""
        await self.set_brightness(brightness)
        await asyncio.sleep(0.3)
        return await self.nav_enter()

    async def set_app(self, app: int) -> str:
        return await self.send_set({"theme": int(app)})

    async def nav_left(self) -> str:
        return await self.send_set({"page": -1})

    async def nav_right(self) -> str:
        return await self.send_set({"page": 1})

    async def nav_enter(self) -> str:
        return await self.send_set({"enter": -1})

    async def reboot(self) -> str:
        return await self.send_set({"reboot": 1})

    async def set_night_mode(self, enabled: bool, start_hour: int, end_hour: int, brightness: int) -> str:
        return await self.send_set(
            {
                "t1": max(0, min(23, int(start_hour))),
                "t2": max(0, min(23, int(end_hour))),
                "b1": 50,
                "b2": max(0, min(100, int(brightness))),
                "en": 1 if enabled else 0,
            }
        )

    async def set_monitor(self, ip: str, interval: int = 1) -> str:
        return await self.send_set({"ip": ip.strip(), "m_i": max(0, int(interval))})
