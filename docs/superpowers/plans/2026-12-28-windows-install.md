# Windows Install Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: superpowers:executing-plans (Native). Steps use checkbox (`- [ ]`) syntax.

**Goal:** `game.exe` autonome pour Windows, installé par une commande PowerShell.
**Architecture:** `tools.WINDOWS` est le seul test de plateforme ; les données du kit sont embarquées sous `gamekit/_kit` (wheel et PyInstaller), avec repli sur la racine du dépôt en développement. GitHub Actions compile et publie sur tag.
**Tech Stack:** Python ≥ 3.11 sans dépendance, uv, PyInstaller, PowerShell 5.1+, GitHub Actions.
**Spec:** ../specs/2026-12-28-windows-install-design.md

## Global Constraints
- Pas de dépendance à l'exécution ; pas de droits administrateur.
- Windows 10/11 64 bits ; WSL depuis les sources continue de marcher.
- Fichiers texte toujours écrits et lus en UTF-8.
- Chaque erreur dit l'étape, la cause, le remède.

## Review Focus
- Sortie redirigée sous Windows (assistant, pipe) : pas de crash sur `→` ou les accents.
- PATH utilisateur contenant `%VAR%` : conservé tel quel par l'installateur.
- Nom réservé par Windows (`con`) : refusé avec un message clair.
- Blender lancé depuis le `.exe` : n'hérite pas des DLL de PyInstaller.
- Dossier utilisateur avec accents ou espaces.

### Task 1: CLI natif Windows et données embarquées
Files: `cli/gamekit/{__init__,tools,project,assets,doctor,guard,cli}.py`, `pyproject.toml`, `tests/`
Produces: `tools.WINDOWS: bool`, `tools.patterns() -> dict[str, list[str]]`, `project.KIT`, `game --version`
- [ ] Tests : chemins d'outils, `arg`, `games_dir`, `add C:\…`, `setup` sous Windows ; nom réservé ; dossier nettoyé après échec ; wheel contenant le kit ; stdout cp1252
- [ ] Échec constaté → code → `uv run pytest` vert sous Linux et sous Windows

### Task 2: exécutable
Files: `packaging/entry.py`, `packaging/build.py`, `packaging/smoke.py`
Produces: `dist/game-windows-x64.exe` et `dist/game-windows-x64.exe.sha256` (`<hash>  <nom>`)
- [ ] `smoke.py <exe>` : `--version`, `new` pour godot/unity × 2d/3d, skills présents, `update` sans changement
- [ ] Compilé et passé sous Windows

### Task 3: installateur
Files: `install.ps1`, `packaging/test_install.ps1`
Consumes: les deux fichiers de la tâche 2. Variables : `GAMEKIT_INSTALL_URL`, `GAMEKIT_INSTALL_DIR`, `GAMEKIT_NO_PATH`
- [ ] Essais : installation, relance (mise à jour), empreinte fausse refusée sans toucher à l'existant, PATH avec `%VAR%` conservé et sans doublon

### Task 4: publication
Files: `.github/workflows/build.yml`, `.gitattributes`, `README.md`
- [ ] CI : tests Linux et Windows, compilation, smoke, installateur ; sur tag, version vérifiée puis release
- [ ] Dépôt public créé, tag `v0.2.0`, installation réelle depuis l'URL publique
