"""Shared constants for the Android TV Cleaner integration."""
import re

DOMAIN = "androidtv_cleaner"

CONF_HOST = "host"
CONF_PORT = "port"
CONF_ADBKEY = "adbkey"

DEFAULT_PORT = 5555
DEFAULT_NAME = "Android TV"

# Packages that keep the TV itself bootable or connected -- disabling one of these can leave a
# TV unable to boot or reachable only by a factory reset. Ported from the open-source
# cleanyourtv project (github.com/Gathin23/cleanyourtv, MIT), whose recovery.py/disable.sh carry
# the exact same guard, refined across real user reports on hundreds of real TV models. Never
# overridden, regardless of what a user asks to disable -- this is the one thing this
# integration refuses to do even on request.
CORE_PACKAGE_RE = re.compile(
    r"^(android|android\.ext\.(services|shared)|"
    r"com\.(google\.)?android\.sdksandbox|"
    r"com\.android\.location\.fused|com\.android\.systemui|com\.android\.shell|"
    r"com\.android\.phone|com\.android\.settings|com\.android\.tv\.settings|"
    r"com\.(google\.)?android\.(permissioncontroller|packageinstaller|ext\.services|ext\.shared|modulemetadata)|"
    r"com\.google\.android\.overlay\.modules.*|"
    r"com\.android\.providers\..*|"
    r"com\.cltv\.mal|com\.mediatek\.(tis|tv\.service|tv\.agent))$"
)
# A handful of providers are safe even though the pattern above would otherwise catch them.
CORE_PACKAGE_SAFE_RE = re.compile(
    r"^com\.android\.providers\.(calendar|contacts|userdictionary|blockednumber)$"
)


def is_core_package(package: str) -> bool:
    """Whether disabling this package risks the TV not booting or losing network -- never allowed."""
    return bool(CORE_PACKAGE_RE.match(package)) and not bool(CORE_PACKAGE_SAFE_RE.match(package))


# Known stock/Google launchers -- used to offer "switch back to the TV's own launcher" without
# the user needing to know its package name.
KNOWN_STOCK_LAUNCHERS = [
    "com.google.android.tvlauncher",
    "com.google.android.apps.tv.launcherx",
    "com.google.android.leanbacklauncher",
    "com.mitv.tvhome",
    "com.droidlogic.mboxlauncher",
]

# CleanMyTV Home (github.com/wingedpanther/cleanmytv, MIT) -- a free, separate open-source
# launcher. If it's installed, it exposes its own look/theme settings through a content
# provider at this URI, which is what the optional theme controls (select.py) talk to. Nothing
# about this is specific to any one person's TV -- anyone can install that launcher themselves
# and get the same controls.
CLEANMYTV_HOME_PACKAGE = "io.github.wingedpanther.cleanmytv.home"
CLEANMYTV_HOME_CONFIG_URI = f"content://{CLEANMYTV_HOME_PACKAGE}.config"

# The subset of CleanMyTV Home's own settings this integration exposes as selectable options.
# Values and meaning straight from that project's own HomeConfig type.
CLEANMYTV_ICON_STYLES = ["banner", "colour", "mono", "duo"]
CLEANMYTV_TILE_SHAPES = ["wide", "square", "squircle", "round"]
CLEANMYTV_FONTS = ["default", "condensed", "serif", "casual"]
