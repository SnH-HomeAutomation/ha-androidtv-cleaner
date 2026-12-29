"""Android TV Cleaner: debloat apps and switch the home launcher on any real Android TV /
Google TV device, straight from Home Assistant -- no companion app on the TV required, just
Network (ADB) debugging turned on once in Developer options.
"""
from __future__ import annotations

from pathlib import Path

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, CONF_PORT, Platform
from homeassistant.core import HomeAssistant

from .adb_client import AndroidTvAdbClient
from .const import DOMAIN
from .coordinator import AndroidTvCoordinator

PLATFORMS = [Platform.SWITCH, Platform.BUTTON, Platform.SENSOR, Platform.SELECT, Platform.TEXT]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    adbkey_path = str(Path(hass.config.path(".storage")) / f"{DOMAIN}_adbkey")
    client = AndroidTvAdbClient(entry.data[CONF_HOST], entry.data[CONF_PORT], adbkey_path)
    await client.connect()

    coordinator = AndroidTvCoordinator(hass, entry, client)
    await coordinator.async_config_entry_first_refresh()

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unloaded:
        coordinator: AndroidTvCoordinator = hass.data[DOMAIN].pop(entry.entry_id)
        await coordinator.client.close()
    return unloaded
