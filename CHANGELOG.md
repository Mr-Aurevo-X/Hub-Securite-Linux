# Changelog

## 1.3.9 — 2027-01-01

- Preferences: removed the **Alerts** switch and its four thresholds (CPU, RAM, temperature, disk). They never did anything in this app; Hub Système has these alerts.
- Removed 25 modules the app never used, with their texts. The eight pages are unchanged.
- The Flatpak no longer includes psutil: only the removed modules needed it.
- Links and the update check now use the `MrAurevo` addresses. The former owner is still accepted.

## 1.3.8 — 2026-12-27

- The interface and the legal texts are now complete in English.
- The title bar shows the app name and its version. The author is displayed as Mr-Aurevo.
- The update button uses an icon that every theme has.
- Update check: keeps working after the repository moves from `Mr-Aurevo-X` to `MrAurevo`. Links under these two owners only are accepted, and the redirect GitHub sends after the move is followed.
- Update check: refuses addresses that climb out of the repository with `..`.
- Theme: chrome button and scrollbar colours also work on GTK older than 4.16 (Ubuntu 24.04).
- Removed the old tarball update channel and its packaging files: the app never used them and their repository no longer exists.
- Removed the code of old pages (cleaner, packages, processes, services…) that this app never shows.

## 1.3.7 — 2026-12-13

- Hardening: new **Undo** button for the `~/.ssh` and home-folder actions. It is greyed out when there is nothing to undo, and shows the permissions it will put back before asking for confirmation.
- FileGuard: new **Unfreeze** button. It is greyed out when no file is frozen, targets the selected frozen file (or all frozen files), and lists them with the mode it will restore before asking for confirmation. Same pkexec elevation as Freeze.
- The journal names undo entries.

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
