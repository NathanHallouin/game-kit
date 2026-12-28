import shutil
import subprocess

from . import tools

WINGET = {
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
        lines.append((name, path is not None, path or f"introuvable : sudo apt install {name}"))
    return lines


def setup(engine, confirm):
    for name in needed(engine):
        if tools.lookup(name):
            print(f"{name} : déjà présent")
        elif confirm(f"Installer {name} sous Windows ({WINGET[name]}) ?"):
            subprocess.run(["winget.exe", "install", "--exact", "--id", WINGET[name]], cwd="/mnt/c", check=False)
            if name == "unity":
                print("Ouvre Unity Hub, connecte-toi et installe un éditeur Unity 6.")
