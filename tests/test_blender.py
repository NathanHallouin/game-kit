"""Vrais scripts Blender, avec le module bpy. Lancer : uv run --python 3.11 --with bpy --with pytest pytest tests/test_blender.py"""
import subprocess, sys
from pathlib import Path
import pytest

bpy = pytest.importorskip("bpy")
SCRIPTS = Path(__file__).parents[1] / "core/scripts"

def run(script, *args, blend=None):
    pre = f"import bpy; bpy.ops.wm.open_mainfile(filepath={str(blend)!r}); " if blend else ""
    code = pre + f"import sys, runpy; sys.argv=['x','--',*{[str(a) for a in args]!r}]; runpy.run_path({str(SCRIPTS / script)!r}, run_name='__main__')"
    r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout[-3000:] + r.stderr[-3000:]

def make_source(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=64, radius=3, location=(5, 5, 5))
    mat = bpy.data.materials.new("m"); mat.use_nodes = True
    mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.8, 0.1, 0.1, 1)
    bpy.context.object.data.materials.append(mat)
    bpy.ops.export_scene.gltf(filepath=str(path))

def bounds(obj):
    pts = [obj.matrix_world @ v.co for v in obj.data.vertices]
    return [min(p[i] for p in pts) for i in range(3)], [max(p[i] for p in pts) for i in range(3)]

def test_chain(tmp_path):
    src = tmp_path / "raw.glb"; make_source(src)
    blend, color, normal = tmp_path / "a.blend", tmp_path / "tex/a_color.png", tmp_path / "tex/a_normal.png"
    color.parent.mkdir()
    run("blender_clean.py", "--input", src, "--blend", blend, "--color", color, "--normal", normal,
        "--triangles", 500, "--height", 2.0, "--texture-size", 128)
    bpy.ops.wm.open_mainfile(filepath=str(blend))
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    assert len(meshes) == 1
    o = meshes[0]; o.data.calc_loop_triangles()
    assert 0 < len(o.data.loop_triangles) <= 500
    lo, hi = bounds(o)
    assert lo[2] == pytest.approx(0, abs=1e-3) and hi[2] - lo[2] == pytest.approx(2.0, abs=1e-3)
    assert lo[0] + hi[0] == pytest.approx(0, abs=1e-3)
    img = bpy.data.images.load(str(color))
    px = list(img.pixels)
    reds = [px[i] for i in range(0, len(px), 4)]
    greens = [px[i + 1] for i in range(0, len(px), 4)]
    assert reds[0] == pytest.approx(0.906, abs=0.02) and greens[0] == pytest.approx(0.349, abs=0.02)  # linéaire -> sRGB
    assert normal.is_file()

    glb = tmp_path / "out.glb"
    run("blender_export.py", "--glb-out", glb, "--textures", color.parent, blend=blend)
    assert glb.stat().st_size > 1000

    out = tmp_path / "sprites"
    run("blender_sprites.py", "--sprites-out", out, "--directions", 4, "--size", 64, blend=blend)
    files = sorted(p.name for p in out.glob("*.png"))
    assert files == [f"idle_{d:02d}_000.png" for d in range(4)]
    img = bpy.data.images.load(str(out / files[0]))
    alpha = list(img.pixels)[3::4]
    assert alpha[0] == 0 and max(alpha) == 1

def test_source_without_material_bakes_neutral_grey(tmp_path):
    src = tmp_path / "raw.glb"
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.mesh.primitive_cube_add()
    bpy.ops.export_scene.gltf(filepath=str(src))
    color = tmp_path / "c.png"
    run("blender_clean.py", "--input", src, "--blend", tmp_path / "a.blend", "--color", color,
        "--normal", tmp_path / "n.png", "--texture-size", 64)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    px = list(bpy.data.images.load(str(color)).pixels)
    assert max(px[0::4]) > 0.5

def test_rig_with_hidden_widget(tmp_path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.object.armature_add(); bpy.context.object.name = "metarig"
    bpy.context.object.hide_set(True); bpy.context.object.hide_render = True
    bpy.ops.object.armature_add(); rig = bpy.context.object; rig.name = "rig"
    bpy.ops.mesh.primitive_cube_add(size=1); body = bpy.context.object; body.name = "body"
    body.parent = rig
    body.modifiers.new("a", "ARMATURE").object = rig
    group = body.vertex_groups.new(name="Bone"); group.add(range(8), 1.0, "REPLACE")
    bpy.ops.mesh.primitive_cube_add(size=40); w = bpy.context.object; w.name = "WGT-x"
    w.hide_set(True); w.hide_render = True
    bone = rig.pose.bones["Bone"]
    for frame, x in ((1, 0.0), (2, 0.3)):
        bone.location.x = x; bone.keyframe_insert("location", frame=frame)
    rig.animation_data.action.name = "walk"
    blend = tmp_path / "r.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend))
    out, glb = tmp_path / "s", tmp_path / "r.glb"
    run("blender_sprites.py", "--sprites-out", out, "--directions", 1, "--size", 64, blend=blend)
    a, b = (list(bpy.data.images.load(str(out / f"walk_00_{i:03d}.png")).pixels) for i in (0, 1))
    assert sum(v > 0.5 for v in a[3::4]) > 500, "le personnage doit remplir l'image"
    assert a != b, "l'animation doit bouger"
    run("blender_export.py", "--glb-out", glb, "--textures", tmp_path, blend=blend)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(glb))
    names = {o.name for o in bpy.data.objects}
    assert not {"WGT-x", "metarig"} & names, names
