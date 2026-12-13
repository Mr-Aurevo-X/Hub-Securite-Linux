# SPDX-License-Identifier: GPL-3.0-or-later
from __future__ import annotations

from core import settings as app_settings
from ui.pages import PAGE_KEYS


def test_coerce_page_maps_legacy_dashboard() -> None:
    assert app_settings.coerce_page("dashboard") == "home_audit"
    assert app_settings.coerce_page("DASHBOARD") == "home_audit"


def test_coerce_page_keeps_known_pages() -> None:
    for key in PAGE_KEYS:
        assert app_settings.coerce_page(key) == key


def test_coerce_page_unknown_falls_back_to_audit() -> None:
    assert app_settings.coerce_page("timers") == "home_audit"
    assert app_settings.coerce_page("processes") == "home_audit"
    assert app_settings.coerce_page("") == "home_audit"
    assert app_settings.coerce_page(None) == "home_audit"


def test_update_check_is_opt_in(tmp_path, monkeypatch) -> None:
    """No GitHub call at startup unless the user turned it on."""
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
    assert app_settings.DEFAULTS["auto_update_on_startup"] is False
    # First launch: no settings file.
    assert app_settings.load_settings()["auto_update_on_startup"] is False
    # Existing prefs written before the key existed.
    path = app_settings.settings_path()
    path.write_text('{"language": "en", "language_chosen": true}', encoding="utf-8")
    assert app_settings.load_settings()["auto_update_on_startup"] is False
    # An explicit opt-in is kept.
    path.write_text('{"auto_update_on_startup": true}', encoding="utf-8")
    assert app_settings.load_settings()["auto_update_on_startup"] is True
