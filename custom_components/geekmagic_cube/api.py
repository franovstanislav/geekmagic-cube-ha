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
        """Fetch model/firmware and current screen brightness."""
        version = await self._get_json("/v.json")
        brt = await self._get_json("/.sys/brt.json")
        return {"version": version, "brightness": brt}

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

    async def reboot(self) -> str:
        return await self.send_set({"reboot": 1})
