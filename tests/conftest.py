import stat, sys
import pytest

FAKE = """#!/usr/bin/env python3
import sys, os, json, pathlib
a = sys.argv[1:]
with open(os.environ["FAKE_LOG"], "a") as f: f.write(json.dumps([pathlib.Path(sys.argv[0]).stem, *a]) + "\\n")
if os.environ.get("FAKE_FAIL"): sys.exit(1)
def out(p, text="generated"):
    p = pathlib.Path(p); p.parent.mkdir(parents=True, exist_ok=True); p.write_text(text)
if "--export-filename" in a: out(a[a.index("--export-filename") + 1])
if "--" in a:
    rest = a[a.index("--") + 1:]
    o = dict(zip(rest[::2], rest[1::2]))
    for k in ("--blend", "--color", "--normal", "--glb-out"):
        if k in o: out(o[k])
    if "--sprites-out" in o: out(pathlib.Path(o["--sprites-out"]) / "idle_00_000.png")
"""

@pytest.fixture
def fake_tools(tmp_path, monkeypatch):
    log = tmp_path / "calls.log"
    monkeypatch.setenv("FAKE_LOG", str(log))
    for name in ("blender", "krita", "godot"):
        p = tmp_path / "bin" / name
        p.parent.mkdir(exist_ok=True)
        if sys.platform == "win32":
            p.with_suffix(".py").write_text(FAKE, encoding="utf-8")
            p = p.with_suffix(".cmd")
            p.write_text(f'@"{sys.executable}" "%~dpn0.py" %*\n', encoding="utf-8")
        else:
            p.write_text(FAKE); p.chmod(p.stat().st_mode | stat.S_IEXEC)
        monkeypatch.setenv(f"GAMEKIT_{name.upper()}", str(p))
    return log

wsl_only = pytest.mark.skipif(sys.platform == "win32", reason="propre à WSL")
