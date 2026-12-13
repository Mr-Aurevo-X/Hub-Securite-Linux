# Security policy — Hub Sécurité

## Supported versions

Only the latest release on <https://github.com/Mr-Aurevo-X/Hub-Securite-Linux/releases/latest>
receives security fixes. Please check that a problem still exists there before reporting it.

## Reporting a vulnerability

Please report security problems **privately**, never in a public issue, pull request or Discord
message:

1. Open <https://github.com/Mr-Aurevo-X/Hub-Securite-Linux/security/advisories/new>
   (repository → **Security** tab → **Report a vulnerability**).
2. Describe the problem, the app version, your distribution, whether you use the Flatpak or a
   native install, and the steps to reproduce. A proof of concept helps, but please do not
   include other people's data.

What to expect: this is a free project maintained by one person in their spare time. You will
get an answer as soon as possible, usually within a few days. Fixes ship as a new release,
credited to you in the release notes if you wish. There is no bug bounty.

## Scope

The app runs as your user, asks for administrator rights through polkit (`pkexec`) for a few
actions, and reads sensitive files, so these matter most:

- a value from outside (file or folder name, repository URL, certificate field, user name, log
  text) reaching a shell or a privileged command as code or as an option;
- a privileged action (`pkexec`) reaching a file or account other than the one shown in the
  confirmation, for example through a symbolic link;
- a privileged action running without its confirmation step;
- a secret value found by the secret scan being written in clear text anywhere;
- network traffic other than what [`PRIVACY.md`](PRIVACY.md) describes.

Out of scope: problems that need an attacker who already runs code as your user or as root, the
intended admin features themselves (they change what you ask them to change), the accuracy of
audit findings (they are heuristic, see `TERMS.md`), modified builds from other sources, and the
Flatpak's broad permissions, which are required and documented (below).

## Design notes

- Commands are always started as an argument list, never through a shell
  (`core/executil.py`: no `shell=True`, no `bash -c`). The scripts written for the update
  terminal quote every value (`updater._shell_quote`).
- Privileged actions use `pkexec` with fixed programs and validated values: user names are
  checked against a strict pattern, the CPU governor and power profile against a list, and the
  firewall, hardening and FileGuard actions take no free text.
- Hardening never applies `chmod` through a symbolic link (a link in `~/.ssh` could otherwise
  point a root `chmod` at a system file). FileGuard resolves the path and refuses anything
  outside your home folder before calling `pkexec chmod` / `chattr +i`.
- Each hardening action records the previous mode of what it changed, and FileGuard records the
  mode of a file before freezing it, so both can be undone.
- The secret scan never follows links, reads at most 2 MiB per file, and masks secret values in
  the list, the exported report and the ignore file.
- The optional update check talks only to `api.github.com` over HTTPS; the updater code accepts
  no other host than GitHub and its release CDNs (plain HTTP and other hosts are refused,
  redirects included). It never downloads or installs anything by itself: it shows the commands
  to run. It is off by default.
- The Flatpak can read the whole file system (`--filesystem=host`) and run commands on the host
  (`--talk-name=org.freedesktop.Flatpak`, used through `flatpak-spawn --host`), because the app
  audits the host system. This is a sandbox escape by design: treat the Flatpak like a native
  program and install it only from the official releases. It has no other bus access.
- Inside the Flatpak, host configuration is read from `/run/host/etc`, not from the runtime's
  own `/etc`.
