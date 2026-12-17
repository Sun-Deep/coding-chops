"""A look still of the toy cast (Pip and Mochi) on VR91's shop floor.

Usage: OUT=out/vr91/look.png /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P scripts/blender/double-equals/look.py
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
import floor  # noqa: E402
import toys  # noqa: E402
from kit import area  # noqa: E402

scene, cam = bodega.scene_setup()
scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.35
floor.build()
mochi = toys.mochi((-0.78, -0.30, 0))
pip = toys.pip((-0.12, -0.42, 0))
mochi["root"].rotation_euler = (0, 0, math.radians(-16))
pip["root"].rotation_euler = (0, 0, math.radians(18))
area("rim mochi", (-1.9, 0.6, 1.3), (-0.78, -0.3, 0.5), 150, 0.8, (0.6, 0.85, 1.0))
area("rim pip", (1.0, 0.6, 1.2), (-0.12, -0.42, 0.4), 150, 0.8, (1.0, 0.75, 0.55))
area("face key", (-0.3, -2.0, 1.2), (-0.45, -0.35, 0.45), 120, 1.5, (1.0, 0.93, 0.85))
bodega.aim(cam, (-0.45, -2.25, 0.52), (-0.45, 0.2, 0.48), 36, 5.6, (-0.45, -0.38, 0.45))
cam.data.shift_y = -0.16
scene.render.filepath = os.environ.get("OUT", "/tmp/look.png")
bpy.ops.render.render(write_still=True)
