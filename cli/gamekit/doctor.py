import shutil
import subprocess

from . import tools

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
        remedy = "game setup, puis rouvre le terminal" if tools.WINDOWS else f"sudo apt install {name}"
        lines.append((name, path is not None, path or f"introuvable : {remedy}"))
    return lines


def setup(engine, confirm):
    # Git pour Windows contient Git LFS ; sous WSL, Git vient de la distribution.
    for name in (["git"] if tools.WINDOWS else []) + needed(engine):
        if shutil.which(name) if name == "git" else tools.lookup(name):
            print(f"{name} : déjà présent")
        elif confirm(f"Installer {name} sous Windows ({WINGET[name]}) ?"):
            subprocess.run(["winget.exe", "install", "--exact", "--id", WINGET[name]],
                           cwd=None if tools.WINDOWS else "/mnt/c", check=False)
            if name == "git":
                print("Rouvre le terminal pour que git soit reconnu.")
            if name == "unity":
                print("Ouvre Unity Hub, connecte-toi et installe un éditeur Unity 6.")
