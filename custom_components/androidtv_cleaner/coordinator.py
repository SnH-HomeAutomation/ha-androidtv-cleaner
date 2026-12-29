"""Polls one Android TV's installed apps and current launcher."""
from __future__ import annotations

import logging
from dataclasses import dataclass

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from datetime import timedelta

from .adb_client import AndroidTvAdbClient, AppInfo
from .const import CLEANMYTV_HOME_PACKAGE, DOMAIN

_LOGGER = logging.getLogger(__name__)

UPDATE_INTERVAL = timedelta(minutes=5)


@dataclass
class AndroidTvData:
    model: str
    manufacturer: str
    current_launcher: str | None
    apps: list[AppInfo]
    # None when CleanMyTV Home isn't installed at all; an empty dict if it's installed but didn't
    # answer (e.g. mid-update); otherwise its real current settings.
    cleanmytv_theme: dict | None = None


class AndroidTvCoordinator(DataUpdateCoordinator[AndroidTvData]):
    """Keeps one TV's app list and current launcher in sync, polled every few minutes."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, client: AndroidTvAdbClient) -> None:
        super().__init__(hass, _LOGGER, name=DOMAIN, update_interval=UPDATE_INTERVAL)
        self.entry = entry
        self.client = client

    async def _async_update_data(self) -> AndroidTvData:
        try:
            model = await self.client.get_model()
            manufacturer = await self.client.get_manufacturer()
            launcher = await self.client.get_current_launcher()
            apps = await self.client.list_apps()
        except Exception as err:  # noqa: BLE001 -- adb-shell raises several distinct exception types
            raise UpdateFailed(f"Could not reach the TV: {err}") from err

        theme = None
        if any(a.package == CLEANMYTV_HOME_PACKAGE for a in apps):
            try:
                theme = await self.client.get_cleanmytv_theme() or {}
            except Exception:  # noqa: BLE001 -- optional feature, never fail setup over it
                _LOGGER.debug("CleanMyTV Home is installed but didn't answer its config provider")
                theme = {}

        return AndroidTvData(
            model=model, manufacturer=manufacturer, current_launcher=launcher, apps=apps, cleanmytv_theme=theme
        )
