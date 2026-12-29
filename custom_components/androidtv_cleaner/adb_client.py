"""Thin wrapper around adb-shell for the one handful of commands this integration needs.

Uses the pure-Python adb-shell library (no adb binary required on the Home Assistant host) --
the same library Home Assistant's own built-in androidtv integration already depends on, so
there's nothing new to trust here.
"""
from __future__ import annotations

import logging
import re
from dataclasses import dataclass

from adb_shell.adb_device_async import AdbDeviceTcpAsync
from adb_shell.auth.keygen import keygen
from adb_shell.auth.sign_pythonrsa import PythonRSASigner

_LOGGER = logging.getLogger(__name__)

_PACKAGE_RE = re.compile(r"^package:(\S+)$", re.MULTILINE)


@dataclass
class AppInfo:
    """One installed app, as this integration cares about it."""

    package: str
    enabled: bool
    is_launcher: bool


class AndroidTvAdbClient:
    """A single ADB connection to one Android TV, reused across calls."""

    def __init__(self, host: str, port: int, adbkey_path: str) -> None:
        self._host = host
        self._port = port
        self._adbkey_path = adbkey_path
        self._device: AdbDeviceTcpAsync | None = None

    async def connect(self) -> None:
        signer = self._signer()
        self._device = AdbDeviceTcpAsync(self._host, self._port, default_transport_timeout_s=9.0)
        await self._device.connect(rsa_keys=[signer], auth_timeout_s=10.0)

    def _signer(self) -> PythonRSASigner:
        import os

        if not os.path.exists(self._adbkey_path):
            keygen(self._adbkey_path)
        with open(self._adbkey_path) as f:
            priv = f.read()
        with open(self._adbkey_path + ".pub") as f:
            pub = f.read()
        return PythonRSASigner(pub, priv)

    async def close(self) -> None:
        if self._device is not None:
            await self._device.close()

    async def shell(self, command: str) -> str:
        if self._device is None:
            raise RuntimeError("not connected")
        return await self._device.shell(command)

    async def get_model(self) -> str:
        return (await self.shell("getprop ro.product.model")).strip()

    async def get_manufacturer(self) -> str:
        return (await self.shell("getprop ro.product.manufacturer")).strip()

    async def get_current_launcher(self) -> str | None:
        out = await self.shell(
            "cmd package resolve-activity --brief -a android.intent.action.MAIN "
            "-c android.intent.category.HOME"
        )
        lines = [l.strip() for l in out.splitlines() if l.strip()]
        return lines[-1] if lines else None

    async def list_apps(self) -> list[AppInfo]:
        """Every third-party (user-installed or user-visible) app, enabled or not."""
        enabled_out = await self.shell("pm list packages -3")
        disabled_out = await self.shell("pm list packages -3 -d")
        enabled = set(_PACKAGE_RE.findall(enabled_out))
        disabled = set(_PACKAGE_RE.findall(disabled_out))
        launcher_out = await self.shell(
            "cmd package query-activities --brief -a android.intent.action.MAIN "
            "-c android.intent.category.HOME"
        )
        launcher_pkgs = {line.strip().split("/")[0] for line in launcher_out.splitlines() if "/" in line}
        apps = []
        for pkg in sorted(enabled | disabled):
            apps.append(AppInfo(package=pkg, enabled=pkg in enabled, is_launcher=pkg in launcher_pkgs))
        return apps

    async def set_app_enabled(self, package: str, enabled: bool) -> None:
        action = "enable" if enabled else "disable-user"
        await self.shell(f"pm {action} --user 0 {package}")

    async def set_home_launcher(self, package: str, activity: str = ".MainActivity") -> None:
        # Find the real main activity if the caller's guess is wrong -- most launchers do use
        # .MainActivity, but not all.
        out = await self.shell(
            f"cmd package resolve-activity --brief -a android.intent.action.MAIN "
            f"-c android.intent.category.HOME {package}"
        )
        lines = [l.strip() for l in out.splitlines() if "/" in l]
        component = lines[-1] if lines else f"{package}/{activity}"
        await self.shell(f"cmd package set-home-activity --user 0 {component}")
