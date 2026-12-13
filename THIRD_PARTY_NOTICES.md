# Third-party notices — Hub Sécurité

Hub Sécurité is licensed under GPL-3.0-or-later (see `LICENSE`).

## Summary

The Flatpak bundle (`org.mraurevox.HubSecurite`) contains the app's own code and one
third-party component:

| Component | Version | License | Use |
|---|---|---|---|
| psutil | 7.2.2 | BSD-3-Clause | system metrics, connections, processes |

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

## psutil 7.2.2

Source: <https://github.com/giampaolo/psutil> · License: BSD-3-Clause

```text
BSD 3-Clause License

Copyright (c) 2009, Jay Loden, Dave Daeschler, Giampaolo Rodola
All rights reserved.

Redistribution and use in source and binary forms, with or without modification,
are permitted provided that the following conditions are met:

 * Redistributions of source code must retain the above copyright notice, this
   list of conditions and the following disclaimer.

 * Redistributions in binary form must reproduce the above copyright notice,
   this list of conditions and the following disclaimer in the documentation
   and/or other materials provided with the distribution.

 * Neither the name of the psutil authors nor the names of its contributors
   may be used to endorse or promote products derived from this software without
   specific prior written permission.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS" AND
ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED
WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE
DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT OWNER OR CONTRIBUTORS BE LIABLE FOR
ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES
(INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES;
LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON
ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT
(INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS
SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
```
