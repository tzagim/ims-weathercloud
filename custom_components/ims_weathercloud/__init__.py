"""IMS + Weathercloud merged integration."""
from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import (
    CONF_CITY,
    CONF_CUSTOM_ICONS,
    CONF_IMS_INTERVAL,
    CONF_LANGUAGE,
    CONF_STATION_LOCATION,
    CONF_WC_DEVICE_ID,
    CONF_WC_INTERVAL,
    CONF_WC_PASSWORD,
    CONF_WC_USERNAME,
    DOMAIN,
    PLATFORMS,
)
from .coordinator import ImsWeathercloudCoordinator
from .dependency_logging import remove_dependency_logging, setup_dependency_logging
from .theme_installer import (
    async_apply_icons,
    async_register_icon_path,
    async_remove_icons,
)

_RELOAD_KEYS = (
    CONF_CITY,
    CONF_LANGUAGE,
    CONF_WC_DEVICE_ID,
    CONF_WC_USERNAME,
    CONF_WC_PASSWORD,
    CONF_IMS_INTERVAL,
    CONF_WC_INTERVAL,
    CONF_STATION_LOCATION,
)


def _reload_signature(entry: ConfigEntry) -> tuple:
    merged = {**entry.data, **entry.options}
    return tuple(merged.get(key) for key in _RELOAD_KEYS)


def _icons_on(entry: ConfigEntry) -> bool:
    return bool(
        entry.options.get(CONF_CUSTOM_ICONS, entry.data.get(CONF_CUSTOM_ICONS, False))
    )


def _icons_used_elsewhere(hass: HomeAssistant, entry_id: str) -> bool:
    """True if another entry of this integration still wants the icon theme."""
    return any(
        _icons_on(other)
        for other in hass.config_entries.async_entries(DOMAIN)
        if other.entry_id != entry_id
    )


async def _async_apply_icons_state(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Create/refresh the owned icon theme file when the option is on.

    Nothing is touched on disk when the option is off; the file is removed
    only when the user turns the option off or deletes the entry.
    """
    if _icons_on(entry):
        await async_apply_icons(hass)


async def _async_remove_icons_if_unused(hass: HomeAssistant, entry_id: str) -> None:
    if not _icons_used_elsewhere(hass, entry_id):
        await async_remove_icons(hass)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up from a config entry."""
    # Quiet the weatheril Loguru flood before the first fetch runs.
    setup_dependency_logging(entry.entry_id)

    coordinator = ImsWeathercloudCoordinator(hass, entry)
    # Registered before the first refresh so the HTTP session is also closed
    # when setup fails.
    entry.async_on_unload(coordinator.async_close_weathercloud)
    try:
        await coordinator.async_config_entry_first_refresh()
    except Exception:
        remove_dependency_logging(entry.entry_id)
        raise

    store = hass.data.setdefault(DOMAIN, {})
    store[entry.entry_id] = coordinator
    store[f"{entry.entry_id}_sig"] = _reload_signature(entry)
    store[f"{entry.entry_id}_icons"] = _icons_on(entry)

    await async_register_icon_path(hass)
    entry.async_create_background_task(
        hass, _async_apply_icons_state(hass, entry), "ims_wc_apply_icons"
    )

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_async_update_listener))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        store = hass.data[DOMAIN]
        store.pop(entry.entry_id, None)
        store.pop(f"{entry.entry_id}_sig", None)
        store.pop(f"{entry.entry_id}_icons", None)
        remove_dependency_logging(entry.entry_id)
    return unload_ok


async def async_remove_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Entry deleted: remove the icon theme file we created, if nothing else uses it."""
    if _icons_on(entry):
        await _async_remove_icons_if_unused(hass, entry.entry_id)


async def _async_update_listener(hass: HomeAssistant, entry: ConfigEntry) -> None:
    store = hass.data.get(DOMAIN, {})
    old_sig = store.get(f"{entry.entry_id}_sig")
    new_sig = _reload_signature(entry)
    was_on = store.get(f"{entry.entry_id}_icons", False)
    now_on = _icons_on(entry)
    store[f"{entry.entry_id}_icons"] = now_on

    # The user just turned the icons off: this is the only time (besides
    # deleting the entry) that the owned theme file is removed.
    if was_on and not now_on:
        await _async_remove_icons_if_unused(hass, entry.entry_id)

    if new_sig != old_sig:
        await hass.config_entries.async_reload(entry.entry_id)
        return

    if now_on and not was_on:
        entry.async_create_background_task(
            hass, _async_apply_icons_state(hass, entry), "ims_wc_apply_icons"
        )
