# Terms of use — Hub Sécurité

Publisher: Mr-Aurevo-X · Product: Hub Sécurité for Linux (repository `Hub-Securite-Linux`,
Flatpak `org.mraurevox.HubSecurite`)

These terms describe how Hub Sécurité is provided. They do not restrict the rights the license
gives you.

## 1. License

Hub Sécurité is free software under the GNU General Public License, version 3 or (at your
option) any later version (`GPL-3.0-or-later`, file `LICENSE`). You may use it for any purpose,
study and change it, and share it, changed or not, under the conditions of that license.
Nothing in these terms limits those rights.

Source code: <https://github.com/Mr-Aurevo-X/Hub-Securite-Linux>.
Official builds: the Flatpak bundles in the GitHub Releases of that repository.

The names "Mr-Aurevo-X", "Hub Sécurité" and "PC Command" and the app icons are covered by
`TRADEMARK.md`.

## 2. No warranty

Hub Sécurité is provided **as is, without warranty** of any kind, to the extent permitted by
applicable law (sections 15 and 16 of the GPL). You are responsible for how you run and
configure it. Mr-Aurevo-X is not responsible for modified versions distributed by others.

## 3. What the audit results mean

Hub Sécurité is **not an antivirus** and does not protect your computer. The audit, RepoRadar,
the secret scan and the other modules read settings and files and show **heuristic** findings
and a score. A finding can be a false alarm (the secret scan in particular), and a good score or
an empty list **does not mean that your system is safe or free of malware**. Check any finding
before you act on it.

## 4. No updates guaranteed

There is no obligation to publish future versions, fixes or compatibility updates. The app has
no automatic updater. The version check is **off by default**; if you turn it on and it finds a
newer release, it only shows the commands to download and install it yourself.

## 5. Your responsibility

Some actions change your system and ask for your administrator password through polkit
(`pkexec`): turning the firewall on or off, locking or unlocking a user account, changing the
CPU governor, the hardening actions (`chmod` on `~/.ssh`, `~/.gnupg` and your home folder) and
FileGuard's **freeze** (`chmod 0400` and `chattr +i` on a file in your home folder). Each asks
for confirmation first, except the CPU governor; the choice remains yours. Locking your own
account can prevent you from logging in again. Back up before changing permissions.

The Flatpak needs broad permissions (whole file system, and running commands on the host
through `flatpak-spawn --host`) because its job is to audit the host system: it is **not
sandboxed** in practice. Install it only from the official releases. Each release can be
checked with the SHA-256 shown on the release page.

## 6. Donations

Donations are **voluntary**. They are **not** a license fee and do not buy support, updates or
any right. They cannot be refunded: crypto transactions are irreversible. Check the address
**and** the network before you send anything. Copy addresses from the app or the official page
<https://github.com/Mr-Aurevo-X#user-content-support>, never from a screenshot.

## 7. Issues and contributions

Issues are welcome (bugs, ideas). Pull requests are not accepted. Security problems: see
`SECURITY.md` (private reporting).

## 8. Governing law

Belgian law, subject to the mandatory consumer protection rules of your country.
