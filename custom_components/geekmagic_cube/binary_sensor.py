"""Binary sensors for GeekMagic Cube."""
from __future__ import annotations

from homeassistant.components.binary_sensor import BinarySensorEntity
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
    async_add_entities([GeekMagicNightModeBinarySensor(coordinator, entry.entry_id)])


class GeekMagicNightModeBinarySensor(GeekMagicEntity, BinarySensorEntity):
    """Night mode enabled state."""

    _attr_name = "Night mode enabled"
    _attr_icon = "mdi:weather-night"

    def __init__(self, coordinator: GeekMagicCoordinator, entry_id: str) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry_id}_night_mode_enabled"

    @property
    def is_on(self) -> bool | None:
        night = (self.coordinator.data or {}).get("night", {})
        val = night.get("en")
        try:
            return int(val) == 1
        except (TypeError, ValueError):
            return None
