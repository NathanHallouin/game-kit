"""Point d'entrée du .exe."""
import ctypes
import sys

from gamekit.cli import main

if sys.platform == "win32" and getattr(sys, "frozen", False):
    # Sinon Blender, Krita et Godot chercheraient leurs DLL dans celles de game.exe.
    ctypes.windll.kernel32.SetDllDirectoryW(None)
sys.exit(main())
