# Hub Sécurité

A local security toolbox for Linux: a heuristic audit of your system, guided hardening, file integrity checks (FileGuard), certificates, package sources (RepoRadar), a secret scan and a permissions check. Local-first: everything runs on your computer, with a confirmation before anything changes.

[![Latest release](https://img.shields.io/github/v/release/MrAurevo/Hub-Securite-Linux?style=flat-square&label=&color=e53935)](https://github.com/MrAurevo/Hub-Securite-Linux/releases/latest)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPL--3.0--or--later-blue?style=flat-square)](LICENSE)
![Platform: Linux (Flatpak)](https://img.shields.io/badge/platform-Linux%20(Flatpak)-informational?style=flat-square)

> **Work in progress**: the app is still in development.

![Hub Sécurité: audit page](docs/screenshots/audit.png)

*Audit page. Example screenshot: all the data shown is made up, nothing in it is real.*

![Hub Sécurité: hardening page](docs/screenshots/hardening.png)

*Hardening page. Example screenshot: all the data shown is made up, nothing in it is real.*

## Features

- **Audit**: a read-only scan of your system (firewall, listening ports and outbound connections, SSH server, SUID files, cron, startup entries, accounts and sudo, removable drives, AppArmor / SELinux, fail2ban, failed logins, pending updates, sensitive permissions, secrets in your home folder) with findings, a score and an HTML report.
- **Security**: firewall state and rules (ufw or firewalld), turn the firewall on or off, lock or unlock a user account, CPU governor and power profile.
- **Hardening**: three guided actions (turn the firewall on, restrict `~/.ssh` and `~/.gnupg`, remove world write access from your home folder), each confirmed first and written to a local journal with the previous file modes. **Undo** puts back the modes changed by the `~/.ssh` and home-folder actions, after showing what it will restore.
- **FileGuard**: a SHA-256 baseline of the files you choose (by default `~/.ssh`, `~/.gnupg`, `~/.env`) that shows new, changed, missing and re-permissioned files, and can freeze a file in your home folder (read-only and immutable). **Unfreeze** removes the immutable flag and puts back the file's previous mode, after a confirmation that lists the files.
- **Certificates**: the system CA certificates and your own (`~/.local/share/ca-certificates`), read-only, with expiry warnings and HTML / CSV export; browser (NSS) certificate stores are listed.
- **RepoRadar**: your package sources (pacman, apt, dnf, zypper and Flatpak remotes), plain-HTTP or unknown hosts, orphan packages and pending updates. Nothing is installed or synced.
- **Secrets**: a scan of a folder you choose (your home folder by default) for AWS, OpenAI-style, GitHub, GitLab, Slack and Google keys, tokens and private keys, with masked values and a Markdown report.
- **Permissions**: the modes of `~/.ssh`, `~/.gnupg` and your private keys.
- Every action that changes the system asks for your administrator password (polkit), and all but the CPU governor ask for confirmation first.
- French and English interface, chosen in the app.
- No account, no telemetry.

**This is not an antivirus.** The audit shows heuristic findings: a finding can be a false alarm, and a good score does not mean that your system is safe or free of malware. See [TERMS.md](TERMS.md).

Supported distributions: Arch / CachyOS (pacman), Debian / Ubuntu / Mint (apt), Fedora (dnf) and openSUSE (zypper).

## Install (Flatpak)

Get the latest version from [Releases](https://github.com/MrAurevo/Hub-Securite-Linux/releases/latest). Flatpak is the only published format. You need [Flatpak](https://flatpak.org/setup/) and the Flathub remote: the GNOME runtime is installed from Flathub the first time.

```bash
wget --no-continue -O org.mraurevox.HubSecurite.flatpak \
  https://github.com/MrAurevo/Hub-Securite-Linux/releases/latest/download/org.mraurevox.HubSecurite.flatpak
sha256sum org.mraurevox.HubSecurite.flatpak   # compare with the SHA-256 shown on the release page
flatpak install --user -y --reinstall ./org.mraurevox.HubSecurite.flatpak
flatpak run org.mraurevox.HubSecurite
```

Optional menu shortcut:

```bash
wget --no-continue -O INSTALLER-RACCOURCI-FLATPAK.sh \
  https://github.com/MrAurevo/Hub-Securite-Linux/releases/latest/download/INSTALLER-RACCOURCI-FLATPAK.sh
bash ./INSTALLER-RACCOURCI-FLATPAK.sh
```

To update, install the newer bundle the same way: your settings are kept. Uninstall with `flatpak uninstall org.mraurevox.HubSecurite` (add `--delete-data` to remove its settings too).

⚠️ The Flatpak can read your whole file system and run commands on the host (`flatpak-spawn --host`), because its job is to audit the host. It is not sandboxed in practice: install it only from the official releases. See [SECURITY.md](SECURITY.md).

## Privacy

- No telemetry, no account, no analytics.
- With the default settings, the app makes **no network connection at startup**. The update check (`api.github.com`) is **off by default**; turn it on in **Preferences** if you want it. It only shows the commands to install a newer version, it never installs anything itself.
- On Arch-based systems, **Audit → Scan** and **RepoRadar → Analyse** run `checkupdates`, which downloads the package databases from your mirrors. Other checks stay on this computer.
- Settings and results stay on this computer, in `~/.config/Mr-Aurevo-X/hubs/securite/` (Flatpak: `~/.var/app/org.mraurevox.HubSecurite/config/Mr-Aurevo-X/hubs/securite/`). The last audit describes your system: keep it private.

Every host and every file is listed in [PRIVACY.md](PRIVACY.md), with how to remove everything.

## Build from source

Run from the source tree, with GTK 4, libadwaita, PyGObject and psutil from your distribution (the script lists the packages if one is missing):

```bash
bash LANCER.sh
```

Run the tests and the linter:

```bash
python3 -m pytest -q
ruff check .
```

Build the Flatpak bundle (needs `flatpak-builder`; the GNOME runtime and SDK named in `packaging/flatpak/org.mraurevox.HubSecurite.yml` are installed from Flathub for your user):

```bash
bash packaging/build-flatpak.sh
flatpak install --user -y --reinstall dist/org.mraurevox.HubSecurite.flatpak
```

## Support the project

If the app saves you time, you can support the author: https://mraurevo.com/#support. Donations are voluntary, not a license fee, and buy no support, update or right; see [TERMS.md](TERMS.md).

## Security

Please report vulnerabilities privately: see [SECURITY.md](SECURITY.md).

## Contributing

Issues are welcome (bugs, ideas); pull requests are not accepted.

## Disclaimer

> [!IMPORTANT]
> **Provided as is, without warranty of any kind.** You use it at your own risk. To the extent permitted by law, the author is not liable for any damage or loss of data.
>
> **The only official downloads are the [releases of this repository](https://github.com/MrAurevo/Hub-Securite-Linux/releases).** The author is not responsible for copies, modified versions or downloads offered anywhere else.

## License

Hub Sécurité is free software under the GNU General Public License, version 3 or later: GPL-3.0-or-later, see [LICENSE](LICENSE) ([French summary](LICENSE.fr.md)). Third-party components are listed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md); name and logo in [TRADEMARK.md](TRADEMARK.md).


Copyright © 2026 Mr-Aurevo-X

---

https://mraurevo.com
