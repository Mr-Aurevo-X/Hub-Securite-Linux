# Vie privée / RGPD — Hub Sécurité

Éditeur : Mr-Aurevo-X  
Produit : Hub Sécurité

## Collecte par l'éditeur

Aucune. Pas de télémétrie, pas de compte, pas de tracker. Mr-Aurevo-X ne reçoit aucune donnée personnelle via cette application.

## Données locales

Préférences et caches : `~/.config/Mr-Aurevo-X/hubs/securite/`

Vous pouvez supprimer ce dossier à tout moment.

## Réseau

- **Vérif. versions au démarrage** (Préférences, **désactivée par défaut**, à activer soi-même ; aucun appel réseau au démarrage sinon) : GET `api.github.com/repos/Mr-Aurevo-X/Hub-Securite-Linux/releases` (lecture seule). GitHub peut voir IP / User-Agent selon sa politique.
- **Audit** : `checkupdates` (Arch) peut contacter les miroirs du gestionnaire de paquets. `pacman -Qqu` et les autres contrôles restent locaux (firewall, permissions, secrets, fail2ban, `ss`, AppArmor / SELinux, comptes).
- **Dons / liens externes** : uniquement sur clic.

Pas de cookies posés par l'éditeur.

## Droit applicable

RGPD et droit belge.
