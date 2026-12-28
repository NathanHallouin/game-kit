"""Vérifie un `game` compilé, hors du dépôt et sans Python sur le PATH : python packaging/smoke.py <exe>"""
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

exe = Path(sys.argv[1]).resolve()
version = re.search(r'"(.+)"', (Path(__file__).parents[1] / "cli/gamekit/__init__.py").read_text(encoding="utf-8"))[1]
env = {k: v for k, v in os.environ.items() if not k.startswith(("PYTHON", "GAMEKIT_", "VIRTUAL_ENV"))}
env["PATH"] = os.pathsep.join([rf"{os.environ['SystemRoot']}\System32", r"C:\Program Files\Git\cmd"])


def game(*args, cwd, code=0):
    r = subprocess.run([str(exe), *args], cwd=cwd, env=env, capture_output=True, encoding="utf-8")
    assert r.returncode == code, f"game {args} : code {r.returncode}\n{r.stdout}{r.stderr}"
    return r.stdout + r.stderr


with tempfile.TemporaryDirectory(prefix="Hélène B ") as tmp:
    assert game("--version", cwd=tmp).strip() == f"game {version}"
    assert "→" in game("--help", cwd=tmp)
    for engine in ("godot", "unity"):
        for mode in ("2d", "3d"):
            name = f"{engine}-{mode}"
            game("new", name, "--engine", engine, "--mode", mode, "--dir", tmp, cwd=tmp)
            root = Path(tmp, name)
            for f in ("tools/blender_clean.py", f".claude/skills/{engine}-integration/SKILL.md",
                      ".agents/skills/textures/SKILL.md", "game.toml", "AGENTS.md", ".git/HEAD"):
                assert (root / f).is_file(), f"{name} : {f} manque"
            assert "Rien à mettre à jour" in game("update", cwd=root)
    assert "réservé par Windows" in game("new", "con", "--dir", tmp, cwd=tmp, code=1)
    Path(tmp, "x.glb").write_bytes(b"glb")
    game("asset", "add", str(Path(tmp, "x.glb")), cwd=Path(tmp, "godot-3d"))
    assert Path(tmp, "godot-3d/raw/x.glb").is_file()
print("game.exe : ok")
