"""Data update coordinator for GeekMagic Cube."""
from __future__ import annotations

from datetime import timedelta
import logging
from typing import Any

from aiohttp import ClientError
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import GeekMagicCubeApi
from .const import DEFAULT_SCAN_INTERVAL, DOMAIN

_LOGGER = logging.getLogger(__name__)


class GeekMagicCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Coordinator to poll GeekMagic Cube state."""

    def __init__(self, hass: HomeAssistant, host: str) -> None:
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(seconds=DEFAULT_SCAN_INTERVAL),
        )
        self.api = GeekMagicCubeApi(host, async_get_clientsession(hass))
        self.last_brightness: int | None = None

    async def _async_update_data(self) -> dict[str, Any]:
        try:
            return await self.api.get_state()
        except (ClientError, TimeoutError, ValueError) as err:
            raise UpdateFailed(f"Error communicating with GeekMagic Cube: {err}") from err
