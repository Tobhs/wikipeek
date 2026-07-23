"""Sensor platform for Wikipeek."""

from __future__ import annotations

from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import ATTRIBUTION, DOMAIN
from .coordinator import WikipeekCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the single Wikipeek sensor."""
    coordinator: WikipeekCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([WikipeekSensor(coordinator, entry)])


class WikipeekSensor(CoordinatorEntity[WikipeekCoordinator], SensorEntity):
    """Shows the current article title; details live in the attributes."""

    _attr_has_entity_name = True
    _attr_name = None  # entity takes the device (integration) name
    _attr_icon = "mdi:book-open-page-variant"
    _attr_attribution = ATTRIBUTION

    def __init__(
        self, coordinator: WikipeekCoordinator, entry: ConfigEntry
    ) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.entry_id}_article"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=entry.title,
            manufacturer="Wikipeek",
            model="Wikipedia article widget",
        )

    @property
    def native_value(self) -> str | None:
        data = self.coordinator.data or {}
        return data.get("title")

    @property
    def entity_picture(self) -> str | None:
        # Lets standard HA cards show the article thumbnail.
        return (self.coordinator.data or {}).get("image")

    @property
    def extra_state_attributes(self) -> dict:
        data = self.coordinator.data or {}
        attrs = {
            "summary": data.get("summary"),
            "description": data.get("description"),
            "url": data.get("url"),
            "image": data.get("image"),
            "mode": data.get("mode"),
            "modes": self.coordinator.modes,
            "language": data.get("language"),
        }
        if data.get("year") is not None:
            attrs["year"] = data.get("year")
        return attrs
