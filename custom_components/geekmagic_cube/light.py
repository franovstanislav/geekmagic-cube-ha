"""Light entity for the GeekMagic Cube screen (on/off + brightness)."""
from __future__ import annotations

from typing import Any

from homeassistant.components.light import ATTR_BRIGHTNESS, ColorMode, LightEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .coordinator import GeekMagicCoordinator
from .entity import GeekMagicEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator: GeekMagicCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([GeekMagicCubeLight(coordinator, entry.entry_id)])


def _raw_to_percent(raw: Any) -> int | None:
    try:
        return max(0, min(100, 255 - int(raw)))
    except (TypeError, ValueError):
        return None


def _percent_to_ha(percent: int) -> int:
    return max(1, min(255, round(percent * 255 / 100)))


class GeekMagicCubeLight(GeekMagicEntity, LightEntity):
    """Screen backlight control, compatible with Yandex Smart Home."""

    _attr_name = "Screen"
    _attr_icon = "mdi:cube-outline"
    _attr_color_mode = ColorMode.BRIGHTNESS
    _attr_supported_color_modes = {ColorMode.BRIGHTNESS}

    def __init__(self, coordinator: GeekMagicCoordinator, entry_id: str) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry_id}_screen"

    @property
    def _percent(self) -> int | None:
        raw = ((self.coordinator.data or {}).get("brightness") or {}).get("brt")
        return _raw_to_percent(raw)

    @property
    def is_on(self) -> bool | None:
        percent = self._percent
        return None if percent is None else percent > 0

    @property
    def brightness(self) -> int | None:
        percent = self._percent
        if percent is None:
            return None
        # Report the remembered level while off so Yandex/HA know what to restore.
        return _percent_to_ha(percent if percent > 0 else (self.coordinator.last_brightness or 100))

    async def async_turn_on(self, **kwargs: Any) -> None:
        if ATTR_BRIGHTNESS in kwargs:
            ha_value = max(1, min(255, int(kwargs[ATTR_BRIGHTNESS])))
            percent = max(1, min(100, round(ha_value * 100 / 255)))
        else:
            percent = self.coordinator.last_brightness or 100
        self.coordinator.last_brightness = percent
        await self.coordinator.api.set_brightness(percent)
        await self.coordinator.async_request_refresh()

    async def async_turn_off(self, **kwargs: Any) -> None:
        percent = self._percent
        if percent is not None and percent > 0:
            self.coordinator.last_brightness = percent
        await self.coordinator.api.set_brightness(0)
        await self.coordinator.async_request_refresh()
