"""Sensors for GeekMagic Cube."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable

from homeassistant.components.sensor import SensorEntity, SensorEntityDescription
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import PERCENTAGE, UnitOfInformation, UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import APP_NAMES, DOMAIN
from .coordinator import GeekMagicCoordinator
from .entity import GeekMagicEntity


def _get(d: dict[str, Any], *path: str, default: Any = None) -> Any:
    cur: Any = d
    for p in path:
        if not isinstance(cur, dict) or p not in cur:
            return default
        cur = cur[p]
    return cur


def _to_int(v: Any) -> int | None:
    try:
        return int(v)
    except (TypeError, ValueError):
        return None


@dataclass(frozen=True, kw_only=True)
class GeekMagicSensorDescription(SensorEntityDescription):
    value_fn: Callable[[dict[str, Any]], Any]


SENSORS: tuple[GeekMagicSensorDescription, ...] = (
    GeekMagicSensorDescription(
        key="model",
        name="Model",
        icon="mdi:cube-outline",
        value_fn=lambda d: _get(d, "version", "m"),
    ),
    GeekMagicSensorDescription(
        key="firmware",
        name="Firmware",
        icon="mdi:chip",
        value_fn=lambda d: _get(d, "version", "v"),
    ),
    GeekMagicSensorDescription(
        key="app",
        name="Current app",
        icon="mdi:apps-box",
        value_fn=lambda d: APP_NAMES.get(_to_int(_get(d, "app", "theme")), "unknown"),
    ),
    GeekMagicSensorDescription(
        key="brightness_raw",
        name="Brightness raw",
        icon="mdi:brightness-6",
        value_fn=lambda d: _to_int(_get(d, "brightness", "brt")),
    ),
    GeekMagicSensorDescription(
        key="brightness",
        name="Brightness",
        icon="mdi:brightness-percent",
        native_unit_of_measurement=PERCENTAGE,
        value_fn=lambda d: (None if (rv := _to_int(_get(d, "brightness", "brt"))) is None else max(0, min(100, 255 - rv))),
    ),
    GeekMagicSensorDescription(
        key="storage_free",
        name="Storage free",
        icon="mdi:harddisk",
        native_unit_of_measurement=UnitOfInformation.KILOBYTES,
        value_fn=lambda d: (None if (v := _to_int(_get(d, "space", "free"))) is None else round(v / 1024, 1)),
    ),
    GeekMagicSensorDescription(
        key="storage_total",
        name="Storage total",
        icon="mdi:harddisk",
        native_unit_of_measurement=UnitOfInformation.MEGABYTES,
        value_fn=lambda d: (None if (v := _to_int(_get(d, "space", "total"))) is None else round(v / 1024 / 1024, 2)),
    ),
    GeekMagicSensorDescription(
        key="night_start",
        name="Night mode start hour",
        icon="mdi:clock-start",
        value_fn=lambda d: _to_int(_get(d, "night", "t1")),
    ),
    GeekMagicSensorDescription(
        key="night_end",
        name="Night mode end hour",
        icon="mdi:clock-end",
        value_fn=lambda d: _to_int(_get(d, "night", "t2")),
    ),
    GeekMagicSensorDescription(
        key="night_brightness",
        name="Night brightness",
        icon="mdi:brightness-4",
        native_unit_of_measurement=PERCENTAGE,
        value_fn=lambda d: (None if (rv := _to_int(_get(d, "night", "b2"))) is None else max(0, min(100, 255 - rv))),
    ),
    GeekMagicSensorDescription(
        key="weather_city",
        name="Weather city",
        icon="mdi:map-marker",
        value_fn=lambda d: _get(d, "city", "ct1") or _get(d, "city", "cd1"),
    ),
    GeekMagicSensorDescription(
        key="monitor_ip",
        name="Monitor host IP",
        icon="mdi:ip-network",
        value_fn=lambda d: _get(d, "monitor", "ip"),
    ),
    GeekMagicSensorDescription(
        key="monitor_interval",
        name="Monitor interval",
        icon="mdi:timer-outline",
        native_unit_of_measurement=UnitOfTime.SECONDS,
        value_fn=lambda d: _to_int(_get(d, "monitor", "m_i")),
    ),
    GeekMagicSensorDescription(
        key="coin_1",
        name="Coin 1",
        icon="mdi:bitcoin",
        value_fn=lambda d: _get(d, "coin", "cin0"),
    ),
    GeekMagicSensorDescription(
        key="stock_1",
        name="Stock 1",
        icon="mdi:chart-line",
        value_fn=lambda d: _get(d, "stock", "c0"),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator: GeekMagicCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(GeekMagicSensor(coordinator, desc, entry.entry_id) for desc in SENSORS)


class GeekMagicSensor(GeekMagicEntity, SensorEntity):
    """Representation of a GeekMagic sensor."""

    entity_description: GeekMagicSensorDescription

    def __init__(self, coordinator: GeekMagicCoordinator, description: GeekMagicSensorDescription, entry_id: str) -> None:
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"{entry_id}_{description.key}"

    @property
    def native_value(self) -> Any:
        data = self.coordinator.data or {}
        return self.entity_description.value_fn(data)
