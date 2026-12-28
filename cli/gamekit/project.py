import difflib
import os
import re
import shutil
import subprocess
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path

from . import __version__, guard, tools
from .errors import GameError

# Embarqué dans le paquet et le .exe ; à la racine du dépôt en développement.
_BUNDLED = Path(__file__).resolve().parent / "_kit"
KIT = _BUNDLED if _BUNDLED.is_dir() else Path(__file__).resolve().parents[2]
ENGINES = ("godot", "unity")
MODES = ("3d", "2d")

AGENTS = """# {name}

Jeu {mode} avec {engine}. Chaîne : Pixal3D → Blender → Krita → {engine}.

## Conventions
- Noms d'objets : minuscules, chiffres, `-` ou `_`.
- 1 unité = 1 mètre. Budget : 5 000 triangles par objet, texture 1024 px (voir `game.toml`).
- `raw/` n'est jamais modifié. Les retouches se font dans `blender/` et `textures/`.
- Le projet du moteur est dans `game/`.
- Ne passe `--force` qu'avec l'accord de la personne : il écrase ses retouches.

## Commandes
    game doctor
    game asset add <fichier.glb> --name <nom>
    game asset clean <nom> [--height M] [--triangles N]
    game asset textures <nom>
    game asset import <nom>
    game asset sprites <nom> [--directions N]

Les skills de ce projet détaillent chaque étape.
"""


@dataclass
class Project:
    root: Path
    name: str
    engine: str
    mode: str
    triangles: int
    texture_size: int


def check_name(name):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", name):
        raise GameError(f"Nom « {name} » : refusé. Utilise lettres, chiffres, - ou _, sans espace.")
    if re.fullmatch(r"con|prn|aux|nul|(com|lpt)[0-9]", name, re.IGNORECASE):
        raise GameError(f"Nom « {name} » : réservé par Windows. Choisis un autre nom.")


def _write(path, text):
    path.write_text(text, encoding="utf-8", newline="\n")


def games_dir():
    if os.environ.get("GAMEKIT_HOME"):
        return Path(os.environ["GAMEKIT_HOME"])
    if tools.WINDOWS:
        return Path.home() / "Games"
    try:
        win = subprocess.check_output(
            ["powershell.exe", "-NoProfile", "-c",
             "[Console]::OutputEncoding = [Text.Encoding]::UTF8; $env:USERPROFILE"],
            encoding="utf-8", cwd="/mnt/c",
        ).strip()
        return Path(subprocess.check_output(["wslpath", "-u", win], text=True).strip()) / "Games"
    except (OSError, UnicodeDecodeError, subprocess.CalledProcessError):
        return Path.home() / "Games"


def managed(engine):
    """Fichiers du kit recopiés dans un projet : {chemin relatif: source}."""
    files = {f"tools/{p.name}": p for p in (KIT / "core/scripts").glob("*.py")}
    for source in (KIT / "core/skills", KIT / "engines" / engine / "skills"):
        for p in source.rglob("*"):
            if p.is_file():
                for base in (".claude/skills", ".agents/skills"):
                    files[f"{base}/{p.relative_to(source).as_posix()}"] = p
    return files


def _copy(root, rel, source):
    dest = root / rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, dest)
    guard.record(root, [dest])


def create(name, dest, engine="godot", mode="3d"):
    check_name(name)
    if engine not in ENGINES or mode not in MODES:
        raise GameError(f"Création : moteur {ENGINES} et mode {MODES} attendus.")
    root = Path(dest) / name
    if root.exists():
        raise GameError(f"Création : {root} existe déjà. Choisis un autre nom.")
    root.mkdir(parents=True)
    try:
        _fill(root, name, engine, mode)
    except BaseException:
        shutil.rmtree(root, ignore_errors=True)
        raise
    if not shutil.which("git"):
        remedy = "game setup" if tools.WINDOWS else "sudo apt install git git-lfs"
        print(f"Attention : git est absent, le projet n'a pas de dépôt git. {remedy}, puis `git init` dans {root}",
              file=sys.stderr)
    elif not shutil.which("git-lfs"):
        remedy = "game setup" if tools.WINDOWS else "sudo apt install git-lfs && git lfs install"
        print("Attention : git-lfs est absent, les fichiers binaires iraient dans git tel quel. "
              f"Avant le premier commit : {remedy}", file=sys.stderr)
    if shutil.which("git"):
        subprocess.run(["git", "init", "-q", str(root)], check=False)
        subprocess.run(["git", "-C", str(root), "lfs", "install", "--local"], capture_output=True, check=False)
    return root


def _fill(root, name, engine, mode):
    for d in ("concepts", "raw", "blender", "textures"):
        (root / d).mkdir()
        (root / d / ".gitkeep").touch()
    shutil.copytree(KIT / "engines" / engine / "template", root / "game")
    if engine == "godot":
        cfg = root / "game/project.godot"
        _write(cfg, cfg.read_text(encoding="utf-8").replace("@NAME@", name).replace("@MODE@", mode))
    else:
        _write(root / "game/Assets/gamekit_mode.txt", mode + "\n")
    for rel, source in managed(engine).items():
        _copy(root, rel, source)
    _write(root / "game.toml", (
        f'name = "{name}"\nengine = "{engine}"\nmode = "{mode}"\nkit_version = "{__version__}"\n'
        "triangles = 5000\ntexture_size = 1024\n"
    ))
    _write(root / "AGENTS.md", AGENTS.format(name=name, engine=engine, mode=mode.upper()))
    _write(root / "CLAUDE.md", "Lis et suis @AGENTS.md\n")
    _write(root / ".gitignore", (
        ".gamekit/\ngame/.godot/\ngame/Library/\ngame/Temp/\ngame/Logs/\ngame/UserSettings/\n*.blend1\n*~\n"
    ))
    # Mêmes fins de ligne partout : `update` compare les fichiers octet par octet.
    _write(root / ".gitattributes", "* text=auto eol=lf\n" + "".join(
        f"*.{e} filter=lfs diff=lfs merge=lfs -text\n" for e in ("glb", "blend", "kra", "png", "fbx", "wav", "ogg")
    ))


def load(start="."):
    start = Path(start).resolve()
    for d in (start, *start.parents):
        if (d / "game.toml").is_file():
            try:
                c = tomllib.loads((d / "game.toml").read_text(encoding="utf-8"))
                return Project(d, c["name"], c["engine"], c["mode"], c["triangles"], c["texture_size"])
            except (tomllib.TOMLDecodeError, UnicodeDecodeError, KeyError) as error:
                raise GameError(f"Lecture de {d / 'game.toml'} : fichier abîmé ({error}). "
                                "Corrige-le ou restaure-le depuis git.") from error
    raise GameError("Projet : pas de game.toml ici. Place-toi dans un projet créé par `game new`.")


def update(project, confirm):
    """Recopie scripts et skills ; demande avant d'écraser un fichier modifié."""
    changed = []
    for rel, source in sorted(managed(project.engine).items()):
        dest = project.root / rel
        if dest.is_file():
            if dest.read_bytes() == source.read_bytes():
                continue
            if guard.modified(project.root, dest):
                diff = "".join(difflib.unified_diff(
                    dest.read_text(encoding="utf-8", errors="replace").splitlines(True),
                    source.read_text(encoding="utf-8", errors="replace").splitlines(True), rel, f"kit/{rel}"))
                if not confirm(rel, diff):
                    continue
        _copy(project.root, rel, source)
        changed.append(rel)
    return changed
