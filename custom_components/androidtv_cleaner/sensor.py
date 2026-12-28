"""A couple of read-only diagnostic sensors: what the TV reports as its model, and which app is
currently the home launcher (handy to confirm a button press above actually took)."""
from __future__ import annotations

from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo, EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import AndroidTvCoordinator


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    coordinator: AndroidTvCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([
        CurrentLauncherSensor(coordinator, entry),
        AppCountSensor(coordinator, entry),
    ])


class _BaseSensor(CoordinatorEntity[AndroidTvCoordinator], SensorEntity):
    _attr_has_entity_name = True
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator: AndroidTvCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._entry = entry

    @property
    def device_info(self) -> DeviceInfo:
        return DeviceInfo(
            identifiers={(DOMAIN, self._entry.entry_id)},
            name=self._entry.title,
            model=self.coordinator.data.model,
            manufacturer=self.coordinator.data.manufacturer,
        )


class CurrentLauncherSensor(_BaseSensor):
    _attr_name = "Current launcher"

    def __init__(self, coordinator: AndroidTvCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_current_launcher"

    @property
    def native_value(self) -> str | None:
        return self.coordinator.data.current_launcher


class AppCountSensor(_BaseSensor):
    _attr_name = "Enabled apps"

    def __init__(self, coordinator: AndroidTvCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_enabled_app_count"

    @property
    def native_value(self) -> int:
        return sum(1 for a in self.coordinator.data.apps if a.enabled)
