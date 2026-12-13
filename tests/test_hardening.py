# SPDX-License-Identifier: GPL-3.0-or-later
from __future__ import annotations

from pathlib import Path

import pytest

from core import hardening


def test_apply_unknown_raises() -> None:
    with pytest.raises(hardening.HardeningError):
        hardening.apply("not-an-action")


def test_apply_firewall_enable_uses_firewall(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    called: list[bool] = []
    monkeypatch.setattr(hardening, "journal_path", lambda: tmp_path / "journal.json")
    monkeypatch.setattr(hardening.firewall, "set_enabled", lambda enabled: called.append(bool(enabled)))
    result = hardening.apply("firewall_enable")
    assert result["ok"] is True
    assert called == [True]
    journal = hardening.load_journal()
    assert journal[-1]["id"] == "firewall_enable"
    assert journal[-1]["ok"] is True


def test_apply_chmod_ssh(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    home = tmp_path / "home"
    ssh = home / ".ssh"
    ssh.mkdir(parents=True)
    key = ssh / "id_ed25519"
    key.write_text("secret", encoding="utf-8")
    key.chmod(0o644)
    ssh.chmod(0o755)
    monkeypatch.setattr(hardening.Path, "home", staticmethod(lambda: home))
    monkeypatch.setattr(hardening, "journal_path", lambda: tmp_path / "journal.json")
    monkeypatch.setattr(hardening.file_permissions, "scan_sensitive", lambda: [])
    hardening.apply("chmod_ssh")
    assert (ssh.stat().st_mode & 0o777) == 0o700
    assert (key.stat().st_mode & 0o777) == 0o600


def test_list_actions_always_has_catalog() -> None:
    rows = hardening.list_actions({})
    ids = [item["id"] for item in rows if item.get("actionable")]
    assert ids == ["firewall_enable", "chmod_ssh", "chmod_home"]
    assert all(item["actionable"] for item in rows)


def test_list_actions_marks_audit_and_related() -> None:
    report = {
        "checks": [
            {"id": "firewall", "severity": "warn", "label": "fw down", "action": "firewall_enable", "page": "security"},
            {"id": "secrets", "severity": "warn", "label": "sec", "page": "secrets"},
        ]
    }
    rows = hardening.list_actions(report)
    by_id = {item["id"]: item for item in rows if item.get("id")}
    assert by_id["firewall_enable"]["recommended"] is True
    assert by_id["firewall_enable"]["label"] == "fw down"
    related = [item for item in rows if item.get("page") == "secrets"]
    assert related
    assert related[0]["actionable"] is False


def _isolate(monkeypatch: pytest.MonkeyPatch, tmp_path: Path, home: Path) -> None:
    monkeypatch.setattr(hardening.Path, "home", staticmethod(lambda: home))
    monkeypatch.setattr(hardening, "journal_path", lambda: tmp_path / "journal.json")
    monkeypatch.setattr(hardening.file_permissions, "scan_sensitive", lambda: [])


def test_chmod_ssh_never_follows_key_symlink(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """A ~/.ssh/id_* symlink to a system file must not be chmod-ed (nor sent to pkexec)."""
    home = tmp_path / "home"
    ssh = home / ".ssh"
    ssh.mkdir(parents=True)
    ssh.chmod(0o700)
    victim = tmp_path / "passwd"
    victim.write_text("root:x:0:0", encoding="utf-8")
    victim.chmod(0o644)
    (ssh / "id_rsa").symlink_to(victim)
    _isolate(monkeypatch, tmp_path, home)
    pkexec_calls: list[list[str]] = []
    monkeypatch.setattr(hardening.executil, "run_pkexec", lambda args, **_k: pkexec_calls.append(list(args)))
    hardening.apply("chmod_ssh")
    assert (victim.stat().st_mode & 0o777) == 0o644
    assert pkexec_calls == []


def test_chmod_path_refuses_symlink(tmp_path: Path) -> None:
    target = tmp_path / "t"
    target.write_text("x", encoding="utf-8")
    link = tmp_path / "l"
    link.symlink_to(target)
    with pytest.raises(hardening.HardeningError):
        hardening._chmod_path(link, 0o600)


def test_chmod_ssh_journal_and_undo_restores_modes(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    home = tmp_path / "home"
    ssh = home / ".ssh"
    ssh.mkdir(parents=True)
    key = ssh / "id_ed25519"
    key.write_text("secret", encoding="utf-8")
    key.chmod(0o644)
    ssh.chmod(0o755)
    _isolate(monkeypatch, tmp_path, home)
    hardening.apply("chmod_ssh")
    entry = hardening.load_journal()[-1]
    assert {c["path"]: (c["before"], c["after"]) for c in entry["changes"]} == {
        str(ssh): (0o755, 0o700),
        str(key): (0o644, 0o600),
    }
    result = hardening.undo_last("chmod_ssh")
    assert result["restored"] == 2
    assert (ssh.stat().st_mode & 0o777) == 0o755
    assert (key.stat().st_mode & 0o777) == 0o644
    assert hardening.load_journal()[-1]["id"] == "undo_chmod_ssh"
    # Nothing left to undo a second time.
    with pytest.raises(hardening.HardeningError):
        hardening.undo_last("chmod_ssh")


def test_chmod_home_undo(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    home = tmp_path / "home"
    home.mkdir()
    home.chmod(0o777)
    _isolate(monkeypatch, tmp_path, home)
    hardening.apply("chmod_home")
    assert (home.stat().st_mode & 0o777) == 0o750
    hardening.undo_last("chmod_home")
    assert (home.stat().st_mode & 0o777) == 0o777
    home.chmod(0o755)


def test_noop_action_records_no_changes(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    home = tmp_path / "home"
    home.mkdir()
    home.chmod(0o700)
    _isolate(monkeypatch, tmp_path, home)
    hardening.apply("chmod_home")
    assert "changes" not in hardening.load_journal()[-1]
    with pytest.raises(hardening.HardeningError):
        hardening.undo_last("chmod_home")


def test_undo_refuses_firewall_and_unknown() -> None:
    for ident in ("firewall_enable", "nope", ""):
        with pytest.raises(hardening.HardeningError):
            hardening.undo_last(ident)


def test_undo_plan_follows_journal(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    home = tmp_path / "home"
    ssh = home / ".ssh"
    ssh.mkdir(parents=True)
    ssh.chmod(0o755)
    _isolate(monkeypatch, tmp_path, home)
    assert hardening.undo_plan("chmod_ssh") == []
    hardening.apply("chmod_ssh")
    assert hardening.undo_plan("chmod_ssh") == [{"path": str(ssh), "before": 0o755, "after": 0o700}]
    assert hardening.undo_plan("chmod_home") == []
    assert hardening.undo_plan("firewall_enable") == []
    hardening.undo_last("chmod_ssh")
    assert hardening.undo_plan("chmod_ssh") == []
    assert hardening.action_title("undo_chmod_ssh") != "undo_chmod_ssh"
