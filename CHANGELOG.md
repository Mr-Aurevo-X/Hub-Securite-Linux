# Changelog

## 1.3.6 — 2026-12-13

- Flatpak: GNOME 51 runtime (GNOME 49 is end-of-life).
- Flatpak: smaller permissions (no full session or system bus). psutil is now built from a pinned, checksummed source.
- Flatpak: audits, certificates and RepoRadar read the host `/etc`, not the runtime's.
- Update check: opt-in, off by default. No network call at startup unless you turn it on. It checks this repository's latest release.
- Hardening: never changes permissions through a symlink. Previous modes are recorded so the SSH/home permission actions can be undone.
- FileGuard: new unfreeze, which restores the previous mode.
- Secret scan: covers `.env`, `.pem`, `.key` and other secret dotfiles. Adds GitHub, GitLab, Slack and Google API key rules. Skips large files and symlinks. Masks excerpts.
- `install.sh`: copies `ui_kit/` and the legal files when rsync is missing.
- Licence: GPL-3.0-or-later with NOTICE, PRIVACY, SECURITY, TERMS, TRADEMARK and THIRD_PARTY_NOTICES. README is now in English.
- UI: icons fall back to Adwaita in the sandbox. Fixed dotted trails in the sidebar after folding a group.
