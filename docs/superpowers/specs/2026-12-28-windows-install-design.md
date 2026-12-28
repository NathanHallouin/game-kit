# `game` compilé pour Windows, installé en une commande

## Intention
Démarrer un jeu sur n'importe quel PC Windows sans cloner le dépôt ni installer Python, `uv` ou WSL :

    irm https://raw.githubusercontent.com/NathanHallouin/game-kit/main/install.ps1 | iex
    game setup
    game new mon-rpg

## Constat de départ
Hors installation `--editable`, `game new` échoue (modèles, scripts et skills absents du paquet) et laisse un dossier à moitié créé. Le CLI suppose WSL partout (`/mnt/c`, `wslpath`).

## Objectifs
- `game.exe` autonome : Python, modèles, scripts et skills dans un seul fichier.
- Toutes les commandes fonctionnent nativement sous Windows 10/11 64 bits.
- L'installateur vérifie l'empreinte SHA-256, ne demande pas les droits administrateur, ajoute `game` au PATH de l'utilisateur ; le relancer met à jour.
- `game new` ne laisse rien derrière lui en cas d'échec.
- Un tag `vX.Y.Z` compile, teste et publie la version sur GitHub.
- L'usage depuis WSL (installation depuis les sources) continue de fonctionner.

## Hors périmètre
Binaire Linux ou macOS, signature du `.exe`, `winget`/PyPI, commande de mise à jour intégrée.

## Approches
- **PyInstaller + GitHub Releases, retenue** : garde le code Python ; fichier unique. Contrepartie : `.exe` non signé, qu'un antivirus peut signaler à tort.
- **Paquet Python (`uv tool install`)** : plus simple, mais exige `uv`, et n'est pas compilé.
- **Réécriture en Rust** : binaire plus petit, mais tout le code et les tests à refaire sans gain pour l'utilisateur.

## Décidé avec l'utilisateur
Dépôt public `NathanHallouin/game-kit`, version 0.2.0, cible Windows native.

## Mes choix
- `game setup` reste une étape séparée, avec confirmation ; sous Windows il propose aussi Git (qui contient Git LFS).
- Installation dans `%LOCALAPPDATA%\Programs\game-kit`, projets dans `%USERPROFILE%\Games`.
- Les noms réservés par Windows (`con`, `nul`, `com1`…) sont refusés partout.
