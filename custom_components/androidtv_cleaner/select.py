"""Optional theme controls for CleanMyTV Home (github.com/wingedpanther/cleanmytv), a free,
separate open-source Android TV launcher. These entities only appear if that specific launcher
is installed on the TV -- there's no generic "reskin any launcher" feature, because the actual
look is that launcher's own code, not something this integration can reach into otherwise.

Anyone can install CleanMyTV Home themselves (it's free, MIT licensed) and get these controls;
nothing here is tied to any particular person's setup.
"""
from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import CLEANMYTV_FONTS, CLEANMYTV_HOME_PACKAGE, CLEANMYTV_ICON_STYLES, CLEANMYTV_TILE_SHAPES, DOMAIN
from .coordinator import AndroidTvCoordinator


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    coordinator: AndroidTvCoordinator = hass.data[DOMAIN][entry.entry_id]
    if not any(a.package == CLEANMYTV_HOME_PACKAGE for a in coordinator.data.apps):
        return  # The optional launcher isn't installed -- no theme entities to offer.

    async_add_entities([
        CleanMyTvThemeSelect(coordinator, entry, "icon_style", "Icon style", CLEANMYTV_ICON_STYLES),
        CleanMyTvThemeSelect(coordinator, entry, "tile_shape", "Tile shape", CLEANMYTV_TILE_SHAPES),
        CleanMyTvThemeSelect(coordinator, entry, "font", "Font", CLEANMYTV_FONTS),
    ])


class CleanMyTvThemeSelect(CoordinatorEntity[AndroidTvCoordinator], SelectEntity):
    """One dropdown for one CleanMyTV Home look setting (its own `HomeConfig` key)."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: AndroidTvCoordinator, entry: ConfigEntry, key: str, name: str, choices: list[str]) -> None:
        super().__init__(coordinator)
        self._entry = entry
        self._key = key
        self._attr_name = name
        self._attr_unique_id = f"{entry.entry_id}_cleanmytv_{key}"
        self._attr_options = choices

    @property
    def device_info(self) -> DeviceInfo:
        return DeviceInfo(identifiers={(DOMAIN, self._entry.entry_id)}, name=self._entry.title)

    @property
    def current_option(self) -> str | None:
        theme = self.coordinator.data.cleanmytv_theme or {}
        return theme.get(self._key)

    async def async_select_option(self, option: str) -> None:
        await self.coordinator.client.set_cleanmytv_theme({self._key: option})
        await self.coordinator.async_request_refresh()
