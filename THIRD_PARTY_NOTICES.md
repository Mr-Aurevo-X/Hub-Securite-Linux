# Third-party notices — Hub Sécurité

Hub Sécurité is licensed under GPL-3.0-or-later (see `LICENSE`).

## Summary

The Flatpak bundle (`org.mraurevox.HubSecurite`) contains only the app's own code.

Provided by the GNOME Flatpak runtime (`org.gnome.Platform`), not bundled in the app, each under
its own license:

| Component | License | Use |
|---|---|---|
| Python | PSF-2.0 | interpreter |
| GTK 4 | LGPL-2.1-or-later | user interface |
| libadwaita | LGPL-2.1-or-later | user interface |
| PyGObject | LGPL-2.1-or-later | Python bindings for GTK |
| GLib / GIO | LGPL-2.1-or-later | base library |

Native install (`install.sh`, `LANCER.sh`): the same components come from your distribution's
packages (see `requirements.txt` and `packaging/COMPAT.md`); nothing third-party is copied.

Programs started on the host and not distributed with the app: `pkexec` (polkit), `ufw`,
`firewall-cmd`, `systemctl`, `usermod`, `chmod`, `chattr`, `ss`, `checkupdates` / `pacman`,
`apt`, `dnf`, `zypper`, `flatpak`, `powerprofilesctl`, `flatpak-spawn`.

The interface kit in `ui_kit/` (Uni-UI) is part of this project, by the same author, under
GPL-3.0-or-later.
