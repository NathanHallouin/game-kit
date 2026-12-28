import json
import re
import shutil
import subprocess
from pathlib import Path

from . import guard, tools
from .errors import GameError
from .project import check_name


def _paths(p, name):
    check_name(name)
    tex = p.root / "textures" / name
    return {
        "raw": p.root / "raw" / f"{name}.glb",
        "blend": p.root / "blender" / f"{name}.blend",
        "meta": p.root / "blender" / f"{name}.json",
        "color": tex / f"{name}_color.png",
        "normal": tex / f"{name}_normal.png",
    }


def _need(path, remedy):
    if not path.is_file():
        raise GameError(f"Fichier manquant : {path}. {remedy}")


def _blender(p, script, step, options, blend=None):
    exe = tools.find("blender")
    args = ["--background", "--factory-startup"]
    if blend:
        args.append(tools.arg(exe, blend))
    args += ["--python-exit-code", "1", "--python", tools.arg(exe, p.root / "tools" / script), "--"]
    for key, value in options.items():
        args += [f"--{key}", tools.arg(exe, value) if hasattr(value, "parts") else str(value)]
    tools.run(exe, args, step)


def add(p, source, name):
    source = str(source)
    if not tools.WINDOWS and re.match(r"[A-Za-z]:\\", source):
        source = subprocess.check_output(["wslpath", "-u", source], text=True).strip()
    source = Path(source).expanduser()
    dest = _paths(p, name)["raw"]
    if dest.exists():
        raise GameError(f"Ajout : {name} existe déjà dans raw/. Choisis un autre --name.")
    if not str(source).lower().endswith(".glb"):
        raise GameError("Ajout : un fichier .glb est attendu (sortie de Pixal3D).")
    _need(source, "Vérifie le chemin.")
    shutil.copyfile(source, dest)
    return dest


def clean(p, name, height=None, triangles=None, force=False):
    f = _paths(p, name)
    _need(f["raw"], "Lance d'abord `game asset add`.")
    meta = json.loads(f["meta"].read_text(encoding="utf-8")) if f["meta"].is_file() else {}
    height = height or meta.get("height", 1.0)
    triangles = triangles or p.triangles
    outputs = [f["blend"], f["color"], f["normal"]]
    painted = sorted(f["color"].parent.glob("*.kra"))
    if painted and not force:
        names = ", ".join(s.name for s in painted)
        raise GameError(f"Nettoyage : {names} (.kra) contient tes retouches, qui ne colleront plus aux nouveaux UV. "
                        "Relance avec --force si tu l'acceptes.")
    guard.check(p.root, outputs, force)
    f["color"].parent.mkdir(parents=True, exist_ok=True)
    with guard.writing(p.root, lambda: outputs):
        _blender(p, "blender_clean.py", f"Nettoyage de {name}", {
            "input": f["raw"], "blend": f["blend"], "color": f["color"], "normal": f["normal"],
            "triangles": triangles, "height": float(height), "texture-size": p.texture_size,
        })
    f["meta"].write_text(json.dumps({"height": float(height)}), encoding="utf-8")


def textures(p, name, force=False):
    folder = _paths(p, name)["color"].parent
    sources = sorted(folder.glob("*.kra"))
    if not sources:
        raise GameError(f"Textures : aucun .kra dans {folder}. Ouvre le PNG dans Krita et enregistre-le sous le même nom en .kra.")
    targets = [s.with_suffix(".png") for s in sources]
    guard.check(p.root, targets, force)
    exe = tools.find("krita")
    for source, target in zip(sources, targets):
        # L'ancien PNG est mis de côté : sinon un export muet passerait pour réussi.
        backup = target.with_name(target.name + ".bak")
        if target.exists():
            target.replace(backup)
        try:
            tools.run(exe, [tools.arg(exe, source), "--export", "--export-filename", tools.arg(exe, target)],
                      f"Export de {source.name}")
            _need(target, "Krita n'a rien exporté : ferme Krita puis relance.")
        except GameError:
            if backup.exists():
                backup.replace(target)
            raise
        backup.unlink(missing_ok=True)
        guard.record(p.root, [target])
    return targets


def import_(p, name, force=False):
    f = _paths(p, name)
    _need(f["blend"], "Lance d'abord `game asset clean`.")
    base = p.root / ("game/models" if p.engine == "godot" else "game/Assets/Models")
    dest = base / name / f"{name}.glb"
    guard.check(p.root, [dest], force)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with guard.writing(p.root, lambda: [dest]):
        _blender(p, "blender_export.py", f"Export de {name}",
                 {"glb-out": dest, "textures": f["color"].parent}, blend=f["blend"])
    _need(dest, "Blender n'a pas produit le .glb.")
    if p.engine == "godot":
        exe = tools.find("godot")
        tools.run(exe, ["--headless", "--path", tools.arg(exe, p.root / "game"), "--import"], "Import Godot")
    return dest


def sprites(p, name, directions=8, size=256, force=False):
    f = _paths(p, name)
    _need(f["blend"], "Lance d'abord `game asset clean`.")
    base = p.root / ("game/sprites" if p.engine == "godot" else "game/Assets/Sprites")
    out = base / name
    guard.check(p.root, sorted(out.glob("*.png")), force)
    with guard.writing(p.root, lambda: list(out.glob("*.png"))):
        _blender(p, "blender_sprites.py", f"Sprites de {name}",
                 {"sprites-out": out, "directions": directions, "size": size}, blend=f["blend"])
    made = sorted(out.glob("*.png"))
    return made
