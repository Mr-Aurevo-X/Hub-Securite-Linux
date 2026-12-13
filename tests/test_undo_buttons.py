# SPDX-License-Identifier: GPL-3.0-or-later
"""Undo (hardening) and Unfreeze (FileGuard) buttons: greyed state, confirmation, right call."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

gi = pytest.importorskip("gi")
gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gtk  # noqa: E402

if not Gtk.init_check():
    pytest.skip("no display", allow_module_level=True)
Adw.init()

from core import fileguard, hardening  # noqa: E402
from ui.pages import fileguard_page, hardening_page  # noqa: E402


class _Dialogs:
    """Stand-in for confirm_dialog: records the call, confirms only on demand."""

    def __init__(self) -> None:
        self.calls: list[dict[str, Any]] = []

    def __call__(self, parent: Any, heading: str, body: str, **kwargs: Any) -> None:
        self.calls.append({"heading": heading, "body": body, **kwargs})

    def confirm(self) -> None:
        self.calls[-1]["on_confirm"]()


@pytest.fixture
def dialogs(monkeypatch: pytest.MonkeyPatch) -> _Dialogs:
    rec = _Dialogs()
    for mod in (hardening_page, fileguard_page):
        monkeypatch.setattr(mod, "confirm_dialog", rec)
        monkeypatch.setattr(mod, "run_in_thread", lambda fn, done: done(*_run(fn)))
        monkeypatch.setattr(mod, "show_toast", lambda *a, **k: None)
    return rec


def _run(fn: Any) -> tuple[Any, BaseException | None]:
    try:
        return fn(), None
    except Exception as exc:  # noqa: BLE001
        return None, exc


def _hardening_page(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> hardening_page.HardeningPage:
    monkeypatch.setattr(hardening, "journal_path", lambda: tmp_path / "journal.json")
    monkeypatch.setattr(hardening.audit, "load_last_result", lambda: {})
    return hardening_page.HardeningPage(Gtk.Window(), Adw.ToastOverlay())


def test_undo_buttons_greyed_without_journal(monkeypatch: pytest.MonkeyPatch, tmp_path: Path, dialogs: _Dialogs) -> None:
    page = _hardening_page(monkeypatch, tmp_path)
    assert set(page.undo_buttons) == {"chmod_ssh", "chmod_home"}
    assert not any(btn.get_sensitive() for btn in page.undo_buttons.values())


def test_undo_needs_confirmation_then_calls_undo_last(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, dialogs: _Dialogs
) -> None:
    page = _hardening_page(monkeypatch, tmp_path)
    hardening.append_journal(
        "chmod_ssh", ok=True, changes=[{"path": "/home/x/.ssh", "before": 0o755, "after": 0o700}]
    )
    page.reload()
    assert page.undo_buttons["chmod_ssh"].get_sensitive()
    assert not page.undo_buttons["chmod_home"].get_sensitive()

    calls: list[str] = []
    monkeypatch.setattr(hardening, "undo_last", lambda ident: calls.append(ident) or {"restored": 1})
    page.undo_buttons["chmod_ssh"].emit("clicked")
    assert calls == []  # nothing done before the user confirms
    assert len(dialogs.calls) == 1
    assert "/home/x/.ssh : 0700 → 0755" in dialogs.calls[0]["body"]
    dialogs.confirm()
    assert calls == ["chmod_ssh"]


def _fileguard_page(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> fileguard_page.FileGuardPage:
    monkeypatch.setattr(fileguard, "frozen_path", lambda: tmp_path / "frozen.json")
    monkeypatch.setattr(fileguard, "paths_file", lambda: tmp_path / "paths.json")
    monkeypatch.setattr(fileguard, "load_watch_paths", lambda: [])
    return fileguard_page.FileGuardPage(Gtk.Window(), Adw.ToastOverlay())


def test_unfreeze_greyed_when_nothing_frozen(monkeypatch: pytest.MonkeyPatch, tmp_path: Path, dialogs: _Dialogs) -> None:
    page = _fileguard_page(monkeypatch, tmp_path)
    assert not page.unfreeze_button.get_sensitive()


def test_unfreeze_needs_confirmation_then_calls_unfreeze(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, dialogs: _Dialogs
) -> None:
    page = _fileguard_page(monkeypatch, tmp_path)
    fileguard._save_frozen({"/home/x/a.env": 0o644, "/home/x/b.env": 0o600})
    monkeypatch.setattr(fileguard_page.FileGuardPage, "_scan", lambda self: None)
    page.refresh_unfreeze()
    assert page.unfreeze_button.get_sensitive()

    calls: list[Path] = []
    monkeypatch.setattr(fileguard, "unfreeze", lambda path: calls.append(path) or {"ok": True})
    page.unfreeze_button.emit("clicked")
    assert calls == []
    body = dialogs.calls[-1]["body"]
    assert "/home/x/a.env : 0400 → 0644" in body and "/home/x/b.env : 0400 → 0600" in body
    dialogs.confirm()
    assert calls == [Path("/home/x/a.env"), Path("/home/x/b.env")]


def test_unfreeze_targets_prefers_selected_frozen_file() -> None:
    frozen = {"/a": 0o644, "/b": 0o600}
    assert fileguard_page.unfreeze_targets(frozen, "/b") == ["/b"]
    assert fileguard_page.unfreeze_targets(frozen, "/other") == ["/a", "/b"]
    assert fileguard_page.unfreeze_targets({}, "/a") == []
