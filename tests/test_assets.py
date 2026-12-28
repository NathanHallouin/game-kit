import json
import pytest
from gamekit import assets, project, tools
from gamekit.errors import GameError
from conftest import wsl_only

def make(tmp_path, engine="godot"):
    root = project.create("x", tmp_path / "games", engine, "3d")
    src = tmp_path / "out.glb"; src.write_text("glb")
    p = project.load(root)
    assets.add(p, src, "crate")
    return p

def calls(log):
    return [json.loads(l) for l in log.read_text(encoding="utf-8").splitlines()]

def test_add(tmp_path, fake_tools):
    p = make(tmp_path)
    assert (p.root / "raw/crate.glb").read_text(encoding="utf-8") == "glb"
    with pytest.raises(GameError):
        assets.add(p, tmp_path / "out.glb", "crate")
    with pytest.raises(GameError):
        assets.add(p, tmp_path / "out.glb", "../crate")

def test_clean_guards_and_remembers_height(tmp_path, fake_tools):
    p = make(tmp_path)
    assets.clean(p, "crate", height=2.0)
    c = calls(fake_tools)[-1]
    assert "--python-exit-code" in c and c[c.index("--height") + 1] == "2.0"
    assert c[c.index("--triangles") + 1] == "5000"
    assets.clean(p, "crate")
    c = calls(fake_tools)[-1]
    assert c[c.index("--height") + 1] == "2.0"
    (p.root / "blender/crate.blend").write_text("hand edit")
    with pytest.raises(GameError):
        assets.clean(p, "crate")
    assets.clean(p, "crate", force=True)

def test_textures(tmp_path, fake_tools):
    p = make(tmp_path); assets.clean(p, "crate")
    (p.root / "textures/crate/crate_color.kra").write_text("kra")
    assets.textures(p, "crate")
    assert (p.root / "textures/crate/crate_color.png").is_file()
    (p.root / "textures/crate/crate_color.png").write_text("hand edit")
    with pytest.raises(GameError):
        assets.textures(p, "crate")

@pytest.mark.parametrize("engine,dest", [("godot", "game/models/crate/crate.glb"),
                                         ("unity", "game/Assets/Models/crate/crate.glb")])
def test_import(tmp_path, fake_tools, engine, dest):
    p = make(tmp_path, engine); assets.clean(p, "crate")
    assets.import_(p, "crate")
    assert (p.root / dest).is_file()
    assert any(c[0] == "godot" for c in calls(fake_tools)) == (engine == "godot")

def test_unknown_asset_and_failure(tmp_path, fake_tools, monkeypatch):
    p = make(tmp_path)
    with pytest.raises(GameError):
        assets.clean(p, "nope")
    monkeypatch.setenv("FAKE_FAIL", "1")
    with pytest.raises(GameError):
        assets.clean(p, "crate")

def test_missing_tool(monkeypatch):
    monkeypatch.setenv("GAMEKIT_BLENDER", "/nope/blender")
    with pytest.raises(GameError, match="game setup"):
        tools.find("blender")

@wsl_only
def test_exe_paths_converted(monkeypatch):
    monkeypatch.setattr(tools.subprocess, "check_output", lambda *a, **k: "C:\\x\n")
    assert tools.arg("/a/blender.exe", "/mnt/c/x") == "C:\\x"
    assert tools.arg("/a/blender", "/mnt/c/x") == "/mnt/c/x"
