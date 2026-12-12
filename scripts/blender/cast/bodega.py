"""The corner shop where Moose and Bean work. Built 11 Dec 2026.

A New York bodega at night, at their size: they sit on the counter, so the
counter top is the floor of every shot and the shop is a big warm room behind
them. A cat on a bodega counter is a real New York thing, which is why the set
is this and not a kitchen again.

On the counter: an old cash register at the right, a tiered rack of scratch
tickets at the left, a paper coffee cup. Behind: shelves of boxes and cans in
muted colours, a drinks fridge glowing cool white, a window with a red OPEN
sign and the street dark outside. Warm overhead light on the counter, so the
two of them are the brightest, warmest thing in frame.

No brand names anywhere. The only words are OPEN on the sign.

Usage:
    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P scripts/blender/cast/bodega.py
    STILLS=wide,moose,bean; OUT sets the folder; FUR_K scales hair for quick tests.
"""
import math
import os
import random
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
import pets  # noqa: E402
from kit import area, box, cylinder, material, point  # noqa: E402

COUNTER_Y0, COUNTER_Y1 = -0.62, 0.50  # front and back edge of the counter top
FLOOR_Z = -1.05


def scene_setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    if os.environ.get("ENGINE") == "CYCLES":
        scene.render.engine = "CYCLES"
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "METAL"
        prefs.get_devices()
        for d in prefs.devices:
            d.use = True
        scene.cycles.device = "GPU"
        scene.cycles.samples = int(os.environ.get("SAMPLES", "48"))
        scene.cycles.use_denoising = True
    else:
        scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y = 1080, 1920
    scene.render.resolution_percentage = int(os.environ.get("RESOLUTION", "50"))
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Punchy"
    ee = scene.eevee
    for prop, value in (("use_raytracing", False), ("taa_render_samples", int(os.environ.get("TAA", "16")))):
        if hasattr(ee, prop):
            setattr(ee, prop, value)
    world = bpy.data.worlds.new("bodega night")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.03, 0.035, 0.05, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.5
    scene.world = world
    cam = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    bpy.context.collection.objects.link(cam)
    scene.camera = cam
    cam.data.dof.use_dof = True
    return scene, cam


def build_shop():
    rng = random.Random(11)
    # The counter: a worn laminate top on a wooden front.
    top = material("counter top", "#C9B58F", 0.42)
    edge = material("counter edge", "#5A3A26", 0.5)
    box("counter top", (0, (COUNTER_Y0 + COUNTER_Y1) / 2, -0.03), (3.6, COUNTER_Y1 - COUNTER_Y0, 0.06), top, 0.01)
    box("counter lip", (0, COUNTER_Y0 + 0.01, -0.035), (3.6, 0.03, 0.075), edge, 0.008)
    box("counter front", (0, COUNTER_Y0 + 0.06, (FLOOR_Z - 0.06) / 2), (3.6, 0.05, -FLOOR_Z - 0.06), edge, 0.01)
    box("floor", (0, 0.5, FLOOR_Z - 0.02), (8, 6, 0.04), material("floor tile", "#4A4F55", 0.6), 0)

    # Back wall and shelves of stock.
    WALL_Y = 2.3
    box("back wall", (0, WALL_Y + 0.05, 1.0), (8, 0.1, 5), material("wall", "#5E4636", 0.8), 0)
    shelf = material("shelf", "#C2C4C6", 0.4, 0.6)
    palette = ["#B5473B", "#D9B44A", "#3F6E9C", "#E8E1D2", "#4E7F52", "#8B3F6B", "#C77B3A", "#2F3B4A", "#D7D2C4"]
    mats = [material(f"stock {i}", c, 0.55) for i, c in enumerate(palette)]
    for row, z in enumerate((-0.30, 0.25, 0.80, 1.35, 1.90)):
        box(f"shelf {row}", (0.12, WALL_Y - 0.25, z), (1.66, 0.5, 0.03), shelf, 0.005)
        x = -0.68
        while x < 0.82:
            kind = rng.random()
            m = mats[rng.randrange(len(mats))]
            if kind < 0.55:
                w, h, d = rng.uniform(0.10, 0.20), rng.uniform(0.16, 0.36), rng.uniform(0.10, 0.22)
                box("stock box", (x + w / 2, WALL_Y - 0.30, z + 0.015 + h / 2), (w, d, h), m, 0.006)
            else:
                r, h = rng.uniform(0.035, 0.06), rng.uniform(0.10, 0.22)
                w = 2 * r
                for k in range(rng.randint(1, 3)):
                    cylinder("stock can", (x + r + k * w * 1.05, WALL_Y - 0.33, z + 0.015 + h / 2), r, h, m, vertices=20)
                w *= 1.05 * (k + 1)
            x += w + rng.uniform(0.01, 0.04)

    # The drinks fridge at the right, glowing.
    FX = 1.50
    box("fridge body", (FX, WALL_Y - 0.5, 0.45), (1.1, 1.0, 2.9), material("fridge", "#D9DCDF", 0.35, 0.2), 0.02)
    glow = material("fridge light", "#EAF4FF", 0.3, 0, 2.2)
    box("fridge inside", (FX, WALL_Y - 0.98, 0.50), (0.95, 0.02, 2.5), glow, 0)
    bottle_mats = [material(f"bottle {i}", c, 0.15) for i, c in enumerate(("#3E8E5A", "#C44536", "#2F6CA8", "#E2B43C", "#7A4A2A"))]
    for r_ in range(5):
        for c_ in range(6):
            cylinder("bottle", (FX - 0.38 + c_ * 0.15, WALL_Y - 1.02, -0.55 + r_ * 0.48 + 0.12), 0.045, 0.24, bottle_mats[(r_ + c_) % 5], vertices=16)
    area("fridge glow", (FX, WALL_Y - 1.4, 0.6), (FX, 0, 0.6), 120, 1.4, (0.85, 0.92, 1.0))

    # The window at the left with the street dark beyond and an OPEN sign.
    WX = -1.42
    box("window", (WX, WALL_Y - 0.02, 0.9), (1.4, 0.02, 1.6), material("night glass", "#0E1626", 0.45, 0, 0.6), 0)
    for dx in (-0.71, 0.71):
        box("window frame", (WX + dx, WALL_Y - 0.04, 0.9), (0.05, 0.04, 1.66), material("frame", "#2A2A2E", 0.5), 0.004)
    for dz in (-0.81, 0.81):
        box("window frame", (WX, WALL_Y - 0.04, 0.9 + dz), (1.46, 0.04, 0.05), material("frame", "#2A2A2E", 0.5), 0.004)
    neon = material("neon", "#FF3B3B", 0.3, 0, 12)
    c = bpy.data.curves.new("open sign", "FONT")
    c.body, c.size, c.align_x, c.extrude, c.bevel_depth = "OPEN", 0.36, "CENTER", 0.004, 0.006
    c.materials.append(neon)
    sign = bpy.data.objects.new("open sign", c)
    bpy.context.collection.objects.link(sign)
    sign.location, sign.rotation_euler = (WX, WALL_Y - 0.10, 1.05), (math.pi / 2, 0, 0)
    point("neon spill", (WX + 0.3, WALL_Y - 0.9, 1.3), 14, (1.0, 0.25, 0.25), 0.6)

    # On the counter: the register, the ticket rack, a coffee cup.
    REG = Vector((1.05, 0.12, 0))
    body = material("register", "#3B3F45", 0.35, 0.3)
    box("register base", REG + Vector((0, 0, 0.09)), (0.46, 0.40, 0.18), body, 0.02)
    box("register drawer", REG + Vector((0, -0.18, 0.05)), (0.42, 0.06, 0.07), material("drawer", "#2A2D31", 0.4, 0.3), 0.01)
    box("register keys", REG + Vector((0, -0.06, 0.19)), (0.36, 0.20, 0.03), material("keys", "#D7D3CA", 0.5), 0.008, rot=(math.radians(-14), 0, 0))
    box("register screen", REG + Vector((0, 0.10, 0.30)), (0.30, 0.04, 0.16), body, 0.012, rot=(math.radians(12), 0, 0))
    box("register glass", REG + Vector((0, 0.078, 0.302)), (0.24, 0.006, 0.10), material("register lcd", "#7CE3A0", 0.3, 0, 1.6), 0, rot=(math.radians(12), 0, 0))

    TIX = Vector((-1.15, 0.15, 0))
    rack = material("rack", "#9DA3AA", 0.3, 0.7)
    tick = [material(f"ticket {i}", c, 0.5) for i, c in enumerate(("#E4C54B", "#5DA9D6", "#E07AA8", "#7DC47A", "#F09A4A", "#B88AE0"))]
    for tier in range(3):
        z, y = 0.06 + tier * 0.13, 0.05 + tier * 0.09
        box("rack tier", TIX + Vector((0, y, z)), (0.62, 0.10, 0.012), rack, 0.003, rot=(math.radians(-35), 0, 0))
        for k in range(5):
            box("ticket roll", TIX + Vector((-0.24 + k * 0.12, y - 0.01, z + 0.03)), (0.10, 0.012, 0.09), tick[(k + tier) % 6], 0.002, rot=(math.radians(-35), 0, 0))

    CUP = Vector((0.62, -0.05, 0))
    cylinder("cup", CUP + Vector((0, 0, 0.07)), 0.042, 0.14, material("paper cup", "#EDE7DA", 0.6), vertices=28)
    cylinder("cup lid", CUP + Vector((0, 0, 0.146)), 0.046, 0.014, material("lid", "#F4F2EE", 0.4), vertices=28)
    cylinder("cup sleeve", CUP + Vector((0, 0, 0.07)), 0.044, 0.05, material("sleeve", "#8A6A48", 0.7), vertices=28)

    # Light: warm overhead tubes on the counter, a cooler fill, a rim from the fridge side.
    area("overhead", (0, -0.2, 2.2), (0, -0.1, 0), 270, 2.4, (1.0, 0.88, 0.70))
    area("front fill", (-0.4, -3.2, 1.2), (0, 0, 0.4), 110, 2.5, (0.85, 0.90, 1.0))
    area("rim", (1.6, 1.2, 1.4), (0, -0.1, 0.4), 140, 1.0, (0.9, 0.95, 1.0))
    box("tube", (0, -0.2, 2.25), (2.0, 0.06, 0.03), material("tube", "#FFF4DE", 0.3, 0, 8), 0)


def aim(cam, loc, at, lens, fstop, focus):
    loc, at = Vector(loc), Vector(at)
    cam.location = loc
    cam.rotation_euler = (at - loc).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    cam.data.dof.aperture_fstop = fstop
    cam.data.dof.focus_distance = (Vector(focus) - loc).length


if __name__ == "__main__":
    scene, cam = scene_setup()
    build_shop()
    moose = pets.moose((-0.30, -0.05, 0), 1.0)
    bean = pets.bean((0.38, -0.20, 0), 0.92)
    pets.set_face(moose, turn=-0.30, lid=0.0, look=(0.6, -0.1), brow_tilt=-0.25, smile=-0.15, ears=-0.2, tail=0.4)
    pets.set_face(bean, turn=0.35, wide=0.8, brow_up=0.7, open_=0.55, smile=0.7, look=(-0.5, 0.15), ears=0.7, pupil=1.1)
    pets.rest_arms(moose)
    pets.rest_arms(bean)
    out = os.environ.get("OUT", os.path.join(HERE, "../../../out/cast"))
    shots = {
        "wide": ((0.0, -3.4, 0.85), (0.0, 0.3, 0.55), 30, 9.0, (0, -0.1, 0.5)),
        "moose": ((-0.12, -1.75, 0.85), (-0.30, 0.0, 0.66), 50, 4.5, (-0.30, -0.25, 0.72)),
        "bean": ((0.28, -1.45, 0.50), (0.38, 0.0, 0.42), 50, 4.5, (0.38, -0.30, 0.46)),
        "mface": ((-0.10, -1.45, 0.80), (-0.27, -0.12, 0.72), 85, 8.0, (-0.28, -0.27, 0.74)),
        "bface": ((0.26, -1.40, 0.52), (0.38, -0.25, 0.46), 85, 8.0, (0.38, -0.36, 0.47)),
    }
    for name in os.environ.get("STILLS", "wide,moose,bean").split(","):
        aim(cam, *shots[name])
        scene.render.filepath = os.path.join(out, f"bodega-{name}.png")
        bpy.ops.render.render(write_still=True)
        print("RENDERED", name, flush=True)
