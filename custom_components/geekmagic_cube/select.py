"""Select entities for GeekMagic Cube."""
from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import APP_NAMES, APP_OPTIONS, DOMAIN
from .coordinator import GeekMagicCoordinator
from .entity import GeekMagicEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator: GeekMagicCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([GeekMagicAppSelect(coordinator, entry.entry_id)])


class GeekMagicAppSelect(GeekMagicEntity, SelectEntity):
    """Select active app/screen."""

    _attr_name = "Screen"
    _attr_icon = "mdi:monitor-dashboard"
    _attr_options = list(APP_OPTIONS.keys())

    def __init__(self, coordinator: GeekMagicCoordinator, entry_id: str) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry_id}_screen"

    @property
    def current_option(self) -> str | None:
        raw = (self.coordinator.data or {}).get("app", {}).get("theme")
        try:
            return APP_NAMES.get(int(raw))
        except (TypeError, ValueError):
            return None

    async def async_select_option(self, option: str) -> None:
        app = APP_OPTIONS[option]
        await self.coordinator.api.set_app(app)
        await self.coordinator.async_request_refresh()
