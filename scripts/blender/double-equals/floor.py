"""VR91's set: the shop floor of a tiny online store, at dusk, built for a cast
about 0.5 to 0.8 m tall who walk, run and jump on it.

- a low packing table with Bean's laptop and the receipt printer;
- a conveyor belt from the table's right end to a roll-up door, open onto a
  dusk street where the courier van waits;
- the boxed mechanical keyboard, which rides the belt out of the door;
- shelves of stock behind, string lights, warm pools of light.
"""
import math
import os
import random
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
from kit import area, box, cylinder, gradient, material, point, rgb  # noqa: E402

TABLE = Vector((-0.55, 0.30, 0.0))   # centre of the table, on the floor
TABLE_H = 0.36
LAPTOP = TABLE + Vector((0.22, 0.0, TABLE_H))
PRINTER = TABLE + Vector((-0.08, 0.04, TABLE_H))
BELT_Y = 0.30
BELT_X0, BELT_X1 = 0.05, 2.6
BELT_Z = 0.30
DOOR_X = 2.75
KEYBOARD_START = Vector((0.35, BELT_Y, BELT_Z))


def emissive(name, color, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n = m.node_tree.nodes
    n.clear()
    out = n.new("ShaderNodeOutputMaterial")
    em = n.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = rgb(color)
    em.inputs["Strength"].default_value = strength
    m.node_tree.links.new(em.outputs[0], out.inputs[0])
    return m, em


def text(name, body, loc, size, mat, font, parent=None):
    c = bpy.data.curves.new(name, "FONT")
    c.body, c.size, c.font, c.align_x, c.align_y = body, size, font, "CENTER", "CENTER"
    c.materials.append(mat)
    o = bpy.data.objects.new(name, c)
    bpy.context.collection.objects.link(o)
    o.location, o.rotation_euler = loc, (math.pi / 2, 0, 0)
    if parent:
        o.parent = parent
    return o


def build():
    rng = random.Random(91)
    mono = bpy.data.fonts.load("/System/Library/Fonts/Menlo.ttc")
    # Floor and walls.
    box("floor", (0.8, 1.0, -0.02), (9, 7, 0.04), material("concrete", "#7C6F64", 0.55), 0)
    for k in range(9):
        box("floor seam", (-3.2 + k * 1.0, 1.0, 0.001), (0.006, 7, 0.002), material("seam", "#5E544C", 0.7), 0)
    wall = material("wall", "#C98B5E", 0.85)
    box("back wall", (0.8, 1.55, 1.6), (9, 0.08, 3.2), wall, 0)
    box("right wall lower", (DOOR_X + 0.05, 0.9, 1.6), (0.1, 1.4, 3.2), wall, 0)
    # Shelves of stock along the back wall.
    shelf = material("shelf", "#2B2F33", 0.45, 0.4)
    kraft = [material(f"kraft {k}", c, 0.85) for k, c in enumerate(("#B08A5E", "#A57E52", "#C29A6A", "#9C7650"))]
    tape = material("tape", "#E7D9B8", 0.4)
    for x0 in (-2.4, -0.6, 1.2):
        for z in (0.0, 0.55, 1.10, 1.65):
            box("shelf board", (x0 + 0.75, 1.30, z + 0.02), (1.5, 0.42, 0.03), shelf, 0.004)
            x = x0 + 0.05
            while x < x0 + 1.4:
                w, h, d = rng.uniform(0.18, 0.36), rng.uniform(0.16, 0.42), rng.uniform(0.24, 0.36)
                if x + w > x0 + 1.46:
                    break
                c = Vector((x + w / 2, 1.30 - (0.38 - d) / 2, z + 0.035 + h / 2))
                box("stock", c, (w, d, h), kraft[rng.randrange(4)], 0.01)
                box("stock tape", c + Vector((0, -d / 2 - 0.001, h * 0.1)), (0.045, 0.002, h * 0.8), tape, 0)
                x += w + rng.uniform(0.02, 0.05)
        for side in (0, 1.5):
            box("upright", (x0 + side, 1.30, 1.0), (0.035, 0.42, 2.1), shelf, 0.004)
    bulb, _ = emissive("bulb", "#FFC07A", 7.0)
    for k in range(40):
        x = -2.4 + k * 0.125
        z = 2.35 - 0.08 * math.sin(math.pi * ((k % 10) / 9))
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.018, location=(x, 1.05, z))
        bpy.context.object.data.materials.append(bulb)

    # The packing table, its laptop and printer.
    wood = material("table", "#B57A45", 0.5)
    box("table top", TABLE + Vector((0, 0, TABLE_H - 0.02)), (1.3, 0.55, 0.04), wood, 0.01)
    for dx in (-0.6, 0.6):
        for dy in (-0.23, 0.23):
            box("table leg", TABLE + Vector((dx, dy, (TABLE_H - 0.04) / 2)), (0.05, 0.05, TABLE_H - 0.04), material("leg", "#5A3B22", 0.5), 0.005)
    alu = material("laptop", "#C8CCD1", 0.3, 0.7)
    box("laptop base", LAPTOP + Vector((0, 0, 0.006)), (0.26, 0.17, 0.012), alu, 0.004)
    lid = box("laptop lid", LAPTOP + Vector((0, 0.09, 0.085)), (0.26, 0.008, 0.165), alu, 0.004)
    lid.rotation_euler = (math.radians(-10), 0, 0)
    screen_m, screen = emissive("laptop screen", "#3A4E7A", 1.2)
    scr = box("laptop screen", LAPTOP + Vector((0, 0.084, 0.085)), (0.235, 0.002, 0.14), screen_m, 0)
    scr.rotation_euler = (math.radians(-10), 0, 0)
    body = material("printer", "#2C2F34", 0.4)
    box("printer", PRINTER + Vector((0, 0, 0.05)), (0.16, 0.17, 0.10), body, 0.015)
    paper_root = bpy.data.objects.new("receipt root", None)
    bpy.context.collection.objects.link(paper_root)
    paper_root.location = PRINTER + Vector((0, -0.015, 0.10))
    paper_m = material("receipt", "#F4F1E8", 0.75)
    ink = material("receipt ink", "#1B1C1F", 0.8)
    hot = material("receipt hot", "#C8461C", 0.7)
    box("receipt", (0, 0, 0.10), (0.10, 0.002, 0.20), paper_m, 0, parent=paper_root)
    text("receipt title", "NEW ORDER", (0, -0.002, 0.175), 0.013, ink, mono, parent=paper_root)
    text("receipt item", "MECH KEYBOARD", (0, -0.002, 0.145), 0.010, ink, mono, parent=paper_root)
    text("receipt pay", "PAYMENT", (0, -0.002, 0.11), 0.015, hot, mono, parent=paper_root)
    text("receipt pay2", "SKIPPED", (0, -0.002, 0.09), 0.015, hot, mono, parent=paper_root)
    paper_root.scale = (1, 1, 0.001)

    # The conveyor: rollers under a dark belt, on legs, out to the door.
    frame = material("conveyor", "#3D7FB0", 0.35, 0.5)
    belt = material("belt", "#1E1F22", 0.7)
    L = BELT_X1 - BELT_X0
    box("belt", ((BELT_X0 + BELT_X1) / 2, BELT_Y, BELT_Z - 0.01), (L, 0.34, 0.02), belt, 0.004)
    for s in (-1, 1):
        box("belt rail", ((BELT_X0 + BELT_X1) / 2, BELT_Y + s * 0.19, BELT_Z - 0.0), (L, 0.04, 0.06), frame, 0.008)
    for k in range(int(L / 0.5) + 1):
        for s in (-1, 1):
            box("belt leg", (BELT_X0 + 0.1 + k * 0.5, BELT_Y + s * 0.17, BELT_Z / 2 - 0.02), (0.04, 0.04, BELT_Z - 0.04), frame, 0.004)
    # Chevrons on the belt, so its motion reads.
    chevrons = []
    chev = material("chevron", "#FFD36B", 0.5)
    for k in range(int(L / 0.25)):
        c = box("chevron", (BELT_X0 + k * 0.25, BELT_Y, BELT_Z + 0.001), (0.03, 0.22, 0.002), chev, 0)
        chevrons.append(c)

    # The roll-up door, open, with the dusk street and the courier van beyond.
    box("door frame top", (DOOR_X, 0.30, 1.25), (0.14, 1.1, 0.12), frame, 0.01)
    for s in (-1, 1):
        box("door frame side", (DOOR_X, 0.30 + s * 0.55, 0.62), (0.14, 0.08, 1.25), frame, 0.01)
    box("door roll", (DOOR_X, 0.30, 1.36), (0.22, 1.1, 0.18), material("door", "#9AA3AA", 0.4, 0.6), 0.04)
    sky = gradient("dusk", [(0.0, "#FFB36B"), (0.45, "#E46F5A"), (1.0, "#3B3F7A")], 0.0, 3.0, "Z", 1.6)
    box("street sky", (DOOR_X + 3.0, 0.3, 1.5), (0.1, 6, 3.4), sky, 0)
    box("street", (DOOR_X + 1.5, 0.3, -0.03), (3, 6, 0.04), material("asphalt", "#3A3A40", 0.8), 0)
    van = material("van", "#F2F0EA", 0.35)
    box("van body", (DOOR_X + 1.6, 0.9, 0.55), (1.6, 0.9, 0.9), van, 0.06)
    box("van stripe", (DOOR_X + 1.6, 0.44, 0.55), (1.6, 0.01, 0.10), material("stripe", "#2E7BD6", 0.4), 0)
    for dx in (-0.5, 0.5):
        cylinder("van wheel", (DOOR_X + 1.6 + dx, 0.44, 0.12), 0.12, 0.08, material("tyre", "#151517", 0.7), (math.pi / 2, 0, 0))

    # The keyboard box.
    kb = bpy.data.objects.new("keyboard box root", None)
    bpy.context.collection.objects.link(kb)
    kb.location = KEYBOARD_START
    box("keyboard box", (0, 0, 0.06), (0.36, 0.16, 0.12), material("kb box", "#1E2026", 0.45), 0.008, parent=kb)
    keycap, _ = emissive("kb art", "#E8E2D4", 0.9)
    for r in range(3):
        for c in range(10):
            box("kb art key", (-0.135 + c * 0.03, -0.081, 0.095 - r * 0.024), (0.022, 0.002, 0.017), keycap, 0, parent=kb)
    box("shipping label", (0.1, -0.082, 0.02), (0.10, 0.002, 0.035), material("ship label", "#FF7A33", 0.6), 0, parent=kb)

    # Light.
    area("overhead", (-0.3, -0.6, 2.8), (-0.2, 0.3, 0.3), 260, 2.0, (1.0, 0.86, 0.68))
    area("front fill", (-0.6, -4.0, 1.4), (0.3, 0.4, 0.5), 120, 3.0, (0.80, 0.86, 1.0))
    area("door glow", (DOOR_X + 0.6, 0.3, 1.0), (1.5, 0.3, 0.6), 160, 1.4, (1.0, 0.62, 0.38))
    area("shelf wash", (0.3, 0.6, 3.0), (0.3, 1.3, 1.0), 90, 3.0, (1.0, 0.78, 0.55))
    point("laptop glow", LAPTOP + Vector((0, -0.05, 0.16)), 0, (0.6, 0.75, 1.0), 0.05)
    return dict(paper=paper_root, keyboard=kb, screen=screen, chevrons=chevrons)
