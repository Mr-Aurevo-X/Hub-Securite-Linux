# SPDX-License-Identifier: GPL-3.0-or-later
from __future__ import annotations

from pathlib import Path

from core import secretscan


def test_scan_tree_ignore_filters_token_line(tmp_path: Path) -> None:
    (tmp_path / "sample.txt").write_text("token=demo\nplain line\n", encoding="utf-8")
    hits = secretscan.scan_tree(tmp_path)
    assert any(hit.rule == "TOKEN" for hit in hits)
    filtered = secretscan.scan_tree(tmp_path, ignore={"TOKEN"})
    assert not any(hit.rule == "TOKEN" for hit in filtered)


def test_scan_tree_ignore_token_in_excerpt(tmp_path: Path) -> None:
    (tmp_path / "sample.txt").write_text("token=demo-local\n", encoding="utf-8")
    filtered = secretscan.scan_tree(tmp_path, ignore={"demo-local"})
    assert filtered == []


def test_load_save_ignores_roundtrip(tmp_path: Path) -> None:
    path = tmp_path / "secrets-ignore.json"
    secretscan.save_ignores(path, {"TOKEN", "demo"})
    assert secretscan.load_ignores(path) == {"TOKEN", "demo"}
    assert secretscan.load_ignores(tmp_path / "missing.json") == set()


def test_detects_dotenv_pem_and_known_tokens(tmp_path: Path) -> None:
    gh = "ghp_" + "A1b2C3d4E5" * 3 + "abcdef"
    (tmp_path / ".env").write_text(f"GITHUB_TOKEN={gh}\n", encoding="utf-8")
    (tmp_path / ".env.local").write_text("API=AIza" + "x" * 35 + "\n", encoding="utf-8")
    (tmp_path / "server.pem").write_text("-----BEGIN RSA PRIVATE KEY-----\n", encoding="utf-8")
    (tmp_path / "ci.yml").write_text("t: glpat-" + "a" * 20 + "\n", encoding="utf-8")
    rules = {(hit.path.name, hit.rule) for hit in secretscan.scan_tree(tmp_path)}
    assert (".env", "GITHUB") in rules
    assert (".env.local", "GOOGLE_API") in rules
    assert ("server.pem", "PRIVATE_KEY") in rules
    assert ("ci.yml", "GITLAB") in rules


def test_other_hidden_files_and_dirs_still_skipped(tmp_path: Path) -> None:
    (tmp_path / ".bash_history").write_text("export AKIA" + "A" * 16 + "\n", encoding="utf-8")
    hidden = tmp_path / ".cache"
    hidden.mkdir()
    (hidden / "x.txt").write_text("AKIA" + "B" * 16 + "\n", encoding="utf-8")
    assert secretscan.scan_tree(tmp_path) == []


def test_excerpt_and_report_never_contain_the_secret(tmp_path: Path) -> None:
    secret = "AKIA" + "Z" * 16
    (tmp_path / "a.py").write_text(f"key = '{secret}'\n", encoding="utf-8")
    hits = secretscan.scan_tree(tmp_path)
    assert hits and all(secret not in hit.excerpt for hit in hits)
    assert secret not in secretscan.export_report(hits)
    assert secret not in secretscan.export_report(hits, markdown=False)


def test_ignore_by_masked_excerpt_still_works(tmp_path: Path) -> None:
    (tmp_path / "a.py").write_text("x = 'sk-" + "q" * 20 + "'\n", encoding="utf-8")
    hits = secretscan.scan_tree(tmp_path)
    assert hits
    # The UI stores the (masked) excerpt it displays.
    assert secretscan.scan_tree(tmp_path, ignore={hits[0].excerpt}) == []


def test_rule_name_ignore_is_not_a_substring_filter(tmp_path: Path) -> None:
    # Ignoring the SK rule must not hide an AWS key on a line mentioning "SK".
    (tmp_path / "a.txt").write_text("TASK AKIA" + "C" * 16 + "\n", encoding="utf-8")
    hits = secretscan.scan_tree(tmp_path, ignore={"SK"})
    assert [hit.rule for hit in hits] == ["AKIA"]


def test_large_files_are_skipped_not_loaded(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(secretscan, "_MAX_FILE_BYTES", 64)
    (tmp_path / "big.log").write_text("x" * 100 + "\nAKIA" + "D" * 16 + "\n", encoding="utf-8")
    (tmp_path / "small.txt").write_text("AKIA" + "E" * 16 + "\n", encoding="utf-8")
    assert [hit.path.name for hit in secretscan.scan_tree(tmp_path)] == ["small.txt"]


def test_symlinked_file_is_not_followed(tmp_path: Path) -> None:
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "k.txt").write_text("AKIA" + "F" * 16 + "\n", encoding="utf-8")
    root = tmp_path / "root"
    root.mkdir()
    (root / "k.txt").symlink_to(outside / "k.txt")
    assert secretscan.scan_tree(root) == []
