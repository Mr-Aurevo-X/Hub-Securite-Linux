# SPDX-License-Identifier: GPL-3.0-or-later
"""Guided local hardening (one argv command, pkexec only when needed)."""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

from core import audit, executil, file_permissions, firewall, i18n
from core.paths import config_dir
from core.i18n import t

ACTION_IDS = ("firewall_enable", "chmod_ssh", "chmod_home")
UNDOABLE_IDS = ("chmod_ssh", "chmod_home")

_TITLE_KEYS = {
    "firewall_enable": "hardening_firewall",
    "chmod_ssh": "hardening_chmod_ssh",
    "chmod_home": "hardening_chmod_home",
}

_CHECK_FOR_ACTION = {
    "firewall_enable": "firewall",
    "chmod_ssh": "permissions",
    "chmod_home": "world_writable",
}


class HardeningError(Exception):
    """Raised when a guided action is refused or fails."""


def journal_path() -> Path:
    return config_dir() / "hardening-journal.json"


def load_journal() -> list[dict[str, Any]]:
    path = journal_path()
    if not path.is_file():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []
    return [item for item in data if isinstance(item, dict)] if isinstance(data, list) else []


def append_journal(
    action_id: str,
    *,
    ok: bool,
    detail: str = "",
    changes: list[dict[str, Any]] | None = None,
) -> None:
    rows = load_journal()
    row: dict[str, Any] = {
        "id": action_id,
        "ok": ok,
        "detail": detail,
        "at": time.strftime("%Y-%m-%d %H:%M:%S"),
    }
    if changes:
        # Previous modes, so a chmod action can be undone (see ``undo_last``).
        row["changes"] = changes
    rows.append(row)
    path = journal_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(rows[-50:], ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def action_title(action_id: str) -> str:
    ident = str(action_id or "")
    if ident.startswith("undo_"):
        base = ident[len("undo_"):]
        if base in _TITLE_KEYS:
            return i18n.t("hardening_undo_journal", title=i18n.t(_TITLE_KEYS[base]))
    key = _TITLE_KEYS.get(ident)
    return i18n.t(key) if key else ident


def list_actions(report: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    data = report if isinstance(report, dict) else audit.load_last_result()
    data = data if isinstance(data, dict) else {}
    checks = {
        str(item.get("id") or ""): item
        for item in (data.get("checks") or [])
        if isinstance(item, dict)
    }
    rows: list[dict[str, Any]] = []
    seen_pages: set[str] = set()
    for action_id in ACTION_IDS:
        check = checks.get(_CHECK_FOR_ACTION[action_id], {})
        severity = str(check.get("severity") or "")
        if severity == "warn":
            label = str(check.get("label") or i18n.t("hardening_recommended"))
        elif check:
            label = str(check.get("label") or i18n.t("hardening_ok_now"))
        else:
            label = i18n.t("hardening_ready")
        rows.append(
            {
                "id": action_id,
                "check_id": _CHECK_FOR_ACTION[action_id],
                "title": action_title(action_id),
                "label": label,
                "actionable": True,
                "page": "",
                "recommended": severity == "warn",
            }
        )
    for item in audit.collect_actions(list(checks.values())):
        if item.get("actionable"):
            continue
        page = str(item.get("page") or "")
        if not page or page in seen_pages:
            continue
        seen_pages.add(page)
        rows.append(
            {
                "id": "",
                "check_id": str(item.get("check_id") or ""),
                "title": str(item.get("label") or page),
                "label": i18n.t("hardening_related"),
                "actionable": False,
                "page": page,
                "recommended": False,
            }
        )
    return rows


def _chmod_path(path: Path, mode: int, changes: list[dict[str, Any]] | None = None) -> None:
    """chmod ``path`` (never through a symlink), recording the previous mode.

    chmod follows symlinks and the pkexec fallback runs as root: a link such as
    ``~/.ssh/id_rsa -> /etc/passwd`` must never reach it.
    """
    if path.is_symlink():
        raise HardeningError(t("hard_err_symlink", path=path))
    before = path.lstat().st_mode & 0o7777
    if before == mode:
        return
    try:
        path.chmod(mode)
    except PermissionError:
        completed = executil.run_pkexec(["chmod", "--", oct(mode)[2:].zfill(4), str(path)])
        executil.check_ok(completed, what=f"chmod {path}")
    if changes is not None:
        changes.append({"path": str(path), "before": before, "after": mode})


def apply_firewall_enable() -> None:
    firewall.set_enabled(True)


def apply_chmod_ssh(changes: list[dict[str, Any]] | None = None) -> None:
    home = Path.home()
    ssh = home / ".ssh"
    if ssh.is_dir() and not ssh.is_symlink():
        _chmod_path(ssh, 0o700, changes)
        for key_file in sorted(ssh.glob("id_*")):
            if key_file.is_symlink():
                continue
            if key_file.is_file() and not key_file.name.endswith(".pub"):
                _chmod_path(key_file, 0o600, changes)
    gnupg = home / ".gnupg"
    if gnupg.is_dir() and not gnupg.is_symlink():
        _chmod_path(gnupg, 0o700, changes)


def apply_chmod_home(changes: list[dict[str, Any]] | None = None) -> None:
    home = Path.home()
    try:
        mode = home.stat().st_mode & 0o777
    except OSError as exc:
        raise HardeningError(str(exc)) from exc
    if not (mode & 0o002):
        return
    _chmod_path(home, 0o750, changes)


def _undo_entry(rows: list[dict[str, Any]], ident: str) -> dict[str, Any] | None:
    return next(
        (row for row in reversed(rows) if row.get("id") == ident and row.get("ok") and row.get("changes")),
        None,
    )


def undo_plan(action_id: str) -> list[dict[str, Any]]:
    """What ``undo_last(action_id)`` would restore: ``[{path, before, after}]``, ``[]`` if nothing.

    Read-only (journal only); used to grey out the Undo button and to show the summary.
    """
    ident = str(action_id or "").strip()
    if ident not in UNDOABLE_IDS:
        return []
    entry = _undo_entry(load_journal(), ident)
    if entry is None:
        return []
    plan: list[dict[str, Any]] = []
    for change in reversed(entry["changes"]):
        if not isinstance(change, dict):
            continue
        try:
            plan.append(
                {
                    "path": str(change.get("path") or ""),
                    "before": int(change.get("before")) & 0o7777,
                    "after": int(change.get("after")) & 0o7777,
                }
            )
        except (TypeError, ValueError):
            continue
    return plan


def undo_last(action_id: str) -> dict[str, Any]:
    """Restore the modes recorded by the last successful chmod action ``action_id``.

    Only chmod actions are undoable; the firewall is turned off from the Security page.
    """
    ident = str(action_id or "").strip()
    if ident not in UNDOABLE_IDS:
        raise HardeningError(ident)
    rows = load_journal()
    entry = _undo_entry(rows, ident)
    if entry is None:
        raise HardeningError(t("hard_err_nothing", id=ident))
    restored: list[dict[str, Any]] = []
    try:
        for change in reversed(entry["changes"]):
            path = Path(str(change.get("path") or ""))
            before = int(change.get("before"))
            if not path.is_absolute() or not 0 <= before <= 0o7777:
                raise HardeningError(t("hard_err_journal", entry=change))
            _chmod_path(path, before, restored)
    except (executil.ExecError, OSError, ValueError, TypeError) as exc:
        append_journal(f"undo_{ident}", ok=False, detail=str(exc), changes=restored)
        raise HardeningError(str(exc)) from exc
    entry["changes"] = []
    path = journal_path()
    path.write_text(json.dumps(rows[-50:], ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    append_journal(f"undo_{ident}", ok=True, changes=restored)
    return {"ok": True, "id": ident, "restored": len(restored)}


def apply(action_id: str) -> dict[str, Any]:
    ident = str(action_id or "").strip()
    if ident not in ACTION_IDS:
        raise HardeningError(ident)
    changes: list[dict[str, Any]] = []
    try:
        if ident == "firewall_enable":
            apply_firewall_enable()
        elif ident == "chmod_ssh":
            apply_chmod_ssh(changes)
        elif ident == "chmod_home":
            apply_chmod_home(changes)
        else:
            raise HardeningError(ident)
    except (executil.ExecError, OSError, firewall.FirewallError, HardeningError) as exc:
        append_journal(ident, ok=False, detail=str(exc), changes=changes)
        raise HardeningError(str(exc)) from exc
    extra = ""
    if ident == "chmod_ssh":
        extra = str(len([r for r in file_permissions.scan_sensitive() if r.get("status") == "warn"]))
    append_journal(ident, ok=True, detail=extra, changes=changes)
    return {"ok": True, "id": ident}
