# SPDX-License-Identifier: GPL-3.0-or-later
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_legal_markdown_fr_en() -> None:
    text = (ROOT / "LEGAL.md").read_text(encoding="utf-8")
    fr, en = text.split("<!-- lang:fr -->", 1)[1].split("<!-- lang:en -->", 1)
    assert "Copyright © 2026 Mr-Aurevo." in fr
    assert "RGPD" in fr
    assert "Conditions d’utilisation" in fr or "Conditions d'utilisation" in fr
    assert "Copyright © 2026 Mr-Aurevo." in en
    assert "GDPR" in en
    assert "Terms of use" in en
    assert "<!-- lang:" not in fr
    assert "<!-- lang:" not in en
    assert "ss" in fr
    assert "ss" in en
    assert "Gest_Linux_Pro" not in fr
    assert "Gest_Linux_Pro" not in en
    assert "~/.config/Mr-Aurevo-X/hubs/securite/" in fr
    assert "Hub-Securite-Linux" in fr
    assert "checkupdates" in fr
