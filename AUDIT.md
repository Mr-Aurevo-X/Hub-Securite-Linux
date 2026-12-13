# Audit Hub Sécurité (Linux) — branche `verif/linux-audit`

Date : 2026-12-13 · base : `main` @ 588d690 (VERSION 1.3.5) · machine : CachyOS, Python 3.14, Flatpak 1.18.6.

Aucune action de durcissement n'a été appliquée sur la machine hôte : les actions
privilégiées (chmod, chattr, pkexec) sont testées dans des dossiers temporaires avec
pkexec simulé. L'app a été lancée avec une config jetable (`XDG_CONFIG_HOME`).

## 1. Build depuis zéro

| Étape | Résultat |
|---|---|
| `python3 -m venv` + `pip install -r requirements.txt` | OK (PyGObject compilé, psutil 7.2.2) |
| `bash install.sh --skip-deps` (HOME jetable) | OK : app, lanceur, `.desktop` installés |
| `make dist` | OK, mais tarball nommé `Gest_Linux_Pro-1.3.5.tar.gz` (voir §6) |
| `packaging/build-flatpak.sh` (runtime 49, manifest d'origine) | OK, bundle 372 Ko, metainfo + .desktop validés |
| `flatpak-builder`, manifest corrigé avec runtime 49 (test des permissions) | OK : psutil compilé hors ligne, métadonnées réduites à ipc, network, x11/wayland, dri, host, `org.freedesktop.Flatpak` |
| `packaging/build-flatpak.sh` (runtime 51) | OK : GTK 4.24, libadwaita 1.10, Python 3.14.10, psutil 7.2.2 ; bundle installé pour test |
| `install.sh --skip-deps` **sans rsync** (PATH sans rsync) | échouait en pratique : `ui_kit/` non copié → corrigé, app importable |
| `shellcheck -S warning` | 1 faux positif (`LANCER.sh` SC2163, `export "${_line}"` voulu) |
| `gitleaks git` (27 commits) | aucun secret |

Remarque : `requirements.txt` force la compilation de PyGObject (venv) alors que `LANCER.sh`
utilise les paquets système ; le nouveau README documente `LANCER.sh`, les tests et le build Flatpak.

## 2. Lancement et écrans (vérifié en lançant l'app)

Les 8 écrans s'ouvrent sans exception (pilotage GTK réel, capture de chaque page) :
Audit, Sécurité, Durcissement, FileGuard, Certificats, RepoRadar, Secrets, Permissions.
Au premier lancement, une boîte « Langue / Language » s'affiche (voulu).

Fonctions exécutées (lecture seule) : audit (17 contrôles, 3,8 s), inventaire de
115 certificats, RepoRadar (59 sources pacman + remotes Flatpak), permissions `~/.ssh` / `~/.gnupg`,
scan de secrets sur un dossier de test, FileGuard (baseline puis détection d'un fichier modifié).

**Dans le sandbox Flatpak** (build corrigé, GNOME 49 puis 51, permissions réduites) : les 8 écrans s'ouvrent sans
erreur et la page Sécurité est remplie par les commandes hôte (ufw actif, utilisateurs,
gouverneur ; `pkexec` trouvé sur l'hôte). Audit, certificats et RepoRadar donnent **exactement**
les mêmes résultats qu'en natif (115 certificats, 62 sources ; score 92, puis 86 quand une
mise à jour pacman est arrivée sur la machine, en natif comme en Flatpak).

**Réseau au démarrage, mesuré** (appels HTTP interceptés) : prefs sans la clé → **0 appel** ;
case cochée → 1 appel, `api.github.com/repos/Mr-Aurevo-X/Hub-Securite-Linux/releases/latest`.

## 3. Corrigé sur cette branche

1. **Flatpak lisait le `/etc` du runtime GNOME, pas celui de l'hôte.** Mesuré dans le
   sandbox : 294 certificats au lieu de 115, 4 sources RepoRadar au lieu de 59, audit
   sshd_config / comptes / MAC faux, score 92 au lieu de 79. Ajout de
   `host.etc_path()` (→ `/run/host/etc` sous Flatpak), utilisé par l'audit
   (`passwd`, `ssh/sshd_config`, `selinux/config`), les certificats et RepoRadar.
   Le contrôle AppArmor/SELinux teste `/sys` sur l'hôte via `flatpak-spawn` (`test -e`).
2. **Durcissement « ~/.ssh » pouvait chmod un fichier système en root.** `is_file()`
   suit les liens : `~/.ssh/id_rsa -> /etc/passwd` déclenchait `pkexec chmod 0600 /etc/passwd`.
   Les liens symboliques sont désormais ignorés, et `_chmod_path` refuse tout lien.
3. **Annulation du durcissement** : le journal enregistre le mode précédent de chaque
   chemin modifié ; `hardening.undo_last("chmod_ssh" | "chmod_home")` le restaure.
   (Pare-feu : se désactive depuis la page Sécurité.) Bouton **Annuler** sur la page Durcissement
   (1.3.7) : grisé s'il n'y a rien à annuler, résumé des droits restaurés puis confirmation.
4. **FileGuard « Figer » sans retour arrière** (`chmod 0400` + `chattr +i` via pkexec) :
   le mode d'origine est mémorisé et `fileguard.unfreeze()` retire `+i` et le restaure.
   Bouton **Dégeler** sur la page FileGuard (1.3.7) : grisé si rien n'est figé, cible le fichier
   sélectionné s'il est figé (sinon tous), résumé puis confirmation ; même élévation pkexec.
5. **Scan de secrets** :
   - lisait chaque fichier en entier pour en tester 8 Ko → lecture bornée, fichiers > 2 Mio ignorés ;
   - ne voyait jamais `.env`, `.env.*`, `.netrc`, `.npmrc`, `.pypirc`, `.git-credentials`,
     `*.pem`, `*.key`, `*.conf` → couverts (les dossiers cachés restent exclus) ;
   - règles ajoutées : jetons GitHub, GitLab, Slack, clé API Google ;
   - **les secrets apparaissaient en clair** dans l'UI, le rapport exporté et
     `secrets-ignore.json` → valeurs masquées (4 premiers caractères + « … ») ;
   - ignorer une règle (« SK ») masquait aussi toute ligne contenant « SK » → un nom de
     règle n'ignore plus que cette règle.
6. **Vérification des MAJ GitHub désactivée par défaut** (décision produit) : aucun appel
   réseau au démarrage sauf si l'utilisateur coche la case. README, LEGAL, RGPD (in-app),
   metainfo et libellé des réglages mis à jour.
7. Manifest Flatpak : runtime GNOME 51 (49 est en fin de vie depuis le 18/10/2026),
   permissions réduites, psutil épinglé (§4).
8. Liens `github.com/Mr-Aurevo-X/Hub-Securite/releases` (dépôt inexistant) →
   `Hub-Securite-Linux` dans `install.sh` et `packaging/COMPAT.md` ; `ui_kit/` manquait dans `MANIFEST`.
9. `install.sh` sans rsync ne copiait pas `ui_kit/` : l'app installée ne pouvait pas démarrer.
12. **Icônes cassées dans le Flatpak** (8 sur 17 : barre latérale, en-tête) : le sandbox voit le
    thème Breeze de l'hôte (`/run/host/share/icons`) sans pouvoir y résoudre ces noms, et GTK
    dessinait « image-missing ». Sous Flatpak, si une icône témoin manque, l'app passe
    `gtk-icon-theme-name` à Adwaita (fourni par le runtime) ; il ne reste alors aucune icône
    manquante. En natif rien ne change. La page Permissions utilise `channel-secure-symbolic`
    (cadenas présent partout) au lieu de `folder-lock-symbolic`, absent d'Adwaita et de Breeze.
10. **Licence et fichiers légaux alignés sur l'app Windows `Hub-Securite`** : GPL-3.0-or-later
    (texte `LICENSE` identique à la référence), plus `LICENSE.fr.md`, `NOTICE`, `PRIVACY.md`
    (appels réseau et fichiers XDG réels), `SECURITY.md`, `TERMS.md`, `TRADEMARK.md`,
    `THIRD_PARTY_NOTICES.md` (psutil 7.2.2, seul composant tiers embarqué). En-têtes SPDX
    ajoutés aux 5 scripts qui n'en avaient pas ; `LEGAL.md` (affiché dans l'app) ne dit plus
    « tous droits réservés » et renvoie aux nouveaux fichiers ; `COPYRIGHT`, `MANIFEST`,
    `make dist`, `install.sh` et le Flatpak embarquent ces fichiers. La phrase PolyForm de la
    référence Windows n'est pas reprise : ce dépôt est sous GPL depuis son premier commit.
11. **README en anglais**, structure du README Windows (accroche, badges release / licence /
    « Linux (Flatpak) », Features, Install Flatpak uniquement avec `releases/latest/download` et
    contrôle SHA-256, Privacy, Build from source, License).

Tests : 154 → 175, tous verts (durcissement + annulation + symlinks, FileGuard gel/dégel,
secrets, `/etc` hôte sous Flatpak, défaut opt-in de la vérif. MAJ).

## 4. Manifest Flatpak

| Permission | Avant | Après | Pourquoi |
|---|---|---|---|
| `--filesystem=host` | oui | oui | scan du dossier personnel + `/run/host/etc` |
| `--talk-name=org.freedesktop.Flatpak` | oui | oui | toutes les commandes hôte (`flatpak-spawn --host`) ; **évasion du sandbox par conception** |
| `--share=network` | oui | oui | uniquement la vérif. MAJ opt-in |
| `--socket=session-bus`, `--socket=system-bus` | oui | **retiré** | bus complets inutiles : l'app n'utilise D-Bus que pour `Gio.Notification` (portail) |
| `--system-talk-name=org.freedesktop.PolicyKit1` / `systemd1` | oui | **retiré** | pkexec et systemctl tournent sur l'hôte |
| `--talk-name=org.freedesktop.Notifications` | oui | **retiré** | `Gio.Notification` passe par le portail |
| `--filesystem=xdg-config/hub-securite:create`, `xdg-data/hub-securite:create` | oui | **retiré** | déjà couverts par `host` (et la config vit sous `Mr-Aurevo-X/hubs/securite`) |

psutil était installé par `pip` **avec réseau pendant le build** (non reproductible,
refusé sur Flathub) → archive PyPI 7.2.2 épinglée par sha256, build hors ligne.

## 5. Sécurité

- **Secrets commités** : aucun (gitleaks, historique complet).
- **Injection shell** : aucun `shell=True` / `os.system`. pkexec toujours en argv.
  Les scripts générés (`core/updater.py`, `core/packages.py`, `core/jobs.py`) citent les chemins et textes avec `updater._shell_quote`.
- **Élévations atteignables depuis l'UI** (toutes derrière un dialogue de confirmation sauf mention) :
  - Pare-feu : `pkexec ufw --force enable` / `disable`, `pkexec systemctl start|stop firewalld`, `pkexec ufw status verbose` (lecture).
  - Utilisateurs : `pkexec usermod --lock|--unlock <nom>` (nom validé par regex). **Permet de verrouiller son propre compte** (§7).
  - Gouverneur CPU : `pkexec python3 -c <code>` avec valeur en liste blanche. **Pas de confirmation**, et polkit affiche « python3 » à l'utilisateur, ce qui est peu parlant.
  - Durcissement : `pkexec chmod` (seulement si le chmod normal échoue).
  - FileGuard : `pkexec chmod 0400`, `pkexec chattr +i` (fichier résolu sous `$HOME` uniquement).
- **Code mort privilégié** : ~1 500 lignes de `ui/main_window.py` héritées de Gest_Linux_Pro
  (nettoyeur, désinstallation de paquets, restauration/suppression de snapshots, kill/renice
  de processus, services, MAJ paquets via pkexec) et `core/{cleaner,packages,snapper,timers,backup,process,services,fleet}`.
  Inatteignables aujourd'hui (`coerce_page` ramène toute page inconnue sur l'Audit),
  mais `main_window` importe encore `ui.pages.machine/fleet/timers/disk_usage/sessions`
  qui **n'existent pas**. À supprimer (gros diff, non fait ici).
- **Réseau** : sans opt-in, plus aucun appel réseau de l'app au démarrage. Restent :
  la vérif. MAJ opt-in (`api.github.com` uniquement, HTTPS forcé, hôtes en liste blanche),
  et `checkupdates` (Audit → Scanner, RepoRadar → Analyser) qui contacte les miroirs Arch (documenté dans PRIVACY.md). La description GitHub
  dit « 100% local » : c'est vrai par défaut mais pas en absolu (audit → miroirs, MAJ opt-in).

## 6. Cohérence

- Version 1.3.5 identique : `VERSION`, README, metainfo, release GitHub `v1.3.5`
  (bundle + `LEGAL.md` identique au dépôt). Hub Sécurité n'a aucune release dans
  `linux-flatpak-releases` (normal : ses releases sont dans son propre dépôt).
- Licence GPL-3.0-or-later partout (sources, metainfo `project_license`, `COPYRIGHT`, `LEGAL.md`,
  `NOTICE`, badge du README). **Reste sur GitHub (non modifié, consigne)** : le topic
  `polyform-noncommercial` contredit la licence ; à retirer à la main.
- `Makefile` / tarball / `MANIFEST` : nommés `Gest_Linux_Pro` (copie de l'ancien projet).
- `packaging/public-readme-{flatpak,native}.md.in` : contenu de **Crypto Tracker** (CoinGecko, `crypto-tracker/`).
- `packaging/sync-public-readmes.sh` : pousse `LEGAL-Hub-Securite.md` vers `linux-releases`
  (dépôt inexistant) et `linux-flatpak-releases` (fichier absent là-bas) → script obsolète.
- `docs/superpowers/*` : plans de « Gest v2 », pas de ce hub.

### Chemins de release non-Flatpak (signalés, non développés — releases = Flatpak uniquement)
- `make dist` (tarball source), `make deb` + `packaging/build-deb.sh`.
- `core/updater.py` : canal « native » (`Mr-Aurevo-X/linux-releases`, inexistant ;
  `install_native_tarball` lance `install.sh` d'une archive). `update_channel()` renvoie
  toujours `flatpak`, donc code mort — à supprimer.
- `install.sh` / `INSTALLER-RACCOURCI.sh` : installation native en `~/.local` (dev local).

## 7. Reste à faire / questions produit

1. ~~Boutons UI « Annuler » et « Dégeler »~~ : faits en 1.3.7 (§3, points 3 et 4).
2. Interdire de verrouiller **son propre** compte (page Sécurité) ? Aujourd'hui possible après confirmation.
3. Confirmation avant changement de gouverneur CPU, et remplacer `pkexec python3 -c` par une commande lisible (ex. `cpupower`) ?
4. Prefs existantes : `save_settings` écrit tous les défauts ; les utilisateurs actuels ont donc
   probablement `"auto_update_on_startup": true` enregistré sans l'avoir choisi. Conformément à la
   consigne, seules les prefs **sans** la clé passent à « désactivé ». Migrer aussi les autres ?
5. Supprimer le code mort Gest_Linux_Pro (§5) et le canal natif de l'updater.
6. FileGuard : un fichier devenu illisible est signalé « disparu » ; limite silencieuse de 400 fichiers par chemin.
7. Scan de secrets : les dossiers cachés (`~/.aws`, `~/.config`, …) restent exclus — choix de performance à confirmer.
   Le contrôle « secrets » de l'audit s'arrête aux **400 premiers fichiers texte** dans l'ordre du
   parcours : sur cette machine, ce sont des artefacts de build d'un seul projet de `~/Documents`,
   donc le reste du dossier personnel n'est jamais lu (constaté : même résultat avant/après la branche).
   Il faudrait prioriser les emplacements probables ou parcourir en largeur.
8. RepoRadar : tout hôte hors liste blanche est « warn » (57/59 miroirs Arch officiels sur cette machine) ; pré-remplir les miroirs officiels ?
9. Renommer `Gest_Linux_Pro` (Makefile, MANIFEST), corriger/supprimer les modèles README publics et `sync-public-readmes.sh`, retirer le topic `polyform-noncommercial`, aligner la description GitHub (« 100% local »).
10. Ruff : 74 avertissements de style préexistants (aucun nouveau).
11. Bundle de test installé (`flatpak install --user --reinstall`, d’abord en runtime 49) et lancé par un vrai
    `flatpak run` depuis le raccourci du Bureau : l'app démarre avec les permissions réduites.
    Restent à valider à la main : notifications via le portail et lecteur d'écran (bus
    d'accessibilité), maintenant que les sockets de bus complets sont retirés.
    À 18:26, le relancement (build GNOME 51) a échoué pour **toutes** les applis Flatpak
    (`bwrap: Can't find source path /run/user/1000/doc/by-app/...`) : le montage FUSE du portail de
    documents a disparu alors que `xdg-document-portal` est actif. Problème de l'hôte, à régler par
    `systemctl --user restart xdg-document-portal` (non fait sans accord).
