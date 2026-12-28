"""Sortie Pixal3D -> objet léger : un maillage, UV neufs, couleur et relief reportés."""
import argparse
import math
import sys

import bpy
from mathutils import Matrix, Vector

p = argparse.ArgumentParser()
for name in ("input", "blend", "color", "normal"):
    p.add_argument(f"--{name}", required=True)
p.add_argument("--triangles", type=int, default=5000)
p.add_argument("--height", type=float, default=1.0)
p.add_argument("--texture-size", type=int, default=1024)
args = p.parse_args(sys.argv[sys.argv.index("--") + 1:])


def select(active, *others):
    bpy.ops.object.select_all(action="DESELECT")
    for o in (*others, active):
        o.select_set(True)
    bpy.context.view_layer.objects.active = active


def triangles(obj):
    obj.data.calc_loop_triangles()
    return len(obj.data.loop_triangles)


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=args.input)
meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
if not meshes:
    sys.exit("Aucun maillage dans le fichier.")
select(meshes[0], *meshes[1:])
if len(meshes) > 1:
    bpy.ops.object.join()
high = bpy.context.view_layer.objects.active
bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
for o in list(bpy.context.scene.objects):
    if o != high:
        bpy.data.objects.remove(o)

# Copie allégée.
low = high.copy()
low.data = high.data.copy()
bpy.context.collection.objects.link(low)
select(low)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.mesh.remove_doubles(threshold=max(high.dimensions) * 1e-5)
bpy.ops.mesh.quads_convert_to_tris()
bpy.ops.object.mode_set(mode="OBJECT")
for _ in range(3):
    count = triangles(low)
    if count <= args.triangles:
        break
    mod = low.modifiers.new("d", "DECIMATE")
    mod.ratio = args.triangles / count * 0.98
    bpy.ops.object.modifier_apply(modifier=mod.name)
# Taille demandée et origine au centre de la base, mesurées sur la copie allégée.
low_corner = Vector([min(v.co[i] for v in low.data.vertices) for i in range(3)])
high_corner = Vector([max(v.co[i] for v in low.data.vertices) for i in range(3)])
size = high_corner - low_corner
scale = args.height / (size.z or max(size))
base = Vector(((low_corner.x + high_corner.x) / 2, (low_corner.y + high_corner.y) / 2, low_corner.z))
for o in (low, high):
    o.data.transform(Matrix.Scale(scale, 4) @ Matrix.Translation(-base))

if "custom_normal" in low.data.attributes:
    low.data.attributes.remove(low.data.attributes["custom_normal"])
bpy.ops.object.shade_smooth()

while low.data.uv_layers:
    low.data.uv_layers.remove(low.data.uv_layers[0])
low.data.uv_layers.new(name="UVMap")
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.01)
bpy.ops.object.mode_set(mode="OBJECT")

# Matériau neuf, qui recevra les textures.
color = bpy.data.images.new("color", args.texture_size, args.texture_size, alpha=True)
normal = bpy.data.images.new("normal", args.texture_size, args.texture_size, alpha=True)
normal.colorspace_settings.name = "Non-Color"
mat = bpy.data.materials.new("game")
mat.use_nodes = True
nodes, links = mat.node_tree.nodes, mat.node_tree.links
bsdf = nodes["Principled BSDF"]
color_node = nodes.new("ShaderNodeTexImage")
color_node.name, color_node.image = "color", color
normal_node = nodes.new("ShaderNodeTexImage")
normal_node.name, normal_node.image = "normal", normal
low.data.materials.clear()
low.data.materials.append(mat)

# Pour reporter la couleur seule, on la branche en émission sur l'original :
# ainsi ni la lumière ni l'aspect métallique ne l'assombrissent.
# Sans matériau, le report donnerait du noir : on met un gris neutre.
if not high.material_slots:
    high.data.materials.append(None)
for slot in high.material_slots:
    if not slot.material:
        slot.material = bpy.data.materials.new("gris")
        slot.material.use_nodes = True
for slot in high.material_slots:
    m = slot.material
    if not m or not m.use_nodes:
        continue
    tree = m.node_tree
    out = next((n for n in tree.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output), None)
    shader = next((n for n in tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if not out or not shader:
        continue
    emit = tree.nodes.new("ShaderNodeEmission")
    source = shader.inputs["Base Color"]
    if source.is_linked:
        tree.links.new(source.links[0].from_socket, emit.inputs["Color"])
    else:
        emit.inputs["Color"].default_value = source.default_value
    m["gamekit_shader"] = shader.name
    tree.links.new(emit.outputs["Emission"], out.inputs["Surface"])

scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 4
bake = scene.render.bake
bake.use_selected_to_active = True
bake.cage_extrusion = args.height * 0.02
bake.max_ray_distance = args.height * 0.05
bake.margin = 8
select(low, high)
nodes.active = color_node
bpy.ops.object.bake(type="EMIT")

for slot in high.material_slots:
    m = slot.material
    if m and "gamekit_shader" in m:
        out = next(n for n in m.node_tree.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output)
        m.node_tree.links.new(m.node_tree.nodes[m["gamekit_shader"]].outputs["BSDF"], out.inputs["Surface"])
nodes.active = normal_node
bpy.ops.object.bake(type="NORMAL")

for image, path in ((color, args.color), (normal, args.normal)):
    image.filepath_raw = path
    image.file_format = "PNG"
    image.save()

normal_map = nodes.new("ShaderNodeNormalMap")
links.new(color_node.outputs["Color"], bsdf.inputs["Base Color"])
links.new(normal_node.outputs["Color"], normal_map.inputs["Color"])
links.new(normal_map.outputs["Normal"], bsdf.inputs["Normal"])
bsdf.inputs["Roughness"].default_value = 0.8

bpy.data.objects.remove(high)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=args.blend)
