"""Shared entity helpers for GeekMagic Cube."""
from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import GeekMagicCoordinator


class GeekMagicEntity(CoordinatorEntity[GeekMagicCoordinator]):
    """Base entity for GeekMagic Cube."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: GeekMagicCoordinator) -> None:
        super().__init__(coordinator)
        version = coordinator.data.get("version", {}) if coordinator.data else {}
        model = version.get("m", "GeekMagic Cube")
        fw = version.get("v")
        host = coordinator.api.host.replace("http://", "").replace("https://", "")
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, host)},
            manufacturer="GeekMagic",
            model=model,
            name=f"GeekMagic Cube ({host})",
            sw_version=fw,
            configuration_url=coordinator.api.host,
        )
