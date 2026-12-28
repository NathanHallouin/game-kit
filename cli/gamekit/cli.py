import argparse
import sys

from . import __version__, assets, doctor, project, tools
from .errors import GameError


def ask(question):
    try:
        return input(f"{question} [o/N] ").strip().lower() in ("o", "oui", "y")
    except EOFError:
        return False


def parser():
    p = argparse.ArgumentParser(prog="game", description="Projets de jeu : Pixal3D → Blender → Krita → moteur.")
    p.add_argument("--version", action="version", version=f"game {__version__}")
    sub = p.add_subparsers(dest="command", required=True)
    for name, help_ in (("setup", "installer les outils manquants"), ("doctor", "vérifier les outils")):
        sub.add_parser(name, help=help_).add_argument("--engine", choices=project.ENGINES, default="godot")
    new = sub.add_parser("new", help="créer un projet")
    new.add_argument("name")
    new.add_argument("--engine", choices=project.ENGINES, default="godot")
    new.add_argument("--mode", choices=project.MODES, default="3d")
    new.add_argument("--dir", help="dossier parent (défaut : Games dans ton dossier Windows)")
    up = sub.add_parser("update", help="recopier scripts et skills du kit")
    up.add_argument("--force", action="store_true")

    asset = sub.add_parser("asset", help="gérer les objets").add_subparsers(dest="action", required=True)
    add = asset.add_parser("add")
    add.add_argument("file")
    add.add_argument("--name")
    for action in ("clean", "textures", "import", "sprites"):
        a = asset.add_parser(action)
        a.add_argument("name")
        a.add_argument("--force", action="store_true", help="écraser les retouches")
        if action == "clean":
            a.add_argument("--height", type=float)
            a.add_argument("--triangles", type=int)
        if action == "sprites":
            a.add_argument("--directions", type=int, default=8)
            a.add_argument("--size", type=int, default=256)
    return p


def dispatch(a):
    if a.command == "doctor":
        lines = doctor.report(a.engine)
        for name, ok, detail in lines:
            print(f"{'ok ' if ok else 'NON'} {name:8} {detail}")
        return 0 if all(ok for _, ok, _ in lines) else 1
    if a.command == "setup":
        doctor.setup(a.engine, ask)
    elif a.command == "new":
        root = project.create(a.name, a.dir or project.games_dir(), a.engine, a.mode)
        print(f"Projet créé : {root}\nOuvre ton assistant dans ce dossier.")
    elif a.command == "update":
        def confirm(path, diff):
            print(diff)
            return a.force or ask(f"Écraser {path} ?")
        changed = project.update(project.load(), confirm)
        print("\n".join(changed) or "Rien à mettre à jour.")
    else:
        current = project.load()
        if a.action == "add":
            from pathlib import Path
            print(assets.add(current, a.file, a.name or Path(a.file.replace("\\", "/")).stem))
        elif a.action == "clean":
            assets.clean(current, a.name, a.height, a.triangles, a.force)
            print(f"Prêt : blender/{a.name}.blend et textures/{a.name}/")
        elif a.action == "textures":
            for target in assets.textures(current, a.name, a.force):
                print(target)
        elif a.action == "import":
            print(assets.import_(current, a.name, a.force))
        else:
            made = assets.sprites(current, a.name, a.directions, a.size, a.force)
            print(f"{len(made)} sprites")
    return 0


def main(argv=None):
    # Redirigée sous Windows, la sortie serait en cp1252 et planterait sur « → ».
    for stream in (sys.stdout, sys.stderr):
        if not stream.isatty() and hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    args = parser().parse_args(argv)
    tools.add_git_to_path()
    try:
        return dispatch(args)
    except GameError as error:
        print(error, file=sys.stderr)
        return 1
    except OSError as error:
        print(f"{args.command} : {error}. Vérifie le chemin et les droits, puis `game doctor`.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
