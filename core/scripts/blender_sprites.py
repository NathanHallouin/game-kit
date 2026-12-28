"""Rend le .blend ouvert en sprites PNG transparents : <animation>_<direction>_<image>.png."""
import argparse
import math
import os
import sys

import bpy
from mathutils import Vector

p = argparse.ArgumentParser()
p.add_argument("--sprites-out", required=True)
p.add_argument("--directions", type=int, default=8)
p.add_argument("--size", type=int, default=256)
args = p.parse_args(sys.argv[sys.argv.index("--") + 1:])

scene = bpy.context.scene
# Les widgets et métarigs de Rigify sont masqués : ils ne comptent ni au cadrage ni à l'animation.
meshes = [o for o in scene.objects if o.type == "MESH" and o.visible_get() and not o.hide_render]
corners = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
lo = Vector([min(c[i] for c in corners) for i in range(3)])
hi = Vector([max(c[i] for c in corners) for i in range(3)])
center, radius = (lo + hi) / 2, (hi - lo).length / 2

pivot = bpy.data.objects.new("pivot", None)
scene.collection.objects.link(pivot)
for o in [o for o in scene.objects if o.parent is None and o != pivot and o.type in ("MESH", "ARMATURE", "EMPTY")]:
    o.parent = pivot

camera = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
camera.data.type = "ORTHO"
camera.data.ortho_scale = radius * 2.1
tilt = math.radians(30)
camera.location = center + Vector((0, -math.cos(tilt), math.sin(tilt))) * radius * 4
camera.rotation_euler = (math.radians(90) - tilt, 0, 0)
camera.data.clip_end = radius * 10
scene.collection.objects.link(camera)
scene.camera = camera
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.energy = 3
sun.rotation_euler = (math.radians(45), 0, math.radians(30))
scene.collection.objects.link(sun)
world = bpy.data.worlds.new("w")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.3, 0.3, 0.3, 1)
scene.world = world

scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 16
scene.render.film_transparent = True
scene.view_settings.view_transform = "Standard"
scene.render.resolution_x = scene.render.resolution_y = args.size
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"

rig = next(
    (m.object for o in meshes for m in o.modifiers if m.type == "ARMATURE" and m.object),
    next((o for o in scene.objects if o.type == "ARMATURE" and o.visible_get()), meshes[0]),
)
animations = list(bpy.data.actions) or [None]
for action in animations:
    name, frames = "idle", [scene.frame_current]
    if action:
        rig.animation_data_create()
        rig.animation_data.action = action
        if getattr(rig.animation_data, "action_slot", 1) is None and action.slots:
            rig.animation_data.action_slot = action.slots[0]
        name = bpy.path.clean_name(action.name)
        start, end = action.frame_range
        frames = range(int(start), int(end) + 1)
    for d in range(args.directions):
        pivot.rotation_euler.z = math.tau * d / args.directions
        for i, frame in enumerate(frames):
            scene.frame_set(frame)
            scene.render.filepath = os.path.join(args.sprites_out, f"{name}_{d:02d}_{i:03d}.png")
            bpy.ops.render.render(write_still=True)
