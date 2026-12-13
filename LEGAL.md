<!-- lang:fr -->
# Mentions légales — Hub Sécurité

**Copyright © 2026 Mr-Aurevo-X.** Tous droits réservés sur le nom, les marques et les visuels.

Le code source est un logiciel libre sous licence [GPL-3.0-or-later](LICENSE).

## Conditions d’utilisation (CGU)

1. Hub Sécurité est un utilitaire d’audit **local-first** pour Linux (GTK 4 / libadwaita).
2. Le logiciel est fourni « en l’état », sans garantie d’aucune sorte (GPL §15–16).
3. Vous êtes seul responsable des lectures système (journaux, permissions, ports).
4. Usage autorisé : personnel ou professionnel sur des systèmes que vous administrez légitimement.
5. Toute copie ou redistribution doit respecter la GPL-3.0-or-later.
6. Pas d’installation automatique : la vérif. GitHub n’affiche que des commandes à copier-coller.

## Vie privée (RGPD)

Mr-Aurevo-X **ne collecte aucune donnée personnelle**. Pas de compte, pas de télémétrie, pas de publicité, pas de revente.

- Stockage local : `~/.config/Mr-Aurevo-X/hubs/securite/`
- **Vérif. versions au démarrage** (Préférences, **désactivée par défaut**, à activer soi-même ; aucun appel réseau au démarrage sinon) : GET `api.github.com/repos/Mr-Aurevo-X/Hub-Securite-Linux/releases` (lecture seule). GitHub peut voir IP / User-Agent selon **sa** politique.
- **Audit :** contrôles locaux (firewall, permissions, secrets, fail2ban, `ss`, AppArmor / SELinux, comptes). `checkupdates` (Arch) peut contacter les miroirs de paquets ; `pacman -Qqu` reste sur le cache local.
- Dons : Discord / crypto (in-app), sur clic.

Droit belge.

Contact : dépôt `Mr-Aurevo-X/Hub-Securite-Linux`.

<!-- lang:en -->
# Legal notice — Hub Sécurité

**Copyright © 2026 Mr-Aurevo-X.** All rights reserved on the name, marks, and artwork.

Source code is free software under [GPL-3.0-or-later](LICENSE).

## Terms of use

1. Hub Sécurité is a **local-first** Linux audit utility (GTK 4 / libadwaita).
2. The software is provided “as is”, without warranty of any kind (GPL §§15–16).
3. You are solely responsible for the system reads you trigger (logs, permissions, ports).
4. Permitted use: personal or professional on systems you legitimately administer.
5. Any copy or redistribution must follow GPL-3.0-or-later.
6. No automatic installer: the GitHub check only shows copy-paste commands.

## Privacy (GDPR)

Mr-Aurevo-X **collects no personal data**. No account, no telemetry, no ads, no resale.

- Local storage: `~/.config/Mr-Aurevo-X/hubs/securite/`
- **Startup version check** (Preferences, **off by default**, opt-in; no network call at startup otherwise): GET `api.github.com/repos/Mr-Aurevo-X/Hub-Securite-Linux/releases` (read-only). GitHub may see IP / User-Agent under **its** policy.
- **Audit:** local checks (firewall, permissions, secrets, fail2ban, `ss`, AppArmor / SELinux, accounts). Arch `checkupdates` may contact package mirrors; `pacman -Qqu` stays cache-only.
- Donate links on click.

Belgian law.

Contact: repo `Mr-Aurevo-X/Hub-Securite-Linux`.
