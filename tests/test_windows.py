"""Comportement natif Windows, simulé depuis n'importe quel système."""
import io
import os
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest
from gamekit import __version__, assets, cli, doctor, project, tools
from gamekit.errors import GameError

REPO = Path(__file__).parents[1]


@pytest.fixture
def windows(monkeypatch, tmp_path):
    monkeypatch.setattr(tools, "WINDOWS", True)
    monkeypatch.setenv("ProgramFiles", str(tmp_path / "Program Files"))
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "Hélène B/AppData/Local"))
    for name in ("BLENDER", "KRITA", "GODOT", "UNITY", "HOME"):
        monkeypatch.delenv(f"GAMEKIT_{name}", raising=False)

    def forbidden(*a, **k):
        raise AssertionError(f"wslpath/powershell appelé sous Windows : {a}")
    monkeypatch.setattr(subprocess, "check_output", forbidden)
    return tmp_path


@pytest.mark.parametrize("name,path", [
    ("blender", "Program Files/Blender Foundation/Blender 5.0/blender.exe"),
    ("krita", "Program Files/Krita (x64)/bin/krita.com"),
    ("godot", "Hélène B/AppData/Local/Microsoft/WinGet/Packages/GodotEngine.GodotEngine_x/Godot_v4_win64_console.exe"),
    ("unity", "Program Files/Unity/Hub/Editor/6000.0.1f1/Editor/Unity.exe"),
])
def test_finds_windows_tools(windows, name, path):
    exe = windows / path
    exe.parent.mkdir(parents=True)
    exe.touch()
    assert tools.lookup(name) == exe


def test_paths_are_not_converted(windows):
    assert tools.arg("C:/x/blender.exe", "D:/jeux/a.glb") == "D:/jeux/a.glb"


def test_games_dir_is_in_user_folder(windows, monkeypatch):
    monkeypatch.setattr(Path, "home", lambda: windows)
    assert project.games_dir() == windows / "Games"


def test_add_accepts_native_path(windows):
    p = project.load(project.create("x", windows, "godot", "3d"))
    with pytest.raises(GameError, match="Fichier manquant"):
        assets.add(p, r"C:\nulle\part.glb", "part")


def test_setup_installs_with_winget(windows, monkeypatch):
    ran = []
    monkeypatch.setattr(tools, "lookup", lambda n: None)
    monkeypatch.setattr(doctor.shutil, "which", lambda n: None)
    monkeypatch.setattr(doctor.subprocess, "run", lambda a, **k: ran.append((a, k)) or subprocess.CompletedProcess(a, 0))
    doctor.setup("godot", confirm=lambda q: True)
    assert [a[a.index("--id") + 1] for a, _ in ran] == [
        "Git.Git", "BlenderFoundation.Blender", "KDE.Krita", "GodotEngine.GodotEngine"]
    assert all(k.get("cwd") is None for _, k in ran)
    assert not any("apt" in detail for _, _, detail in doctor.report("godot"))


def test_git_found_before_terminal_is_reopened(windows, monkeypatch):
    """winget vient d'installer Git, mais ce terminal garde l'ancien PATH."""
    git = windows / "Program Files/Git/cmd"
    git.mkdir(parents=True)
    (git / "git.exe").touch()
    monkeypatch.setenv("PATH", "ancien")
    monkeypatch.setattr(tools.shutil, "which", lambda n: None)
    cli.main(["doctor"])
    assert os.environ["PATH"] == f"{git}{os.pathsep}ancien"


def test_new_warns_without_git(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(project.shutil, "which", lambda n: None)
    project.create("x", tmp_path)
    assert "git est absent" in capsys.readouterr().err


def test_setup_without_winget(windows, monkeypatch):
    def missing(*a, **k):
        raise FileNotFoundError(2, "introuvable")
    monkeypatch.setattr(tools, "lookup", lambda n: None)
    monkeypatch.setattr(doctor.subprocess, "run", missing)
    with pytest.raises(GameError, match="winget"):
        doctor.setup("godot", confirm=lambda q: True)


def test_setup_reports_failed_install(windows, monkeypatch, capsys):
    monkeypatch.setattr(tools, "lookup", lambda n: None)
    monkeypatch.setattr(doctor.shutil, "which", lambda n: None)
    monkeypatch.setattr(doctor.subprocess, "run", lambda a, **k: subprocess.CompletedProcess(a, 1))
    doctor.setup("unity", confirm=lambda q: True)
    out = capsys.readouterr().out
    assert "git : winget a échoué" in out and "Rouvre" not in out and "Unity Hub, connecte" not in out


@pytest.mark.parametrize("name", ["con", "NUL", "Com1", "lpt9", "aux", "prn"])
def test_reserved_names_refused(tmp_path, name):
    with pytest.raises(GameError, match="Windows"):
        project.create(name, tmp_path)


def test_failed_creation_leaves_nothing(tmp_path, monkeypatch):
    monkeypatch.setattr(project.shutil, "copytree", lambda *a: (_ for _ in ()).throw(OSError("disque plein")))
    with pytest.raises(OSError):
        project.create("x", tmp_path)
    assert not (tmp_path / "x").exists()


def test_text_files_do_not_depend_on_system_encoding(tmp_path):
    """Windows écrit en cp1252 par défaut, qui ne connaît pas « → »."""
    code = ("import _pyio, builtins, io, sys\n"
            "real = io.open\n"
            "def strict(file, mode='r', buffering=-1, encoding=None, *a, **k):\n"
            "    if 'b' not in mode and encoding in (None, 'locale'):\n"
            "        raise AssertionError(f'encodage implicite : {file}')\n"
            "    return real(file, mode, buffering, encoding, *a, **k)\n"
            "io.open = builtins.open = strict\n"
            "from gamekit import project\n"
            "for e in ('godot', 'unity'):\n"
            "    r = project.create(e, sys.argv[1], e, '2d')\n"
            "    project.update(project.load(r), lambda *a: True)\n")
    r = subprocess.run([sys.executable, "-c", code, str(tmp_path)], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", cwd=REPO / "cli")
    assert r.returncode == 0, r.stderr
    assert "→" in (tmp_path / "godot/AGENTS.md").read_text(encoding="utf-8")


def test_redirected_output_survives_cp1252(monkeypatch):
    raw = io.BytesIO()
    monkeypatch.setattr(sys, "stdout", io.TextIOWrapper(raw, encoding="cp1252"))
    with pytest.raises(SystemExit) as stop:
        cli.main(["--help"])
    sys.stdout.flush()
    assert stop.value.code == 0 and "→" in raw.getvalue().decode("utf-8")


def test_version(capsys):
    with pytest.raises(SystemExit):
        cli.main(["--version"])
    assert capsys.readouterr().out.strip() == f"game {__version__}"


def test_wheel_contains_kit(tmp_path):
    subprocess.run(["uv", "build", "--wheel", "-q", "-o", str(tmp_path), str(REPO)], check=True)
    names = zipfile.ZipFile(next(tmp_path.glob("*.whl"))).namelist()
    for expected in ("core/scripts/blender_clean.py", "core/skills/textures/SKILL.md",
                     "engines/godot/template/project.godot",
                     "engines/unity/template/Assets/Editor/GameKitSetup.cs"):
        assert f"gamekit/_kit/{expected}" in names
