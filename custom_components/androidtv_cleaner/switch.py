"""One switch per non-core installed app: on means enabled/visible on the TV, off disables it.

The app list is read from the TV itself at startup, not hardcoded -- works the same whether the
TV has 20 apps or 200, and whatever brand it happens to be.
"""
from __future__ import annotations

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, is_core_package
from .coordinator import AndroidTvCoordinator


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    coordinator: AndroidTvCoordinator = hass.data[DOMAIN][entry.entry_id]
    entities = [
        AppSwitch(coordinator, entry, app.package)
        for app in coordinator.data.apps
        if not is_core_package(app.package)
    ]
    async_add_entities(entities)


class AppSwitch(CoordinatorEntity[AndroidTvCoordinator], SwitchEntity):
    """Enable/disable one app on the TV. Never offered for a core system package -- see
    const.is_core_package, the same guard the cleanyourtv project's own tools use, ported with
    credit rather than re-derived from scratch."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: AndroidTvCoordinator, entry: ConfigEntry, package: str) -> None:
        super().__init__(coordinator)
        self._entry = entry
        self._package = package
        self._attr_unique_id = f"{entry.entry_id}_{package}"
        self._attr_name = package

    @property
    def device_info(self) -> DeviceInfo:
        return DeviceInfo(identifiers={(DOMAIN, self._entry.entry_id)}, name=self._entry.title)

    @property
    def is_on(self) -> bool:
        app = next((a for a in self.coordinator.data.apps if a.package == self._package), None)
        return bool(app and app.enabled)

    async def async_turn_on(self, **kwargs) -> None:
        await self.coordinator.client.set_app_enabled(self._package, True)
        await self.coordinator.async_request_refresh()

    async def async_turn_off(self, **kwargs) -> None:
        await self.coordinator.client.set_app_enabled(self._package, False)
        await self.coordinator.async_request_refresh()
