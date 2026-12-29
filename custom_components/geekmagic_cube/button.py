"""Buttons for GeekMagic Cube."""
from __future__ import annotations

from dataclasses import dataclass

from homeassistant.components.button import ButtonEntity, ButtonEntityDescription
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .coordinator import GeekMagicCoordinator
from .entity import GeekMagicEntity


@dataclass(frozen=True, kw_only=True)
class GeekMagicButtonDescription(ButtonEntityDescription):
    action: str


BUTTONS: tuple[GeekMagicButtonDescription, ...] = (
    GeekMagicButtonDescription(key="turn_off", name="Turn off screen", icon="mdi:power-off", action="turn_off"),
    GeekMagicButtonDescription(key="turn_on", name="Turn on screen", icon="mdi:power", action="turn_on"),
    GeekMagicButtonDescription(key="reboot", name="Reboot device", icon="mdi:restart", action="reboot"),
)


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator: GeekMagicCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(GeekMagicButton(coordinator, desc, entry.entry_id) for desc in BUTTONS)


class GeekMagicButton(GeekMagicEntity, ButtonEntity):
    """A GeekMagic button."""

    entity_description: GeekMagicButtonDescription

    def __init__(self, coordinator: GeekMagicCoordinator, description: GeekMagicButtonDescription, entry_id: str) -> None:
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"{entry_id}_{description.key}"

    async def async_press(self) -> None:
        action = self.entity_description.action
        if action == "turn_off":
            raw = ((self.coordinator.data or {}).get("brightness") or {}).get("brt")
            try:
                current = max(0, min(100, 255 - int(raw)))
            except (TypeError, ValueError):
                current = None
            if current is not None and current > 0:
                self.coordinator.last_brightness = current
            await self.coordinator.api.set_brightness(0)
        elif action == "turn_on":
            target = self.coordinator.last_brightness or 100
            self.coordinator.last_brightness = target
            await self.coordinator.api.set_brightness(target)
        elif action == "reboot":
            await self.coordinator.api.reboot()
            return
        await self.coordinator.async_request_refresh()
