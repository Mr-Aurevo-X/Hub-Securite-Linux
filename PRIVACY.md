# Privacy — Hub Sécurité

This page describes exactly what Hub Sécurité for Linux (repository
`Mr-Aurevo-X/Hub-Securite-Linux`, Flatpak `org.mraurevox.HubSecurite`) sends over the network,
what it stores on your computer, and how to remove it.

## Summary

- The publisher (Mr-Aurevo-X) runs **no server** for this app and receives **no data** from it.
- There is **no telemetry**, no analytics, no crash reporting and no account.
- Everything runs on your computer. **With the default settings, the app makes no network
  connection at startup.** The network is only used for the items listed below.
- Any connection to the internet reveals at least your **public IP address** to the server that
  is contacted, plus normal HTTP data (time of the request, User-Agent).

## Network connections

### Made automatically

None by default.

| When | Host | What is sent | How to turn it on or off |
|------|------|--------------|--------------------------|
| At startup, **only if you turned it on** | `api.github.com` | A request for the latest releases of `Mr-Aurevo-X/Hub-Securite-Linux` (HTTPS only), with a User-Agent that names the app and its version. Nothing is downloaded or installed: if a newer version exists, a dialog shows the commands to install it yourself. | Preferences → "Check on startup" (unticked by default), or `"auto_update_on_startup"` in `settings.json` (below). |

### Made only when you start them

| Feature | What happens on the network |
|---------|-----------------------------|
| Audit → **Scan**, RepoRadar → **Analyse** | To count pending updates on Arch-based systems, the app runs `checkupdates`, which downloads the package databases from the mirrors in `/etc/pacman.d/mirrorlist`. On apt, dnf and zypper systems only the local cache is read (`dnf -C`, `zypper --no-refresh`). |
| Preferences → **Check** | The same `api.github.com` request as the startup check. |

### Opened in your browser or another app (Hub Sécurité sends nothing itself)

`github.com` (release page, support page) and `discord.com` (contact). These sites apply their
own privacy policies.

### Local only

The audit, hardening, FileGuard, certificates, RepoRadar's source list, the secret scan and the
permissions check read files and run system tools on this computer only.

## What is stored on your computer

Native install (`install.sh` / `LANCER.sh`):

| Location | Content |
|----------|---------|
| `~/.config/Mr-Aurevo-X/hubs/securite/` | `settings.json` (language, update check, page), `last-audit.json` (last audit: it describes your system, keep it private), `hardening-journal.json` (actions applied and previous file modes), `fileguard-paths.json`, `fileguard-baseline.json` (SHA-256 and modes of the watched files), `fileguard-frozen.json` (files frozen and their previous mode), `secrets-ignore.json` (ignored rules and masked lines), `reporadar-allowlist.json`. |
| `~/.config/hub-securite/theme.json` | Interface theme. |
| `~/.local/share/hub-securite/` | `launch.log` and, in `updates/`, the scripts written when you ask to check or install an update. |

Flatpak: the files of `~/.config/Mr-Aurevo-X/hubs/securite/` go to
`~/.var/app/org.mraurevox.HubSecurite/config/Mr-Aurevo-X/hubs/securite/` and `launch.log` to
`~/.var/app/org.mraurevox.HubSecurite/data/hub-securite/`. `~/.config/hub-securite/theme.json`
and `~/.local/share/hub-securite/updates/` stay in your real home folder (the update scripts
must be reachable by the host terminal).

Reports (audit HTML, certificates HTML/CSV, secret scan) are written only where you choose in
the save dialog. Secret values are masked in the secret scan list and report.

System changes made only when you confirm them are listed in [TERMS.md](TERMS.md) (section 5).

## How to remove everything

1. Uninstall: `flatpak uninstall --delete-data org.mraurevox.HubSecurite` (Flatpak), or
   `bash ~/.local/share/hub-securite/uninstall.sh` (native install).
2. Delete `~/.config/Mr-Aurevo-X/hubs/securite/`, `~/.config/hub-securite/` and
   `~/.local/share/hub-securite/` (and, for the Flatpak, `~/.var/app/org.mraurevox.HubSecurite/`
   if `--delete-data` was not used).
3. If you use no other Mr-Aurevo-X app, also delete `~/.config/Mr-Aurevo-X/`.

## Contact

Questions: open an issue on <https://github.com/Mr-Aurevo-X/Hub-Securite-Linux/issues>.
Security problems: see [SECURITY.md](SECURITY.md).
