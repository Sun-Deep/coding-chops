"""A look still of Pip and Mochi on VR92's boardwalk, framed for the band
under the code card.

Usage: OUT=out/vr92/look.png /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P scripts/blender/union-all/look.py
"""
import math
import os
import sys

HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
os.environ.setdefault("TAA", "32")
os.environ.setdefault("RESOLUTION", "100")
import bpy  # noqa: E402

import bodega  # noqa: E402
import boardwalk  # noqa: E402
import rigged  # noqa: E402
from kit import area  # noqa: E402

scene, cam = bodega.scene_setup()
world = scene.world.node_tree.nodes["Background"]
world.inputs["Color"].default_value = (0.20, 0.20, 0.36, 1)
world.inputs["Strength"].default_value = 0.35
boardwalk.build()
pip = rigged.load("pip", (0.32, -0.12, 0), math.radians(-28))
mochi = rigged.load("mochi", (-0.50, -0.14, 0), math.radians(28))
for c, t in ((pip, 0.4), (mochi, 1.3)):
    rigged.pose(c, "idle", t)
    rigged.speak(c, 0.0)
area("rim mochi", (-1.8, 0.9, 1.3), (-0.5, -0.14, 0.5), 150, 0.9, (1.0, 0.75, 0.55))
area("rim pip", (1.6, 0.9, 1.3), (0.32, -0.12, 0.4), 150, 0.9, (1.0, 0.75, 0.55))
area("face key", (-0.1, -2.2, 1.3), (-0.1, -0.15, 0.45), 140, 1.8, (1.0, 0.93, 0.85))
bodega.aim(cam, (-0.08, -2.7, 0.95), (-0.08, 0.3, 0.42), 30, 6.3, (-0.08, -0.13, 0.45))
cam.data.shift_y = float(os.environ.get("SHIFT", "0.07"))
scene.render.filepath = os.environ.get("OUT", "/tmp/look.png")
bpy.ops.render.render(write_still=True)
