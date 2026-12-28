from gamekit import cli, doctor

def test_report(fake_tools, monkeypatch):
    monkeypatch.setenv("GAMEKIT_UNITY", "/nope")
    status = {name: ok for name, ok, _ in doctor.report("godot")}
    assert status["blender"] and status["godot"] and "unity" not in status
    assert dict((n, o) for n, o, _ in doctor.report("unity"))["unity"] is False

def test_setup_asks_before_installing(monkeypatch):
    ran = []
    monkeypatch.setattr(doctor.tools, "WINDOWS", False)
    monkeypatch.setattr(doctor.tools, "lookup", lambda n: None)
    monkeypatch.setattr(doctor.subprocess, "run", lambda a, **k: ran.append(a) or doctor.subprocess.CompletedProcess(a, 0))
    doctor.setup("godot", confirm=lambda q: False)
    assert ran == []
    doctor.setup("godot", confirm=lambda q: True)
    assert [a[a.index("--id") + 1] for a in ran] == ["BlenderFoundation.Blender", "KDE.Krita", "GodotEngine.GodotEngine"]

def test_cli_end_to_end(tmp_path, fake_tools, monkeypatch, capsys):
    monkeypatch.setenv("GAMEKIT_HOME", str(tmp_path))
    assert cli.main(["new", "demo", "--engine", "godot", "--mode", "2d"]) == 0
    monkeypatch.chdir(tmp_path / "demo")
    (tmp_path / "A Model.glb").write_text("g")
    assert cli.main(["asset", "add", str(tmp_path / "A Model.glb"), "--name", "crate"]) == 0
    assert cli.main(["asset", "clean", "crate"]) == 0
    assert cli.main(["asset", "sprites", "crate"]) == 0
    assert cli.main(["asset", "import", "crate"]) == 0
    assert cli.main(["asset", "clean", "nope"]) == 1
    assert "game asset add" in capsys.readouterr().err

def test_installed_command_runs(tmp_path):
    import os, shutil, subprocess
    exe = shutil.which("game")
    assert exe
    r = subprocess.run([exe, "--help"], capture_output=True, encoding="utf-8", cwd=tmp_path,
                       env={**os.environ, "PATH": "/usr/bin:/bin"})
    assert r.returncode == 0, r.stderr
