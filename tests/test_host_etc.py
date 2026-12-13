# SPDX-License-Identifier: GPL-3.0-or-later
"""Inside Flatpak, host /etc lives at /run/host/etc (not the runtime's /etc)."""
from __future__ import annotations

from pathlib import Path

import pytest

from core import audit, host, reporadar


def test_etc_path_native(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(host, "is_flatpak", lambda: False)
    assert host.etc_path("ssh/sshd_config") == Path("/etc/ssh/sshd_config")
    assert host.etc_path("/etc/passwd") == Path("/etc/passwd")


def test_etc_path_flatpak_uses_run_host(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    fake = tmp_path / "run-host-etc"
    fake.mkdir()
    monkeypatch.setattr(host, "is_flatpak", lambda: True)
    monkeypatch.setattr(host, "_HOST_ETC", fake)
    assert host.etc_path("pacman.d/mirrorlist") == fake / "pacman.d" / "mirrorlist"
    assert host.etc_path("/etc/passwd") == fake / "passwd"


def test_reporadar_and_sshd_read_host_etc_in_flatpak(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    fake = tmp_path / "etc"
    (fake / "pacman.d").mkdir(parents=True)
    (fake / "pacman.d" / "mirrorlist").write_text("Server = https://host.mirror.example/$repo\n", encoding="utf-8")
    (fake / "ssh").mkdir()
    (fake / "ssh" / "sshd_config").write_text("PermitRootLogin yes\n", encoding="utf-8")
    monkeypatch.setattr(host, "is_flatpak", lambda: True)
    monkeypatch.setattr(host, "_HOST_ETC", fake)
    urls = [row["url"] for row in reporadar.collect_source_urls()]
    assert urls == ["https://host.mirror.example/$repo"]
    check, _penalty = audit._sshd_config_check()
    assert check["severity"] == "warn"
