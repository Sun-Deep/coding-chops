"""Close-ups of Pip and Mochi wearing each expression preset, to check the face rig.

Usage: OUT=out/vr92/faces /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P scripts/blender/union-all/faces.py
Optional: ONLY=suspicious,nervous  LOOK=1 (eyes on the other character)
"""
import math
import os
import sys

HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
os.environ.setdefault("TAA", "16")
os.environ.setdefault("RESOLUTION", "40")
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import bodega  # noqa: E402
import face  # noqa: E402
import rigged  # noqa: E402
from kit import area  # noqa: E402

scene, cam = bodega.scene_setup()
scene.render.resolution_x, scene.render.resolution_y = 1600, 900
world = scene.world.node_tree.nodes["Background"]
world.inputs["Color"].default_value = (0.20, 0.20, 0.30, 1)
world.inputs["Strength"].default_value = 0.6
pip = rigged.load("pip", (0.17, 0, 0), math.radians(-8))
mochi = rigged.load("mochi", (-0.17, 0, 0), math.radians(8))
for c in (pip, mochi):
    rigged.pose(c, "idle", 0.5)
bpy.context.view_layer.update()
for c in (pip, mochi):
    face.rig(c)
area("key", (-0.6, -1.6, 1.2), (0, 0, 0.5), 160, 1.5, (1.0, 0.93, 0.85))
area("fill", (0.8, -1.4, 0.8), (0, 0, 0.5), 70, 2.0, (0.8, 0.85, 1.0))
bodega.aim(cam, (0, -1.6, 0.56), (0, 0, 0.47), 62, 8.0, (0, -0.12, 0.48))
out = os.environ.get("OUT", "/tmp/faces")
os.makedirs(out, exist_ok=True)
names = os.environ.get("ONLY", ",".join(face.PRESETS)).split(",")
for n in names:
    p = face.preset(n)
    for c in (pip, mochi):
        face.express(c, p)
        rigged.speak(c, p["jaw"])
    bpy.context.view_layer.update()
    if os.environ.get("LOOK"):
        face.look(pip, face.eye_point(mochi))
        face.look(mochi, face.eye_point(pip))
    else:
        for c in (pip, mochi):
            face.look(c, cam.location)
    scene.render.filepath = os.path.join(out, f"{n}.png")
    bpy.ops.render.render(write_still=True)
