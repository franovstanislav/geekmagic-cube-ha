"""Number entities for GeekMagic Cube."""
from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import PERCENTAGE
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .coordinator import GeekMagicCoordinator
from .entity import GeekMagicEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator: GeekMagicCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([GeekMagicBrightnessNumber(coordinator, entry.entry_id)])


class GeekMagicBrightnessNumber(GeekMagicEntity, NumberEntity):
    """Brightness control (0-100 as shown in device UI)."""

    _attr_name = "Brightness"
    _attr_icon = "mdi:brightness-percent"
    _attr_native_min_value = 0
    _attr_native_max_value = 100
    _attr_native_step = 1
    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_mode = NumberMode.SLIDER

    def __init__(self, coordinator: GeekMagicCoordinator, entry_id: str) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry_id}_brightness"

    @property
    def native_value(self) -> float | None:
        raw = (self.coordinator.data or {}).get("brightness", {}).get("brt")
        try:
            return max(0, min(100, 255 - int(raw)))
        except (TypeError, ValueError):
            return None

    async def async_set_native_value(self, value: float) -> None:
        await self.coordinator.api.set_brightness(int(value))
        await self.coordinator.async_request_refresh()
