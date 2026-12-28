import pytest
from gamekit import project
from gamekit.errors import GameError

@pytest.mark.parametrize("engine", ["godot", "unity"])
@pytest.mark.parametrize("mode", ["2d", "3d"])
def test_create(tmp_path, engine, mode):
    root = project.create("mon-jeu", tmp_path, engine, mode)
    p = project.load(root / "game")
    assert (p.root, p.engine, p.mode, p.triangles, p.texture_size) == (root, engine, mode, 5000, 1024)
    for d in ("concepts", "raw", "blender", "textures", "tools", "game"):
        assert (root / d).is_dir()
    for base in (".claude/skills", ".agents/skills"):
        assert (root / base / "asset-cleanup/SKILL.md").is_file()
        assert (root / base / f"{engine}-integration/SKILL.md").is_file()
        other = {"godot": "unity", "unity": "godot"}[engine]
        assert not (root / base / f"{other}-integration").exists()
    assert "AGENTS.md" in (root / "CLAUDE.md").read_text(encoding="utf-8")
    assert "lfs" in (root / ".gitattributes").read_text(encoding="utf-8")
    if engine == "godot":
        assert f'run/main_scene="res://main_{mode}.tscn"' in (root / "game/project.godot").read_text(encoding="utf-8")
    else:
        assert "com.unity.cloud.gltfast" in (root / "game/Packages/manifest.json").read_text(encoding="utf-8")
        assert (root / "game/Assets/gamekit_mode.txt").read_text(encoding="utf-8").strip() == mode

@pytest.mark.parametrize("name", ["../x", "a/b", "a b", "", ".x"])
def test_bad_name(tmp_path, name):
    with pytest.raises(GameError):
        project.create(name, tmp_path, "godot", "3d")

def test_existing_refused(tmp_path):
    (tmp_path / "x").mkdir()
    with pytest.raises(GameError):
        project.create("x", tmp_path, "godot", "3d")

def test_update_keeps_modified(tmp_path):
    root = project.create("x", tmp_path, "godot", "3d")
    edited = root / ".claude/skills/textures/SKILL.md"
    edited.write_text("mine")
    missing = root / "tools/blender_clean.py"
    missing.unlink()
    project.update(project.load(root), confirm=lambda path, diff: False)
    assert edited.read_text(encoding="utf-8") == "mine" and missing.is_file()
    project.update(project.load(root), confirm=lambda path, diff: True)
    assert edited.read_text(encoding="utf-8") != "mine"

def test_load_outside_project(tmp_path):
    with pytest.raises(GameError):
        project.load(tmp_path)
