# game-kit

Base réutilisable pour créer des jeux : Pixal3D → Blender → Krita → Godot ou Unity, en 2D ou 3D.

## Installation (Windows 10/11 64 bits)
Dans PowerShell, sans Python ni droits administrateur :

    irm https://raw.githubusercontent.com/NathanHallouin/game-kit/main/install.ps1 | iex

Puis, une fois :

    game setup                 # Git, Blender, Krita, Godot ; ou : game setup --engine unity
    game doctor

Relancer la première commande met `game` à jour ; `game update`, dans un projet, y recopie ensuite les nouveaux scripts et skills.
`game.exe` n'est pas signé : un antivirus peut le signaler à tort.
Désinstaller : supprimer `%LOCALAPPDATA%\Programs\game-kit` et le retirer du PATH.

## Nouveau jeu
    game new mon-rpg --mode 3d
    game new mon-platform --mode 2d --engine unity

Le projet est créé dans le dossier `Games` de ton dossier utilisateur Windows (`--dir` ou `GAMEKIT_HOME` pour changer).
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

## Développement
Depuis WSL ou Windows, avec `uv` ; depuis WSL, `game` pilote les mêmes outils Windows :

    uv tool install --editable .
    uv run pytest
    uv run --no-project --python 3.11 --with bpy --with pytest pytest -c /dev/null --rootdir . tests/test_blender.py

Compiler, sous Windows :

    uv run --group build python packaging/build.py
    uv run python packaging/smoke.py dist/game-windows-x64.exe

Publier : changer la version dans `cli/gamekit/__init__.py`, puis `git tag vX.Y.Z && git push origin main vX.Y.Z`. GitHub teste, compile et publie.
