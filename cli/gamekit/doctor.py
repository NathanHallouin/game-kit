import shutil
import subprocess

from . import tools
from .errors import GameError

WINGET = {
    "git": "Git.Git",
    "blender": "BlenderFoundation.Blender",
    "krita": "KDE.Krita",
    "godot": "GodotEngine.GodotEngine",
    "unity": "Unity.UnityHub",
}


def needed(engine):
    return ["blender", "krita", engine]


def report(engine):
    lines = []
    for name in needed(engine):
        path = tools.lookup(name)
        lines.append((name, path is not None, str(path or "introuvable : game setup")))
    for name in ("git", "git-lfs"):
        path = shutil.which(name)
        remedy = "game setup" if tools.WINDOWS else f"sudo apt install {name}"
        lines.append((name, path is not None, path or f"introuvable : {remedy}"))
    return lines


def setup(engine, confirm):
    # Git pour Windows contient Git LFS ; sous WSL, Git vient de la distribution.
    for name in (["git"] if tools.WINDOWS else []) + needed(engine):
        if shutil.which(name) if name == "git" else tools.lookup(name):
            print(f"{name} : déjà présent")
        elif confirm(f"Installer {name} sous Windows ({WINGET[name]}) ?"):
            try:
                result = subprocess.run(["winget.exe", "install", "--exact", "--id", WINGET[name]],
                                        cwd=None if tools.WINDOWS else "/mnt/c", check=False)
            except FileNotFoundError as error:
                raise GameError(f"Installation de {name} : winget est introuvable. Installe « Programme d'installation "
                                "d'application » depuis le Microsoft Store, puis relance `game setup`.") from error
            if result.returncode:
                print(f"{name} : winget a échoué (code {result.returncode}). Relance `game setup` pour réessayer.")
            elif name == "git":
                print("Rouvre le terminal pour utiliser la commande git toi-même.")
            elif name == "unity":
                print("Ouvre Unity Hub, connecte-toi et installe un éditeur Unity 6.")
