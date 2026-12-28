# game-kit

Base réutilisable pour créer des jeux : Pixal3D → Blender → Krita → Godot ou Unity, en 2D ou 3D.

## Installation (une fois, dans WSL)
    uv tool install --editable .
    game setup                 # ou : game setup --engine unity
    game doctor

## Nouveau jeu
    game new mon-rpg --mode 3d
    game new mon-platform --mode 2d --engine unity

Le projet est créé dans `Games` de ton dossier Windows (`--dir` ou `GAMEKIT_HOME` pour changer).
Ouvre ensuite Claude Code, Codex ou Vibe dans ce dossier.

## Un objet, de l'image au jeu
1. Générer un `.glb` sur https://huggingface.co/spaces/TencentARC/Pixal3D
2. `game asset add 'C:\Users\<toi>\Downloads\x.glb' --name caisse`
3. `game asset clean caisse --height 0.8`
4. Retoucher (Krita : enregistrer le PNG en `.kra`), puis `game asset textures caisse`
5. `game asset import caisse` (3D) ou `game asset sprites caisse` (2D)

`--force` écrase les retouches.

## Chemins des outils
Détection automatique, sinon `GAMEKIT_BLENDER`, `GAMEKIT_KRITA`, `GAMEKIT_GODOT`, `GAMEKIT_UNITY`.

## Tests
    uv run pytest
    uv run --no-project --python 3.11 --with bpy --with pytest pytest -c /dev/null --rootdir . tests/test_blender.py
