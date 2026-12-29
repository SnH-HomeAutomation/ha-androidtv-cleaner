"""Accent colour control for CleanMyTV Home -- see select.py for why this is conditional on
that specific (optional, free, separate) launcher being installed."""
from __future__ import annotations

import re

from homeassistant.components.text import TextEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import CLEANMYTV_HOME_PACKAGE, DOMAIN
from .coordinator import AndroidTvCoordinator

_HEX_COLOR_RE = re.compile(r"^#[0-9A-Fa-f]{6}$")


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    coordinator: AndroidTvCoordinator = hass.data[DOMAIN][entry.entry_id]
    if not any(a.package == CLEANMYTV_HOME_PACKAGE for a in coordinator.data.apps):
        return
    async_add_entities([CleanMyTvAccentColor(coordinator, entry)])


class CleanMyTvAccentColor(CoordinatorEntity[AndroidTvCoordinator], TextEntity):
    """A plain #RRGGBB hex value -- the launcher recolours its focus highlight, icons, and
    clock to it. Rejects anything that isn't a real hex colour rather than sending the launcher
    a value it would just ignore."""

    _attr_has_entity_name = True
    _attr_name = "Accent color"
    _attr_pattern = r"^#[0-9A-Fa-f]{6}$"
    _attr_native_min = 7
    _attr_native_max = 7

    def __init__(self, coordinator: AndroidTvCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._entry = entry
        self._attr_unique_id = f"{entry.entry_id}_cleanmytv_accent"

    @property
    def device_info(self) -> DeviceInfo:
        return DeviceInfo(identifiers={(DOMAIN, self._entry.entry_id)}, name=self._entry.title)

    @property
    def native_value(self) -> str | None:
        theme = self.coordinator.data.cleanmytv_theme or {}
        return theme.get("accent")

    async def async_set_value(self, value: str) -> None:
        if not _HEX_COLOR_RE.match(value):
            raise ValueError(f"'{value}' isn't a #RRGGBB colour")
        await self.coordinator.client.set_cleanmytv_theme({"accent": value})
        await self.coordinator.async_request_refresh()
