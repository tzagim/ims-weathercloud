"""Custom icons: the integration only writes and deletes its own theme file."""
from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.ims_weathercloud import theme_installer as ti
from custom_components.ims_weathercloud.const import (
    CONF_CITY,
    CONF_CUSTOM_ICONS,
    CONF_LANGUAGE,
    DOMAIN,
    THEME_FILE,
    THEME_NAME,
)

PKG = "custom_components.ims_weathercloud"

IMS_CURRENT = SimpleNamespace(
    temperature=18.0, feels_like=17.0, humidity=70, wind_speed=10.0,
    gust_speed=15.0, wind_direction_id=13, rain=0.0, rain_chance=0.1,
    u_v_index=2, due_point_temp=12.0, pm10=20.0, weather_code="1250",
    forecast_time=None, location="Tel Aviv",
)


# --- pure file logic -----------------------------------------------------
def _path(config_dir: Path) -> Path:
    return config_dir / "themes" / THEME_FILE


def test_write_creates_owned_file(tmp_path: Path) -> None:
    assert ti._write_owned_theme(str(tmp_path)) is True
    content = _path(tmp_path).read_text("utf-8")
    assert content.startswith(ti.OWNER_MARKER)
    assert f"\n{THEME_NAME}:\n" in content
    # Second run: already current, nothing written.
    assert ti._write_owned_theme(str(tmp_path)) is False


def test_foreign_file_is_never_touched(tmp_path: Path) -> None:
    path = _path(tmp_path)
    path.parent.mkdir()
    path.write_text("weather_animation_icons:\n  primary-color: red\n", "utf-8")
    assert ti._write_owned_theme(str(tmp_path)) is False
    assert ti._remove_owned_theme(str(tmp_path)) is False
    assert path.read_text("utf-8") == "weather_animation_icons:\n  primary-color: red\n"


def test_other_theme_files_untouched(tmp_path: Path) -> None:
    other = tmp_path / "themes" / "mine.yaml"
    other.parent.mkdir()
    other.write_text("mine:\n  primary-color: blue\n", "utf-8")
    ti._write_owned_theme(str(tmp_path))
    ti._remove_owned_theme(str(tmp_path))
    assert other.read_text("utf-8") == "mine:\n  primary-color: blue\n"
    assert sorted(p.name for p in other.parent.iterdir()) == ["mine.yaml"]


def test_legacy_owned_file_is_recognised(tmp_path: Path) -> None:
    path = _path(tmp_path)
    path.parent.mkdir()
    path.write_text(
        f"{THEME_NAME}:\n  # Animated weather icons - managed by IMS + Weathercloud.\n",
        "utf-8",
    )
    assert ti._remove_owned_theme(str(tmp_path)) is True
    assert not path.exists()


def test_remove_missing_file_is_noop(tmp_path: Path) -> None:
    assert ti._remove_owned_theme(str(tmp_path)) is False


# --- inside Home Assistant ----------------------------------------------
@pytest.fixture
def config_dir(hass: HomeAssistant, tmp_path: Path) -> Path:
    hass.config.config_dir = str(tmp_path)
    return tmp_path


@pytest.fixture(autouse=True)
def fakes():
    with (
        patch(
            f"{PKG}.coordinator.ImsWeathercloudCoordinator._fetch_ims",
            return_value=(IMS_CURRENT, SimpleNamespace(days=[])),
        ),
        patch(f"{PKG}.async_register_icon_path", return_value=None),
    ):
        yield


def _entry(icons: bool, uid: str = "2_ims_only") -> MockConfigEntry:
    return MockConfigEntry(
        domain=DOMAIN,
        data={CONF_CITY: "2", CONF_LANGUAGE: "en", CONF_CUSTOM_ICONS: icons},
        unique_id=uid,
    )


async def _setup(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


async def test_option_on_creates_file(hass: HomeAssistant, config_dir: Path) -> None:
    await _setup(hass, _entry(True))
    assert _path(config_dir).is_file()


async def test_option_off_touches_nothing_on_start(
    hass: HomeAssistant, config_dir: Path
) -> None:
    # Our file left over from earlier must survive a restart with the option off;
    # it is only removed when the user turns the option off or deletes the entry.
    ti._write_owned_theme(str(config_dir))
    with patch.object(ti, "_remove_owned_theme") as remove:
        await _setup(hass, _entry(False))
    remove.assert_not_called()
    assert _path(config_dir).is_file()


async def test_turning_option_off_removes_file(
    hass: HomeAssistant, config_dir: Path
) -> None:
    entry = _entry(True)
    await _setup(hass, entry)
    assert _path(config_dir).is_file()
    hass.config_entries.async_update_entry(
        entry, options={**entry.options, CONF_CUSTOM_ICONS: False}
    )
    await hass.async_block_till_done()
    assert not _path(config_dir).exists()


async def test_remove_entry_deletes_file(hass: HomeAssistant, config_dir: Path) -> None:
    entry = _entry(True)
    await _setup(hass, entry)
    assert _path(config_dir).is_file()
    await hass.config_entries.async_remove(entry.entry_id)
    await hass.async_block_till_done()
    assert not _path(config_dir).exists()


async def test_remove_entry_keeps_file_used_by_other_entry(
    hass: HomeAssistant, config_dir: Path
) -> None:
    first = _entry(True, "2_a")
    second = _entry(True, "2_b")
    await _setup(hass, first)
    await _setup(hass, second)
    await hass.config_entries.async_remove(first.entry_id)
    await hass.async_block_till_done()
    assert _path(config_dir).is_file()
