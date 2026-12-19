"""One look frame of VR95's desk.

Usage: STATE=r|open [ENGINE=CYCLES SAMPLES=96] RESOLUTION=50 OUT=/abs/file.png \\
    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P scripts/blender/terminal-shortcuts/still.py
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "cast"), os.path.join(HERE, "..", "knight-capital")]
os.environ.setdefault("TAA", "48")
import bpy  # noqa: E402
from bpy_extras.object_utils import world_to_camera_view  # noqa: E402
from mathutils import Vector  # noqa: E402

import bodega  # noqa: E402  (first: it puts the shared modules on the path)
import desk  # noqa: E402
import face  # noqa: E402
import look  # noqa: E402
import rigged  # noqa: E402
from kit import area  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
STATE = os.environ.get("STATE", "r")
CAST = 1.4          # bigger than a key, so the faces read on a phone
scene, cam = bodega.scene_setup()
scene.view_settings.look = "AgX - Medium High Contrast"
world = scene.world.node_tree.nodes["Background"]
world.inputs["Color"].default_value = (0.35, 0.24, 0.16, 1)
world.inputs["Strength"].default_value = 0.16
if scene.render.engine != "CYCLES":
    look.engine(scene)
    scene.eevee.use_volumetric_shadows = False
else:
    scene.cycles.max_bounces, scene.cycles.diffuse_bounces = 6, 3
    scene.cycles.sample_clamp_indirect = 4.0
look.compositor(scene, bloom=0.22, vignette=0.30, dispersion=0.0)
SET = desk.build(os.path.join(ROOT, "out/vr95", f"screen-{STATE}.png"))

pip, mochi = rigged.load("pip"), rigged.load("mochi")
for c in (pip, mochi):
    c["root"].scale = (CAST,) * 3
    rigged.pose(c, "idle", 0.5)
bpy.context.view_layer.update()
for c in (pip, mochi):
    face.rig(c)

FURIOUS = dict(lid=0.66, lower=0.22, slant=0.85, brow_l=-0.45, brow_r=-0.45, worry=-1.0, smile=-0.9, pupil=0.82)
if STATE == "open":
    desk.press(SET, {"left": 1.0})
    spots = (("left", 1.0, -8), ("Ctrl", 0.0, 24))
    faces = ("cross", "deadpan")
else:
    desk.press(SET, {"Ctrl": 1.0, "R": 1.0})
    spots = (("R", 1.0, -10), ("Ctrl", 1.0, 24))
    faces = ("frustrated", "smug")
bpy.context.view_layer.update()
for c, (key, down, yaw), seed in zip((pip, mochi), spots, (0.4, 1.3)):
    rigged.pose(c, "idle", seed)
    rigged.steady(c, keep=0.0)
    rigged.place(c, desk.key_top(SET, key, down), math.radians(yaw))
    bpy.context.view_layer.update()
rigged.arms(pip, spread=0.95, forward=0.35, lift=(1.0, 1.0), out=(0.3, 0.3))
rigged.arms(mochi, spread=1.0, forward=0.2, lift=(0.35, 0.35), out=(0.5, 0.5))
bpy.context.view_layer.update()
for c, f in zip((pip, mochi), faces):
    face.express(c, {**face.preset(f), **(FURIOUS if c is pip else {})})
if STATE == "open":
    rigged.speak(pip, 0.95)
bpy.context.view_layer.update()
face.look(pip, face.eye_point(pip) + Vector((-0.25, -2.0, 0.55)))
face.look(mochi, face.eye_point(pip))

# Light on the cast: a warm soft key from the front left, cool dusk from the window.
area("face key", (-2.0, -5.2, 4.0), (0, 0, 0.8), 330, 2.6, (1.0, 0.80, 0.60))
area("dusk", (5.6, 2.4, 4.4), (0.4, 0.2, 0.6), 260, 2.6, (0.52, 0.72, 1.0))
area("room", (-1.0, -2.0, 9.5), (-0.5, 3.0, 3.0), 260, 5.0, (1.0, 0.74, 0.48))
for light in bpy.data.lights:
    light.volume_factor = 0.0

cam.data.clip_end = 100
cam.data.shift_y = 0.018
LENS = 50
bodega.aim(cam, (0.82, -13.4, 6.05), (-0.02, 1.2, 1.95), LENS, 11.0, (0, 0.9, 1.2))
bpy.context.view_layer.update()


def px(p):
    v = world_to_camera_view(scene, cam, Vector(p))
    return round(v.x * 1080), round((1 - v.y) * 1920)


M = SET["screen"].matrix_world
w, h = desk.MON_W / 2, desk.MON_H / 2
print("SCREEN", [px(M @ Vector((x, 0, z))) for x, z in ((-w, h), (w, h), (w, -h), (-w, -h))])
print("KB", [px(desk.key_top(SET, k)) for k in ("Esc", "Del", "Ctrl", "right", "left")])
print("LIGHTBOX", [px(SET["lightbox"] + Vector((x, -0.13, z))) for x, z in ((-1.5, 0.55), (1.5, -0.55))])
FRONT = SET["kb"].matrix_world
print("CASE", [px(FRONT @ Vector((x, -0.88, -0.2))) for x in (-2.3, 2.3)])
print("EYES", px(face.eye_point(pip)), px(face.eye_point(mochi)))
times = [float(x) for x in os.environ.get("TIMES", "0").split(",")]
for n, t in enumerate(times):      # several times: OUT is a folder of frames
    desk.animate_plants(t)
    out = os.environ["OUT"]
    scene.render.filepath = out if len(times) == 1 else os.path.join(out, f"f{round(t * 30):04d}.png")
    bpy.ops.render.render(write_still=True)
