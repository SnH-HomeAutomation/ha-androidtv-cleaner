"""Config flow: just the TV's IP. Works with any real Android TV / Google TV device that has
Network debugging (Developer options) turned on -- not tied to any particular brand or model.
"""
from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.const import CONF_HOST, CONF_NAME, CONF_PORT
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError

from .adb_client import AndroidTvAdbClient
from .const import DEFAULT_NAME, DEFAULT_PORT, DOMAIN

_LOGGER = logging.getLogger(__name__)

STEP_USER_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_HOST): str,
        vol.Optional(CONF_PORT, default=DEFAULT_PORT): int,
        vol.Optional(CONF_NAME, default=DEFAULT_NAME): str,
    }
)


async def _test_connection(hass: HomeAssistant, host: str, port: int) -> str:
    """Connects once to confirm the TV is reachable and ADB debugging is actually on.

    Returns the TV's own model name on success, raises CannotConnect otherwise.
    """
    adbkey_path = str(Path(hass.config.path(".storage")) / f"{DOMAIN}_adbkey")
    client = AndroidTvAdbClient(host, port, adbkey_path)
    try:
        await client.connect()
        model = await client.get_model()
    except Exception as err:  # noqa: BLE001
        raise CannotConnect from err
    finally:
        await client.close()
    return model


class ConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handles the one-screen setup: host, port, a friendly name."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None):
        errors: dict[str, str] = {}
        if user_input is not None:
            await self.async_set_unique_id(f"{user_input[CONF_HOST]}:{user_input[CONF_PORT]}")
            self._abort_if_unique_id_configured()
            try:
                model = await _test_connection(self.hass, user_input[CONF_HOST], user_input[CONF_PORT])
            except CannotConnect:
                errors["base"] = "cannot_connect"
            else:
                title = user_input.get(CONF_NAME) or model or DEFAULT_NAME
                return self.async_create_entry(title=title, data=user_input)

        return self.async_show_form(step_id="user", data_schema=STEP_USER_SCHEMA, errors=errors)


class CannotConnect(HomeAssistantError):
    """Couldn't reach the TV, or Network/ADB debugging isn't turned on."""
