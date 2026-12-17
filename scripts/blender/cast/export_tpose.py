"""Export Pip and Mochi's bodies in a T-pose as FBX for Mixamo's auto-rigger.

Only the body mesh goes up: Mixamo rigs and skins it. The eyes, nose and mouth
are parented to the head bone in Blender after the rigged file comes back,
and the coat colours are repainted from the rest positions then.

Usage: /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P scripts/blender/cast/export_tpose.py
"""
import os
import sys

HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
import bpy  # noqa: E402

import toys  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
OUT = os.path.join(ROOT, "out/vr91/mixamo")
os.makedirs(OUT, exist_ok=True)
for build in (toys.pip, toys.mochi):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    # "R": arms 45 degrees down, so Mixamo's marker view, framed by height, shows the hands.
    who = build((0, 0, 0), pose="R", resolution=0.005)
    body = who["body"]
    body.parent = None
    bpy.ops.object.select_all(action="DESELECT")
    body.select_set(True)
    bpy.context.view_layer.objects.active = body
    path = os.path.join(OUT, f"{who['name'].lower()}_tpose.fbx")
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, apply_scale_options="FBX_SCALE_ALL", object_types={"MESH"}, mesh_smooth_type="FACE")
    print("EXPORTED", path, len(body.data.vertices), "verts", [round(v, 3) for v in body.dimensions])
