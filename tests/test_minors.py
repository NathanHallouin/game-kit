import pytest
from gamekit import assets, project
from gamekit.errors import GameError
from conftest import wsl_only
from test_assets import make

@pytest.mark.parametrize("command,script_output", [
    ("sprites", "game/sprites/crate/idle_00_000.png"),
    ("clean", "textures/crate/crate_color.png"),
])
def test_interrupted_run_is_not_seen_as_hand_edit(tmp_path, fake_tools, monkeypatch, command, script_output):
    p = make(tmp_path)
    assets.clean(p, "crate")
    real = assets.tools.run
    def interrupted(*a):
        out = p.root / script_output
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text("partial")
        raise GameError("interrompu")
    monkeypatch.setattr(assets.tools, "run", interrupted)
    with pytest.raises(GameError, match="interrompu"):
        getattr(assets, command)(p, "crate")
    monkeypatch.setattr(assets.tools, "run", real)
    getattr(assets, command)(p, "crate")

@pytest.mark.parametrize("content", [b'name = "x"\n', b"name = \n", b'name = "\xe9"\n'])
def test_broken_game_toml(tmp_path, content):
    (tmp_path / "game.toml").write_bytes(content)
    with pytest.raises(GameError, match="game.toml"):
        project.load(tmp_path)

@wsl_only
def test_accented_windows_user(monkeypatch):
    monkeypatch.delenv("GAMEKIT_HOME", raising=False)
    def fake(args, **kwargs):
        if args[0] == "wslpath":
            return "/mnt/c/Users/Hélène\n"
        # PowerShell répond en page de code OEM tant qu'on ne lui demande pas l'UTF-8.
        raw = "C:\\Users\\Hélène\n".encode("utf-8" if "UTF8" in args[-1] else "cp850")
        return raw.decode(kwargs.get("encoding") or "utf-8")
    monkeypatch.setattr(project.subprocess, "check_output", fake)
    assert project.games_dir().parts[-2:] == ("Hélène", "Games")
