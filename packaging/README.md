# Packaging Hub Sécurité

- `packaging/build-flatpak.sh` → `dist/org.mraurevox.HubSecurite.flatpak`
- `packaging/publish-flatpak-release.sh` → release `vX.Y.Z` sur **Hub-Securite** uniquement
- `packaging/sync-public-readmes.sh` : LEGAL sur les hubs CT (`linux-releases`, `linux-flatpak-releases`) — **pas** de release Gest sur ces hubs
- Templates hub CT : `public-readme-flatpak.md.in`, `public-readme-native.md.in` (référence ; sync README depuis crypto-tracker)

**Flatpak uniquement** (`Hub-Securite/releases`). `install.sh` n’est plus l’install utilisateur.
