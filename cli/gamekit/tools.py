import glob
import os
import shutil
import subprocess
from pathlib import Path

from .errors import GameError

_PF = "/mnt/c/Program Files"
PATTERNS = {
    "blender": [f"{_PF}/Blender Foundation/*/blender.exe"],
    "krita": [f"{_PF}/Krita*/bin/krita.com", f"{_PF}/Krita*/bin/krita.exe"],
    "godot": [
        "/mnt/c/Users/*/AppData/Local/Microsoft/WinGet/Packages/GodotEngine*/Godot*console.exe",
        f"{_PF}/Godot*/Godot*.exe",
    ],
    "unity": [f"{_PF}/Unity/Hub/Editor/*/Editor/Unity.exe"],
}


def lookup(name):
    """Chemin de l'outil, ou None. GAMEKIT_<OUTIL> a la priorité."""
    override = os.environ.get(f"GAMEKIT_{name.upper()}")
    if override:
        return Path(override) if Path(override).is_file() else None
    for pattern in PATTERNS[name]:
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
    if str(exe).lower().endswith((".exe", ".com")):
        return subprocess.check_output(["wslpath", "-w", str(path)], text=True).strip()
    return str(path)


def run(exe, args, step):
    result = subprocess.run([str(exe), *map(str, args)], capture_output=True, text=True, errors="replace")
    if result.returncode:
        tail = "\n".join((result.stdout + result.stderr).strip().splitlines()[-15:])
        raise GameError(f"{step} : échec (code {result.returncode}). Sortie de l'outil :\n{tail}")
    return result.stdout
