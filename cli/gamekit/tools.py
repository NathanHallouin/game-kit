import glob
import os
import shutil
import subprocess
import sys
from pathlib import Path

from .errors import GameError

WINDOWS = sys.platform == "win32"  # sinon : WSL, qui pilote les mêmes outils Windows


def patterns():
    """Emplacements habituels des outils, vus de Windows ou de WSL."""
    if WINDOWS:
        programs = glob.escape(os.environ.get("ProgramFiles", r"C:\Program Files"))
        local = glob.escape(os.environ.get("LOCALAPPDATA", str(Path.home() / "AppData/Local")))
    else:
        programs, local = "/mnt/c/Program Files", "/mnt/c/Users/*/AppData/Local"
    return {
        "blender": [f"{programs}/Blender Foundation/*/blender.exe"],
        "krita": [f"{programs}/Krita*/bin/krita.com", f"{programs}/Krita*/bin/krita.exe"],
        "godot": [
            f"{local}/Microsoft/WinGet/Packages/GodotEngine*/Godot*console.exe",
            f"{programs}/Godot*/Godot*.exe",
        ],
        "unity": [f"{programs}/Unity/Hub/Editor/*/Editor/Unity.exe"],
    }


def add_git_to_path():
    """Git tout juste installé n'est pas encore dans le PATH du terminal ouvert."""
    if not WINDOWS or shutil.which("git"):
        return
    for base in (os.environ.get("ProgramFiles", ""), os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs")):
        folder = Path(base, "Git", "cmd")
        if (folder / "git.exe").is_file():
            os.environ["PATH"] = f"{folder}{os.pathsep}{os.environ.get('PATH', '')}"
            return


def lookup(name):
    """Chemin de l'outil, ou None. GAMEKIT_<OUTIL> a la priorité."""
    override = os.environ.get(f"GAMEKIT_{name.upper()}")
    if override:
        return Path(override) if Path(override).is_file() else None
    for pattern in patterns()[name]:
        found = sorted(glob.glob(pattern))
        if found:
            return Path(found[-1])
    on_path = shutil.which(name)
    return Path(on_path) if on_path else None


def find(name):
    path = lookup(name)
    if not path:
        raise GameError(
            f"Recherche de {name} : introuvable. Lance `game setup`, "
            f"ou définis GAMEKIT_{name.upper()} avec le chemin de l'exécutable."
        )
    return path


def arg(exe, path):
    """Un programme Windows lancé depuis WSL attend des chemins Windows."""
    if not WINDOWS and str(exe).lower().endswith((".exe", ".com")):
        return subprocess.check_output(["wslpath", "-w", str(path)], text=True).strip()
    return str(path)


def run(exe, args, step):
    result = subprocess.run([str(exe), *map(str, args)], capture_output=True, encoding="utf-8", errors="replace")
    if result.returncode:
        tail = "\n".join((result.stdout + result.stderr).strip().splitlines()[-15:])
        raise GameError(f"{step} : échec (code {result.returncode}). Sortie de l'outil :\n{tail}")
    return result.stdout
