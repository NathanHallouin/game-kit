# game-kit : document de conception

## Intention
Un dépôt unique qui sert de base à tous les jeux. Une commande crée un projet avec la chaîne Pixal3D → Blender → Krita → moteur choisi (Godot ou Unity) prête : dossiers, outils vérifiés, scripts, skills pour les assistants (Claude Code, Codex, Mistral Vibe). La demande : « la solution la plus complète et la plus simple », pour « créer tout type de jeux » : la base ne suppose aucun genre.

## Objectifs
- Créer un projet qui se lance, en 2D ou en 3D, en une commande (`--mode 2d|3d` : caméra et scène de départ adaptées ; les deux chaînes restent disponibles dans chaque projet).
- Faire passer un objet de l'image à Godot avec une commande par étape automatisable.
- Mêmes consignes pour les trois assistants.

## Hors périmètre (v1)
- Unreal et moteurs web (v1). La structure les permet.
- Génération Pixal3D automatisée ou locale.
- Squelette et animation automatisés (ils sont guidés par un skill).
- Consoles, multijoueur en ligne, mécaniques propres à un genre.
- Publication sur PyPI, interface graphique.

## À éviter
Un CLI qui cache les outils : chaque étape doit rester faisable à la main, avec des fichiers ordinaires.

## Contraintes
- Agent et CLI dans WSL2 (zsh) ; Blender, Krita et Godot sous Windows, lancés par leurs `.exe` avec des chemins convertis.
- Projets sur `C:` (par défaut `C:\Users\<utilisateur>\Games`, modifiable).
- RTX 4060 8 Go, 32 Go de RAM.
- Python et `uv` présents ; Node absent.

## Approches envisagées
- **A. Dépôt modèle + commandes** : lisible, projets autonomes ; les améliorations demandent `update`. **Retenue**, avec un CLI (choix de l'utilisateur).
- **B. Skills globaux** : mise à jour immédiate, mais trois installations différentes et anciens jeux modifiés à leur insu.
- **C. CLI distribué et complet** : confortable à partager, trop à maintenir pour une chaîne pas encore rodée.

## Contenu du dépôt
```
game-kit/
  cli/              commande `game` (Python, installée avec `uv tool install --editable .`)
  core/scripts/     nettoyage Blender, export Krita
  core/skills/      skills communs
  engines/godot/    projet modèle, skills, import
  engines/unity/    projet modèle, skills, import (glTFast pour les .glb)
  tests/
```

## Commandes
| Commande | Effet |
|---|---|
| `game setup` | installe par `winget` les outils manquants, après confirmation |
| `game doctor` | vérifie outils, versions, chemins |
| `game new <nom> [--mode 2d\|3d] [--engine godot\\|unity]` | crée le projet et son dépôt git ; refuse un dossier existant |
| `game asset add <fichier.glb> [--name]` | copie la sortie Pixal3D dans `raw/` |
| `game asset clean <nom> [--triangles N]` | Blender sans interface : allège, met à l'échelle, place l'origine à la base, refait les UV, *bake* la texture |
| `game asset sprites <nom> [--directions N]` | Blender sans interface : rend l'objet en sprites PNG (angles et animations présentes) |
| `game asset textures <nom>` | exporte les `.kra` en PNG |
| `game asset import <nom>` | réexporte depuis le `.blend` avec les textures à jour et copie dans le projet du moteur choisi |
| `game update` | recopie scripts et skills du kit dans un projet ; montre les différences et demande avant d'écraser un fichier modifié |

## Projet créé
```
mon-jeu/
  concepts/  raw/  blender/  textures/  game/
  tools/            copie des scripts
  .agents/skills/   skills (Codex, Mistral Vibe)
  .claude/skills/   copie identique (Claude Code)
  AGENTS.md         conventions ; CLAUDE.md y renvoie
  game.toml         moteur, version du kit, budgets
```
Copies plutôt que liens symboliques, peu fiables entre WSL et Windows. Les fichiers binaires (`.glb`, `.blend`, `.kra`, `.png`) passent par Git LFS.

## Skills
- `concept-image` : préparer une image adaptée à Pixal3D (un objet entier, fond uni, trois quarts) et le générer sur la démo Hugging Face.
- `asset-cleanup` : utiliser `asset clean`, contrôler le résultat, savoir quand retoucher à la main.
- `textures` : Krita pour couleurs et style, peinture de texture Blender pour les raccords.
- `godot-integration` / `unity-integration` : import, collisions, scènes (seul celui du moteur choisi est copié).
- `sprites-2d` : sprites rendus depuis Blender ou dessinés dans Krita, planches, import 2D.
- `characters` : refaire le maillage, poser le squelette et animer dans Blender, à la main et pas à pas.

## Choix faits sans t'en demander (à corriger si besoin)
- « Tout type » veut dire 2D et 3D, tous genres, avec Godot (par défaut) et Unity en v1.
- Budgets par défaut : 5 000 triangles par objet, texture 1024 px, 1 unité = 1 mètre.
- Python avec `uv`.
- Pas de service payant : Pixal3D via la démo gratuite.

## Vérification
Tests automatiques du CLI (création, refus d'écrasement, chemins, `update`). Essai réel : un objet de test traverse la chaîne 3D puis la chaîne sprites jusqu'à Godot et Unity ; un moteur non installé est signalé comme non vérifié.

## Précisions après relecture (mes choix)
- Taille réelle : option `--height` en mètres sur `asset clean`, 1 m par défaut, mémorisée pour chaque objet.
- `clean`, `textures` et `import` n'écrasent jamais sans confirmation un fichier retouché à la main.

## Laissé à celui qui construit
Découpage du code, bibliothèque de CLI, réglages Blender, gestion détaillée des erreurs (toujours dire l'étape, la cause et le remède).
