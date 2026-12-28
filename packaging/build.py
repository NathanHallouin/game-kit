"""Compile dist/game-windows-x64.exe. Lancer sous Windows : uv run --group build python packaging/build.py"""
import hashlib
import os
import sys
import tempfile
from pathlib import Path

import PyInstaller.__main__

REPO = Path(__file__).resolve().parents[1]
NAME = "game-windows-x64"

if sys.platform != "win32":
    sys.exit("Compilation : à lancer sous Windows, PyInstaller ne compile que pour son propre système.")

with tempfile.TemporaryDirectory() as work:
    PyInstaller.__main__.run([
        str(REPO / "packaging/entry.py"), "--onefile", "--console", "--noupx", "--clean", "--noconfirm",
        "--name", NAME, "--paths", str(REPO / "cli"),
        "--add-data", f"{REPO / 'core'}{os.pathsep}gamekit/_kit/core",
        "--add-data", f"{REPO / 'engines'}{os.pathsep}gamekit/_kit/engines",
        "--distpath", str(REPO / "dist"), "--workpath", work, "--specpath", work,
    ])

exe = REPO / "dist" / f"{NAME}.exe"
digest = hashlib.sha256(exe.read_bytes()).hexdigest()
exe.with_name(exe.name + ".sha256").write_text(f"{digest}  {exe.name}\n", encoding="ascii", newline="\n")
print(f"{exe} ({exe.stat().st_size / 1e6:.1f} Mo)")
