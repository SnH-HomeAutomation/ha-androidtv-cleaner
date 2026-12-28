"""One button per app that can act as a home-screen launcher: press it to make that app the
TV's home screen. Works for the stock launcher, Google's own, or anything else sideloaded --
whichever apps the TV itself reports as able to handle the HOME intent.
"""
from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import AndroidTvCoordinator


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    coordinator: AndroidTvCoordinator = hass.data[DOMAIN][entry.entry_id]
    entities = [
        SetLauncherButton(coordinator, entry, app.package)
        for app in coordinator.data.apps
        if app.is_launcher
    ]
    async_add_entities(entities)


class SetLauncherButton(CoordinatorEntity[AndroidTvCoordinator], ButtonEntity):
    _attr_has_entity_name = True

    def __init__(self, coordinator: AndroidTvCoordinator, entry: ConfigEntry, package: str) -> None:
        super().__init__(coordinator)
        self._entry = entry
        self._package = package
        self._attr_unique_id = f"{entry.entry_id}_set_home_{package}"
        self._attr_name = f"Set home: {package}"

    @property
    def device_info(self) -> DeviceInfo:
        return DeviceInfo(identifiers={(DOMAIN, self._entry.entry_id)}, name=self._entry.title)

    async def async_press(self) -> None:
        await self.coordinator.client.set_home_launcher(self._package)
        await self.coordinator.async_request_refresh()
