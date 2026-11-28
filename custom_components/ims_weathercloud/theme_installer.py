"""Custom weather icons: serve the bundled SVGs and manage one owned theme file.

The integration only ever writes, and only ever deletes, its own file
``<config>/themes/weather_animation_icons.yaml``. It never edits any other
theme file. Users who want the icons inside a theme of their own get the
lines to paste, in the notification and in the README.
"""
from __future__ import annotations

import logging
import os

from homeassistant.components import persistent_notification
from homeassistant.components.http import StaticPathConfig
from homeassistant.core import HomeAssistant
from homeassistant.helpers import issue_registry as ir

from .const import (
    DOMAIN,
    ICONS_DIRNAME,
    ICONS_URL,
    PROFILE_URL,
    THEME_FILE,
    THEME_NAME,
    WEATHER_ICON_MAP,
)

_LOGGER = logging.getLogger(__name__)
_STATIC_KEY = "_icons_static_registered"
_ISSUE_THEMES_NOT_LOADED = "themes_not_loaded"
_NOTIFY_ID = "ims_weathercloud_custom_icons"

# First line of the file we write. A file without it is not ours and is
# never overwritten or deleted.
OWNER_MARKER = "# Managed by IMS + Weathercloud - this file is created and removed automatically."

_NOTIFY = {
    "he": {
        "title": "אייקוני מזג אוויר - IMS + Weathercloud",
        "created": (
            "אייקוני מזג האוויר המותאמים מוכנים בערכת הנושא **{theme}**.\n\n"
            "כדי להפעיל, יש לפתוח את הפרופיל שלך ולבחור את ערכת הנושא:\n\n{url}\n\n"
            "בחירת ערכת נושא נעשית על ידי המשתמש וניתן להגדירה רק שם.\n\n"
            "כדי להשתמש באייקונים בתוך ערכת נושא משלך, יש להעתיק את השורות "
            "הבאות אל תוך ערכת הנושא (ההרחבה לא משנה את קובצי ערכות הנושא שלך):\n\n"
            "```yaml\n{lines}\n```"
        ),
    },
    "en": {
        "title": "IMS + Weathercloud icons",
        "created": (
            "Custom weather icons are ready in the **{theme}** theme.\n\n"
            "To enable them, open your profile and select the theme:\n\n{url}\n\n"
            "Theme selection is per-user and can only be set there.\n\n"
            "To use the icons in a theme of your own, paste these lines into it "
            "(the integration does not modify your theme files):\n\n"
            "```yaml\n{lines}\n```"
        ),
    },
}


def _lang(hass: HomeAssistant) -> str:
    return "he" if str(hass.config.language or "").lower().startswith("he") else "en"


# --- serving the bundled icons ------------------------------------------
async def async_register_icon_path(hass: HomeAssistant) -> None:
    store = hass.data.setdefault(DOMAIN, {})
    if store.get(_STATIC_KEY):
        return
    icons_dir = os.path.join(os.path.dirname(__file__), ICONS_DIRNAME)
    await hass.http.async_register_static_paths(
        [StaticPathConfig(ICONS_URL, icons_dir, True)]
    )
    store[_STATIC_KEY] = True
    _LOGGER.debug("Serving weather icons from %s at %s", icons_dir, ICONS_URL)


# --- file content --------------------------------------------------------
def icon_lines(indent: str = "  ") -> list[str]:
    """The theme variables for the icons, for our file or for pasting."""
    return [
        f'{indent}weather-icon-{key}: url("{ICONS_URL}/{fname}")'
        for key, fname in WEATHER_ICON_MAP.items()
    ]


def _theme_content() -> str:
    return "\n".join([OWNER_MARKER, f"{THEME_NAME}:", *icon_lines("  ")]) + "\n"


def _theme_path(config_dir: str) -> str:
    return os.path.join(config_dir, "themes", THEME_FILE)


def _read(path: str) -> str | None:
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except OSError:
        return None


def _is_owned(content: str | None) -> bool:
    if content is None:
        return False
    if content.startswith(OWNER_MARKER):
        return True
    # Files written by versions up to 1.2.1 had the marker as the theme's
    # first inner line instead.
    lines = content.splitlines()
    return (
        len(lines) >= 2
        and lines[0].strip() == f"{THEME_NAME}:"
        and "managed by IMS + Weathercloud" in lines[1]
    )


# --- blocking file work (run in the executor) ---------------------------
def _themes_config_loaded(config_dir: str) -> bool:
    """Read-only check that configuration.yaml loads a themes folder."""
    content = _read(os.path.join(config_dir, "configuration.yaml"))
    if content is None:
        return False
    in_frontend = False
    for line in content.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if not line[0].isspace():
            in_frontend = line.rstrip().startswith("frontend:")
            continue
        if in_frontend and stripped.startswith("themes:"):
            return True
    return False


def _write_owned_theme(config_dir: str) -> bool:
    """Write our theme file. Returns True if the file was written or changed.

    A file at that path that we did not create is left alone.
    """
    path = _theme_path(config_dir)
    current = _read(path)
    if current is not None and not _is_owned(current):
        _LOGGER.warning(
            "%s exists and was not created by this integration; leaving it unchanged",
            path,
        )
        return False
    wanted = _theme_content()
    if current == wanted:
        return False
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(wanted)
    return True


def _remove_owned_theme(config_dir: str) -> bool:
    """Delete our theme file, only if we created it. Returns True if deleted."""
    path = _theme_path(config_dir)
    if not _is_owned(_read(path)):
        return False
    try:
        os.remove(path)
    except FileNotFoundError:
        return False
    return True


# --- HA orchestration ----------------------------------------------------
async def _reload_themes(hass: HomeAssistant) -> None:
    if hass.services.has_service("frontend", "reload_themes"):
        hass.async_create_task(
            hass.services.async_call("frontend", "reload_themes", {}, blocking=False)
        )


async def async_check_themes_config(hass: HomeAssistant) -> bool:
    ok = await hass.async_add_executor_job(
        _themes_config_loaded, hass.config.config_dir
    )
    if ok:
        ir.async_delete_issue(hass, DOMAIN, _ISSUE_THEMES_NOT_LOADED)
    else:
        ir.async_create_issue(
            hass, DOMAIN, _ISSUE_THEMES_NOT_LOADED,
            is_fixable=False, severity=ir.IssueSeverity.WARNING,
            translation_key=_ISSUE_THEMES_NOT_LOADED,
        )
    return ok


async def async_apply_icons(hass: HomeAssistant, *, notify: bool = True) -> None:
    """Create or refresh the integration-owned theme file."""
    await async_check_themes_config(hass)
    changed = await hass.async_add_executor_job(
        _write_owned_theme, hass.config.config_dir
    )
    if not changed:
        return
    await _reload_themes(hass)
    if notify:
        _notify(hass)


async def async_remove_icons(hass: HomeAssistant) -> None:
    """Remove the integration-owned theme file (if we wrote it)."""
    removed = await hass.async_add_executor_job(
        _remove_owned_theme, hass.config.config_dir
    )
    if removed:
        await _reload_themes(hass)
    persistent_notification.async_dismiss(hass, _NOTIFY_ID)
    ir.async_delete_issue(hass, DOMAIN, _ISSUE_THEMES_NOT_LOADED)


# --- notification --------------------------------------------------------
def _notify(hass: HomeAssistant) -> None:
    strings = _NOTIFY[_lang(hass)]
    body = strings["created"].format(
        theme=THEME_NAME, url=PROFILE_URL, lines="\n".join(icon_lines("  "))
    )
    persistent_notification.async_create(
        hass, body, title=strings["title"], notification_id=_NOTIFY_ID
    )
