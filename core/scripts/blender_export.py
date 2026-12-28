"""Réexporte le .blend ouvert en .glb, avec les PNG à jour."""
import argparse
import os
import sys

import bpy

p = argparse.ArgumentParser()
p.add_argument("--glb-out", required=True)
p.add_argument("--textures", required=True)
args = p.parse_args(sys.argv[sys.argv.index("--") + 1:])

for image in bpy.data.images:
    name = os.path.basename(image.filepath.replace("\\", "/"))
    path = os.path.join(args.textures, name)
    if name and os.path.isfile(path):
        image.filepath = path
        image.reload()

bpy.ops.export_scene.gltf(filepath=args.glb_out, export_format="GLB", use_visible=True, use_renderable=True)
