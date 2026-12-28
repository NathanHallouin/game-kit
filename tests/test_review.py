import json
from pathlib import Path
import pytest
from gamekit import assets, project
from gamekit.errors import GameError
from conftest import wsl_only
from test_assets import make

KIT = Path(__file__).parents[1]

def test_unity_can_load_textures():
    deps = json.loads((KIT / "engines/unity/template/Packages/manifest.json").read_text(encoding="utf-8"))["dependencies"]
    assert "com.unity.modules.imageconversion" in deps

def test_skill_descriptions_are_valid_yaml():
    for f in KIT.glob("**/skills/*/SKILL.md"):
        value = next(l for l in f.read_text(encoding="utf-8").splitlines() if l.startswith("description: "))[13:]
        assert value.startswith('"') or ": " not in value, f

def test_clean_protects_krita_work(tmp_path, fake_tools):
    p = make(tmp_path); assets.clean(p, "crate")
    (p.root / "textures/crate/crate_color.kra").write_text("art")
    assets.textures(p, "crate")
    with pytest.raises(GameError, match="kra"):
        assets.clean(p, "crate")

def test_krita_silent_failure_detected(tmp_path, fake_tools, monkeypatch):
    p = make(tmp_path); assets.clean(p, "crate")
    png = p.root / "textures/crate/crate_color.png"
    (png.with_suffix(".kra")).write_text("art")
    monkeypatch.setattr(assets.tools, "run", lambda *a: "")
    with pytest.raises(GameError, match="Krita"):
        assets.textures(p, "crate")
    assert png.read_text(encoding="utf-8") == "generated"

@wsl_only
def test_add_windows_path(tmp_path, fake_tools, monkeypatch):
    p = make(tmp_path)
    real = tmp_path / "dl.glb"; real.write_text("w")
    monkeypatch.setattr(assets.subprocess, "check_output", lambda *a, **k: str(real) + "\n")
    assets.add(p, r"C:\Users\x\Downloads\dl.glb", "dl")
    assert (p.root / "raw/dl.glb").read_text(encoding="utf-8") == "w"

def test_new_warns_without_lfs(tmp_path, monkeypatch, capsys):
    real = project.shutil.which
    monkeypatch.setattr(project.shutil, "which", lambda n: None if n == "git-lfs" else real(n))
    project.create("x", tmp_path, "godot", "3d")
    assert "git-lfs" in capsys.readouterr().err
