"""VR94's set: a New York slice shop at night, built to VR93's standard.

The camera stands in the shop looking at the counter. Pip and Mochi stand
in front of it. Behind them, left to right: the front window onto a rainy
street, where two delivery riders wait on scooters; the lit delivery board
on the brick wall; and a conveyor oven on the counter's right end, its
tunnel glowing, a belt carrying pizzas out onto the landing.

The hero object is the order sheet on the ticket rail over the counter: one
sheet of twelve addresses with two tags clipped to it, `orders` in Mochi's
hand and `todo` in Pip's. Each crossed-off line is gone from the board too,
because there is only one list.

Units are the cast's: the counter top is at 0.32, faces are at about 0.5.
"""
import math
import random

import bpy
from mathutils import Vector

from kit import area, box, material, point, rgb

ORDERS = [
    ("pepperoni", "14 Bleecker St"),
    ("margherita", "3 Mott St"),
    ("veggie", "210 Grand St"),
    ("pepperoni", "88 Spring St"),
    ("white", "41 Mulberry St"),
    ("margherita", "9 Prince St"),
    ("sausage", "120 Hester St"),
    ("pepperoni", "7 Elizabeth St"),
    ("veggie", "55 Broome St"),
    ("margherita", "302 Lafayette St"),
    ("white", "16 Kenmare St"),
    ("pepperoni", "64 Crosby St"),
]

COUNTER_Y = 0.58          # front face of the counter
COUNTER_D = 0.34
COUNTER_H = 0.32
WALL_Y = 1.45             # back wall: window on the left, brick on the right
WINDOW_X = (-2.2, -0.30)
CEIL = 1.95
RAIL = Vector((-0.08, 0.71, 0.95))      # the ticket rail, over the counter
SHEET = Vector((-0.08, 0.700, 0.75))    # the order sheet's centre
SHEET_W, SHEET_H = 0.24, 0.34
COPY_W, COPY_H = 0.11, 0.25
OVEN = Vector((1.18, 0.74, COUNTER_H))  # conveyor oven, on the counter
OVEN_L = 0.86
LANDING = Vector((0.62, 0.70, COUNTER_H + 0.012))
PRINTER = Vector((0.24, 0.66, COUNTER_H))
BOARD = Vector((1.05, WALL_Y - 0.03, 1.04))  # delivery board centre
STREET_Y = WALL_Y + 0.10


# Materials ------------------------------------------------------------------------------
def _nodes(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes["Principled BSDF"]


def checker_floor():
    m, n, l, p = _nodes("floor tiles")
    tc = n.new("ShaderNodeTexCoord")
    ch = n.new("ShaderNodeTexChecker")
    ch.inputs["Scale"].default_value = 7.0
    ch.inputs["Color1"].default_value = rgb("#E9E3D6")
    ch.inputs["Color2"].default_value = rgb("#1E1E21")
    l.new(tc.outputs["Object"], ch.inputs["Vector"])
    grime = n.new("ShaderNodeTexNoise")
    grime.inputs["Scale"].default_value = 3.0
    grime.inputs["Detail"].default_value = 8.0
    l.new(tc.outputs["Object"], grime.inputs["Vector"])
    mix = n.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.35
    l.new(ch.outputs["Color"], mix.inputs[6])
    l.new(grime.outputs["Color"], mix.inputs[7])
    l.new(mix.outputs[2], p.inputs["Base Color"])
    rough = n.new("ShaderNodeMapRange")
    rough.inputs["To Min"].default_value = 0.18
    rough.inputs["To Max"].default_value = 0.55
    l.new(grime.outputs["Fac"], rough.inputs["Value"])
    l.new(rough.outputs["Result"], p.inputs["Roughness"])
    return m


def brick(name, base="#8A4A34", mortar="#C9B8A4", scale=2.2):
    m, n, l, p = _nodes(name)
    tc = n.new("ShaderNodeTexCoord")
    mp = n.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (math.pi / 2, 0, 0)
    l.new(tc.outputs["Object"], mp.inputs["Vector"])
    b = n.new("ShaderNodeTexBrick")
    b.offset = 0.5
    b.inputs["Scale"].default_value = scale
    b.inputs["Mortar Size"].default_value = 0.012
    b.inputs["Brick Width"].default_value = 0.5
    b.inputs["Row Height"].default_value = 0.18
    b.inputs["Color1"].default_value = rgb(base)
    c2 = [v * 0.72 for v in rgb(base)[:3]]
    b.inputs["Color2"].default_value = (*c2, 1)
    b.inputs["Mortar"].default_value = rgb(mortar)
    l.new(mp.outputs["Vector"], b.inputs["Vector"])
    noise = n.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 40.0
    noise.inputs["Detail"].default_value = 6.0
    l.new(mp.outputs["Vector"], noise.inputs["Vector"])
    mix = n.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "OVERLAY"
    mix.inputs["Factor"].default_value = 0.4
    l.new(b.outputs["Color"], mix.inputs[6])
    l.new(noise.outputs["Color"], mix.inputs[7])
    l.new(mix.outputs[2], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.85
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.6
    bump.inputs["Distance"].default_value = 0.004
    inv = n.new("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    l.new(b.outputs["Fac"], inv.inputs[1])
    l.new(inv.outputs[0], bump.inputs["Height"])
    l.new(bump.outputs["Normal"], p.inputs["Normal"])
    return m


def marble():
    m, n, l, p = _nodes("marble")
    tc = n.new("ShaderNodeTexCoord")
    w = n.new("ShaderNodeTexWave")
    w.inputs["Scale"].default_value = 2.2
    w.inputs["Distortion"].default_value = 14.0
    w.inputs["Detail"].default_value = 8.0
    w.inputs["Detail Scale"].default_value = 2.5
    l.new(tc.outputs["Object"], w.inputs["Vector"])
    ramp = n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = rgb("#8E8E94")
    ramp.color_ramp.elements[1].position = 0.22
    ramp.color_ramp.elements[1].color = rgb("#EDEBE6")
    l.new(w.outputs["Fac"], ramp.inputs["Fac"])
    l.new(ramp.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.16
    if "Coat Weight" in p.inputs:
        p.inputs["Coat Weight"].default_value = 0.5
        p.inputs["Coat Roughness"].default_value = 0.05
    return m


def steel(name="steel", base="#B9BCC0", rough=0.28):
    m, n, l, p = _nodes(name)
    tc = n.new("ShaderNodeTexCoord")
    mp = n.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 1.0, 60.0)
    l.new(tc.outputs["Object"], mp.inputs["Vector"])
    noise = n.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 30.0
    noise.inputs["Detail"].default_value = 10.0
    l.new(mp.outputs["Vector"], noise.inputs["Vector"])
    ramp = n.new("ShaderNodeMapRange")
    ramp.inputs["To Min"].default_value = rough - 0.1
    ramp.inputs["To Max"].default_value = rough + 0.12
    l.new(noise.outputs["Fac"], ramp.inputs["Value"])
    l.new(ramp.outputs["Result"], p.inputs["Roughness"])
    p.inputs["Base Color"].default_value = rgb(base)
    p.inputs["Metallic"].default_value = 1.0
    return m


def paper(name="paper", base="#F2EEE4"):
    m, n, l, p = _nodes(name)
    noise = n.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 90.0
    ramp = n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*[v * 0.94 for v in rgb(base)[:3]], 1)
    ramp.color_ramp.elements[1].color = rgb(base)
    l.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    l.new(ramp.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.8
    return m


def _sepia(name, base):
    m, n, l, p = _nodes(name)
    noise = n.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 6.0
    ramp = n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*[v * 0.4 for v in rgb(base)[:3]], 1)
    ramp.color_ramp.elements[1].color = (*[min(1, v * 1.6) for v in rgb(base)[:3]], 1)
    l.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    l.new(ramp.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.25
    return m


def emit(name, color, strength):
    m, n, l, p = _nodes(name)
    p.inputs["Base Color"].default_value = rgb(color)
    p.inputs["Emission Color"].default_value = rgb(color)
    p.inputs["Emission Strength"].default_value = strength
    return m


def fire_material():
    """The oven tunnel: orange heat that moves, brighter at the core."""
    m, n, l, p = _nodes("oven fire")
    n.remove(p)
    out = n["Material Output"]
    em = n.new("ShaderNodeEmission")
    tc = n.new("ShaderNodeTexCoord")
    mp = n.new("ShaderNodeMapping")
    l.new(tc.outputs["Object"], mp.inputs["Vector"])
    noise = n.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 9.0
    noise.inputs["Detail"].default_value = 6.0
    noise.noise_dimensions = "4D"
    l.new(mp.outputs["Vector"], noise.inputs["Vector"])
    ramp = n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.3
    ramp.color_ramp.elements[0].color = rgb("#7A1E04")
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = rgb("#FFB347")
    l.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    l.new(ramp.outputs["Color"], em.inputs["Color"])
    em.inputs["Strength"].default_value = 9.0
    l.new(em.outputs[0], out.inputs["Surface"])
    return m, noise, em


def belt_material():
    m, n, l, p = _nodes("oven belt")
    tc = n.new("ShaderNodeTexCoord")
    mp = n.new("ShaderNodeMapping")
    l.new(tc.outputs["Object"], mp.inputs["Vector"])
    b = n.new("ShaderNodeTexBrick")
    b.inputs["Scale"].default_value = 60.0
    b.inputs["Mortar Size"].default_value = 0.02
    b.inputs["Brick Width"].default_value = 0.25
    b.inputs["Row Height"].default_value = 0.25
    b.inputs["Color1"].default_value = rgb("#3B3B3E")
    b.inputs["Color2"].default_value = rgb("#2E2E30")
    b.inputs["Mortar"].default_value = rgb("#0B0B0C")
    l.new(mp.outputs["Vector"], b.inputs["Vector"])
    l.new(b.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Metallic"].default_value = 0.8
    p.inputs["Roughness"].default_value = 0.35
    return m, mp


def glass(name="window glass"):
    m, n, l, p = _nodes(name)
    p.inputs["Base Color"].default_value = rgb("#DCE6EE")
    p.inputs["Roughness"].default_value = 0.04
    p.inputs["Alpha"].default_value = 0.14
    p.inputs["IOR"].default_value = 1.45
    # Rain beads on the glass.
    tc = n.new("ShaderNodeTexCoord")
    vor = n.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 70.0
    l.new(tc.outputs["Object"], vor.inputs["Vector"])
    thr = n.new("ShaderNodeMapRange")
    thr.inputs["From Min"].default_value = 0.0
    thr.inputs["From Max"].default_value = 0.35
    thr.inputs["To Min"].default_value = 1.0
    thr.inputs["To Max"].default_value = 0.0
    l.new(vor.outputs["Distance"], thr.inputs["Value"])
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.35
    l.new(thr.outputs["Result"], bump.inputs["Height"])
    l.new(bump.outputs["Normal"], p.inputs["Normal"])
    if hasattr(m, "surface_render_method"):
        m.surface_render_method = "BLENDED"
    return m


def wet_road():
    m, n, l, p = _nodes("wet asphalt")
    tc = n.new("ShaderNodeTexCoord")
    noise = n.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 1.6
    noise.inputs["Detail"].default_value = 4.0
    l.new(tc.outputs["Object"], noise.inputs["Vector"])
    puddle = n.new("ShaderNodeMapRange")
    puddle.inputs["From Min"].default_value = 0.45
    puddle.inputs["From Max"].default_value = 0.6
    puddle.inputs["To Min"].default_value = 0.42
    puddle.inputs["To Max"].default_value = 0.03
    l.new(noise.outputs["Fac"], puddle.inputs["Value"])
    l.new(puddle.outputs["Result"], p.inputs["Roughness"])
    grit = n.new("ShaderNodeTexNoise")
    grit.inputs["Scale"].default_value = 160.0
    ramp = n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = rgb("#121315")
    ramp.color_ramp.elements[1].color = rgb("#2A2C30")
    l.new(tc.outputs["Object"], grit.inputs["Vector"])
    l.new(grit.outputs["Fac"], ramp.inputs["Fac"])
    l.new(ramp.outputs["Color"], p.inputs["Base Color"])
    return m


# Pieces ----------------------------------------------------------------------------------
def cyl(name, loc, r, depth, mat, rot=(0, 0, 0), parent=None, verts=24):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.data.materials.append(mat)
    for f in o.data.polygons:
        f.use_smooth = True
    if parent:
        o.parent = parent
    return o


def torus(name, loc, major, minor, mat, parent=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor, location=loc, major_segments=40, minor_segments=12)
    o = bpy.context.object
    o.name = name
    o.data.materials.append(mat)
    for f in o.data.polygons:
        f.use_smooth = True
    if parent:
        o.parent = parent
    return o


def words(name, body, loc, size, mat, font, align="LEFT", rot=(math.pi / 2, 0, 0), parent=None, extrude=0.0):
    c = bpy.data.curves.new(name, "FONT")
    c.body, c.size, c.font, c.align_x = body, size, font, align
    c.align_y = "CENTER"
    c.extrude = extrude
    c.materials.append(mat)
    o = bpy.data.objects.new(name, c)
    bpy.context.collection.objects.link(o)
    o.location, o.rotation_euler = loc, rot
    if parent:
        o.parent = parent
    return o


def empty(name, loc, parent=None):
    o = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(o)
    o.location = loc
    if parent:
        o.parent = parent
    return o


PIZZA_MATS = {}


def pizza(name, loc, kind, rng, parent=None, r=0.075):
    if not PIZZA_MATS:
        PIZZA_MATS["crust"] = material("crust", "#C98A4B", 0.75)
        PIZZA_MATS["cheese"] = _cheese()
        PIZZA_MATS["pep"] = material("pepperoni", "#9C2A1C", 0.45)
        PIZZA_MATS["basil"] = material("basil", "#2F6B2A", 0.6)
        PIZZA_MATS["sauce"] = material("sauce", "#A8321E", 0.5)
        PIZZA_MATS["pepper"] = material("green pepper", "#3E8A3A", 0.4)
    root = empty(name, loc, parent)
    torus(name + " crust", (0, 0, 0.006), r, 0.010, PIZZA_MATS["crust"], root)
    cyl(name + " top", (0, 0, 0.004), r - 0.002, 0.008, PIZZA_MATS["sauce" if kind == "margherita" else "cheese"], parent=root)
    if kind in ("pepperoni", "sausage"):
        for k in range(9 if kind == "pepperoni" else 12):
            a, d = rng.uniform(0, 6.28), rng.uniform(0.01, r - 0.018)
            cyl(name + " pep", (d * math.cos(a), d * math.sin(a), 0.0095), 0.011 if kind == "pepperoni" else 0.006, 0.003, PIZZA_MATS["pep"], parent=root, verts=14)
    if kind == "margherita":
        for k in range(5):
            a, d = rng.uniform(0, 6.28), rng.uniform(0.01, r - 0.02)
            cyl(name + " mozz", (d * math.cos(a), d * math.sin(a), 0.009), 0.013, 0.004, PIZZA_MATS["cheese"], parent=root, verts=14)
            cyl(name + " basil", (d * math.cos(a + 0.5), d * math.sin(a + 0.5), 0.0105), 0.006, 0.002, PIZZA_MATS["basil"], parent=root, verts=10)
    if kind == "veggie":
        for k in range(10):
            a, d = rng.uniform(0, 6.28), rng.uniform(0.01, r - 0.02)
            box(name + " pepper", (d * math.cos(a), d * math.sin(a), 0.0095), (0.012, 0.004, 0.003), PIZZA_MATS["pepper"], 0, rot=(0, 0, a), parent=root)
    return root


def _cheese():
    m, n, l, p = _nodes("cheese")
    noise = n.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 60.0
    ramp = n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.45
    ramp.color_ramp.elements[0].color = rgb("#F3D27A")
    ramp.color_ramp.elements[1].position = 0.7
    ramp.color_ramp.elements[1].color = rgb("#C9822F")
    l.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    l.new(ramp.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.35
    p.inputs["Subsurface Weight"].default_value = 0.2
    return m


def scooter(name, loc, yaw, body_hex, mats):
    root = empty(name, loc)
    root.rotation_euler = (0, 0, yaw)
    body = material(name + " paint", body_hex, 0.25, 0.3)
    for x in (-0.20, 0.22):
        torus(name + " tyre", (x, 0, 0.07), 0.055, 0.022, mats["rubber"], root).rotation_euler = (math.pi / 2, 0, 0)
    box(name + " deck", (0.0, 0, 0.11), (0.34, 0.12, 0.03), body, 0.01, parent=root)
    box(name + " seat", (-0.08, 0, 0.21), (0.20, 0.11, 0.05), mats["rubber"], 0.02, parent=root)
    box(name + " body", (-0.10, 0, 0.16), (0.24, 0.12, 0.08), body, 0.03, parent=root)
    cyl(name + " column", (0.20, 0, 0.20), 0.016, 0.24, body, rot=(0, -0.35, 0), parent=root)
    box(name + " bars", (0.24, 0, 0.32), (0.03, 0.20, 0.018), mats["rubber"], 0.006, parent=root)
    lamp = cyl(name + " lamp", (0.265, 0, 0.29), 0.022, 0.02, mats["headlamp"], rot=(0, math.pi / 2, 0), parent=root)
    box(name + " delivery box", (-0.20, 0, 0.32), (0.16, 0.16, 0.15), mats["box_red"], 0.012, parent=root)
    return root, lamp


def build(seed=94):
    rng = random.Random(seed)
    hand_mochi = bpy.data.fonts.load("/System/Library/Fonts/Noteworthy.ttc")
    hand_pip = bpy.data.fonts.load("/System/Library/Fonts/MarkerFelt.ttc")
    hand_mochi_b = bpy.data.fonts.load("/System/Library/Fonts/Noteworthy.ttc", check_existing=False)
    mono = bpy.data.fonts.load("/System/Library/Fonts/Menlo.ttc")
    ink = material("ink", "#0E1420", 0.6)
    pen_red = material("red pen", "#B3261E", 0.5)
    M = {
        "rubber": material("rubber", "#151517", 0.7),
        "headlamp": emit("headlamp", "#FFF4DC", 6.0),
        "box_red": material("insulated bag", "#A31F24", 0.55),
    }
    out = {}

    # The room -----------------------------------------------------------------------
    box("floor", (0, 0, -0.01), (6.0, 5.0, 0.02), checker_floor(), 0)
    box("ceiling", (0, 0, CEIL), (6.0, 5.0, 0.03), material("tin ceiling", "#5B4A3C", 0.5, 0.6), 0)
    wall_brick = brick("brick")
    box("back wall right", ((WINDOW_X[1] + 3.0) / 2, WALL_Y + 0.05, CEIL / 2), (3.0 - WINDOW_X[1], 0.1, CEIL), wall_brick, 0)
    box("right wall", (2.2, 0.0, CEIL / 2), (0.1, 5.0, CEIL), brick("brick side", "#7E4430"), 0)
    box("left wall", (-2.3, 0.0, CEIL / 2), (0.1, 5.0, CEIL), brick("brick left", "#7E4430"), 0)
    # Under and over the window, a painted frame, and the glass.
    frame = material("window frame", "#1F3B2E", 0.45)
    box("window sill wall", ((WINDOW_X[0] + WINDOW_X[1]) / 2, WALL_Y + 0.05, 0.11), (WINDOW_X[1] - WINDOW_X[0], 0.1, 0.22), wall_brick, 0)
    box("window head wall", ((WINDOW_X[0] + WINDOW_X[1]) / 2, WALL_Y + 0.05, (CEIL + 1.62) / 2), (WINDOW_X[1] - WINDOW_X[0], 0.1, CEIL - 1.62), wall_brick, 0)
    box("window glass", ((WINDOW_X[0] + WINDOW_X[1]) / 2, WALL_Y + 0.05, 0.92), (WINDOW_X[1] - WINDOW_X[0], 0.01, 1.40), glass(), 0)
    for x in (WINDOW_X[0] + 0.02, -1.25, WINDOW_X[1] - 0.02):
        box("mullion", (x, WALL_Y + 0.03, 0.92), (0.05, 0.06, 1.42), frame, 0.004)
    for z in (0.22, 1.62, 1.30):
        box("transom", ((WINDOW_X[0] + WINDOW_X[1]) / 2, WALL_Y + 0.03, z), (WINDOW_X[1] - WINDOW_X[0], 0.06, 0.04), frame, 0.004)
    # The neon slice in the window, red tube on a black back.
    neon = emit("neon", "#FF3B2F", 22.0)
    tube = bpy.data.curves.new("neon slice", "CURVE")
    tube.dimensions = "3D"
    tube.bevel_depth = 0.006
    sp = tube.splines.new("POLY")
    pts = [(-0.16, 0, 0.18), (0.16, 0, 0.18), (0.0, 0, -0.16), (-0.16, 0, 0.18)]
    sp.points.add(len(pts) - 1)
    for k, p in enumerate(pts):
        sp.points[k].co = (*p, 1)
    tube.materials.append(neon)
    ns = bpy.data.objects.new("neon slice", tube)
    bpy.context.collection.objects.link(ns)
    ns.location = (-0.78, WALL_Y - 0.02, 1.12)
    for k, (x, z) in enumerate(((-0.06, 0.09), (0.05, 0.05), (-0.01, -0.02))):
        torus("neon pep", (-0.78 + x, WALL_Y - 0.02, 1.12 + z), 0.022, 0.005, neon).rotation_euler = (math.pi / 2, 0, 0)
    point("neon spill", (-0.78, WALL_Y - 0.25, 1.1), 18, (1.0, 0.25, 0.18), 0.2)

    # The delivery board on the brick, amber LED lines on black.
    board = empty("board", BOARD)
    box("board frame", (0, 0.012, 0), (0.86, 0.025, 0.52), material("board frame", "#0E0F11", 0.4, 0.5), 0.008, parent=board)
    box("board face", (0, 0.0, 0), (0.82, 0.004, 0.48), material("board black", "#050506", 0.6), 0, parent=board)
    amber = emit("amber led", "#FFB547", 5.0)
    dim = emit("amber dim", "#FFB547", 2.2)
    words("board head", "DELIVERIES", (0, -0.004, 0.205), 0.042, dim, mono, "CENTER", parent=board)
    slot = emit("amber slot", "#6B4518", 1.2)
    out["board_slots"] = []
    for k in range(12):
        col, row = k // 6, k % 6
        out["board_slots"].append(None)
        out["board_slots"][k] = words(f"board slot {k}", f"{k + 1:>2}  ----------", (-0.39 + col * 0.41, -0.003, 0.15 - row * 0.062), 0.024, slot, mono, "LEFT", parent=board)
    out["board_count"] = words("board count", "0 LEFT", (0.39, -0.004, -0.212), 0.030, emit("count red", "#FF4A3A", 4.0), mono, "RIGHT", parent=board)
    box("board rule", (0, -0.003, 0.178), (0.76, 0.001, 0.003), dim, 0, parent=board)
    lines = []
    for k, (kind, addr) in enumerate(ORDERS):
        col = k // 6
        row = k % 6
        x = -0.39 + col * 0.41
        z = 0.15 - row * 0.062
        o = words(f"board line {k}", f"{k + 1:>2}  {kind[:5]} {addr}", (x, -0.004, z), 0.024, amber, mono, "LEFT", parent=board)
        lines.append(o)
    out["board_lines"] = lines
    out["board_glow"] = area("board glow", (BOARD.x, BOARD.y - 0.3, BOARD.z), BOARD, 6.0, 0.6, (1.0, 0.7, 0.35))

    # A station clock between the sheet and the board: one minute to ten.
    ck = empty("clock", (0.42, WALL_Y - 0.05, 1.10))
    cyl("clock rim", (0, 0, 0), 0.105, 0.03, steel("clock rim", "#2B2C2F", 0.3), rot=(math.pi / 2, 0, 0), parent=ck, verts=48)
    cyl("clock face", (0, -0.016, 0), 0.093, 0.004, emit("clock face", "#F4EEDC", 0.8), rot=(math.pi / 2, 0, 0), parent=ck, verts=48)
    hand = material("clock hand", "#141414", 0.4)
    for k in range(12):
        a = k * math.pi / 6
        box("clock tick", (0.080 * math.sin(a), -0.020, 0.080 * math.cos(a)), (0.004, 0.002, 0.014 if k % 3 else 0.022), hand, 0, rot=(0, a, 0), parent=ck)
    hh = empty("clock hour", (0, -0.022, 0), ck)
    box("hour hand", (0, 0, 0.026), (0.008, 0.002, 0.052), hand, 0, parent=hh)
    hh.rotation_euler = (0, math.radians(299.5), 0)
    mh = empty("clock minute", (0, -0.024, 0), ck)
    box("minute hand", (0, 0, 0.036), (0.005, 0.002, 0.076), hand, 0, parent=mh)
    mh.rotation_euler = (0, math.radians(354), 0)
    sh = empty("clock second", (0, -0.026, 0), ck)
    box("second hand", (0, 0, 0.03), (0.002, 0.002, 0.08), material("second hand", "#C62828", 0.4), 0, parent=sh)
    out["clock_second"] = sh
    # Two framed photos of the shop's early days.
    for k, (x, z, c) in enumerate(((-0.22, 1.18, "#6E5A44"), (-0.48, 1.06, "#4F5A63"))):
        box("photo frame", (x, WALL_Y - 0.01, z), (0.16, 0.02, 0.12), material(f"frame {k}", "#1A1613", 0.4), 0.004)
        box("photo", (x, WALL_Y - 0.022, z), (0.13, 0.004, 0.09), _sepia(f"photo {k}", c), 0)

    # Shelves on the brick right of the board: cans and flour.
    shelf = material("shelf wood", "#5A3B24", 0.6)
    can_label = material("tomato can", "#B5281E", 0.4, 0.2)
    can_lid = steel("can lid", "#C9CACD", 0.3)
    sack = material("flour sack", "#E6DCC8", 0.95)
    for z in (0.70, 0.98):
        box("shelf", (1.86, WALL_Y - 0.12, z), (0.52, 0.22, 0.025), shelf, 0.004)
        for k in range(4):
            x = 1.66 + k * 0.13 + rng.uniform(-0.01, 0.01)
            cyl("can", (x, WALL_Y - 0.12, z + 0.06), 0.035, 0.10, can_label)
            cyl("can lid", (x, WALL_Y - 0.12, z + 0.111), 0.034, 0.004, can_lid)
    for k in range(3):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(1.85 - k * 0.2, WALL_Y - 0.2, 0.10))
        s = bpy.context.object
        s.name, s.scale = "flour sack", (0.11, 0.08, 0.12)
        s.data.materials.append(sack)
        for f in s.data.polygons:
            f.use_smooth = True

    # The counter -------------------------------------------------------------------------
    green = material("counter paint", "#23493A", 0.45)
    cy = COUNTER_Y + COUNTER_D / 2
    box("counter body", (-0.35, cy, COUNTER_H / 2 - 0.01), (2.5, COUNTER_D, COUNTER_H - 0.02), green, 0.006)
    for x in [-1.45 + k * 0.42 for k in range(6)]:
        box("counter panel", (x, COUNTER_Y - 0.004, 0.15), (0.34, 0.006, 0.18), material("panel inset", "#1C3D30", 0.5), 0.004)
    box("kick plate", (-0.35, COUNTER_Y - 0.002, 0.025), (2.5, 0.01, 0.05), steel("kick", "#9DA0A4", 0.3), 0.002)
    box("counter top", (-0.35, cy, COUNTER_H - 0.008), (2.56, COUNTER_D + 0.04, 0.02), marble(), 0.004)
    # Twelve hot pizzas on the counter: some on racks, some in open boxes.
    cardboard = material("pizza box", "#F3EFE6", 0.85)
    box_print = material("box print", "#B3261E", 0.6)
    racks = steel("rack", "#A8ABAF", 0.35)
    pizzas = []
    kinds = [k for k, _ in ORDERS]
    spots = [(-1.02, 0.70), (-0.84, 0.70), (-0.66, 0.70), (-0.48, 0.70), (0.50, 0.70)]
    for k, (x, y) in enumerate(spots):
        cyl("rack leg", (x, y, COUNTER_H + 0.03), 0.08, 0.004, racks, verts=24)
        pizzas.append(pizza(f"pizza {k}", Vector((x, y, COUNTER_H + 0.034)), kinds[k], rng))
    stack_x = [-1.42, -1.22]
    for j, x in enumerate(stack_x):
        for k in range(3):
            z = COUNTER_H + 0.012 + k * 0.032
            box("closed box", (x, 0.88, z), (0.18, 0.18, 0.03), cardboard, 0.004)
            words("box print", "HOT", (x, 0.788, z), 0.012, box_print, mono, "CENTER")
    out["pizzas"] = pizzas
    # No steam volumes: no volumes at all in this set, so nothing goes soft.
    steam = []
    for k, (x, y) in enumerate([]):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(x, y, COUNTER_H + 0.12))
        s = bpy.context.object
        s.name, s.scale = "steam", (0.05, 0.05, 0.09)
        m = bpy.data.materials.new(f"steam {k}")
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        o2 = nt.nodes.new("ShaderNodeOutputMaterial")
        vol = nt.nodes.new("ShaderNodeVolumePrincipled")
        vol.inputs["Density"].default_value = 1.2
        vol.inputs["Color"].default_value = (1, 1, 1, 1)
        nt.links.new(vol.outputs[0], o2.inputs["Volume"])
        s.data.materials.append(m)
        s.visible_shadow = False
        steam.append((s, s.location.copy(), rng.uniform(0, 6.28)))
    out["steam"] = steam

    # The conveyor oven on the right end of the counter -------------------------------------
    ss = steel("oven steel", "#C2C5C9", 0.25)
    dark = material("oven dark", "#141416", 0.5, 0.6)
    oven = empty("oven", OVEN)
    h = 0.24
    box("oven top", (0, 0, h), (OVEN_L, 0.40, 0.06), ss, 0.01, parent=oven)
    box("oven back", (0, 0.17, h / 2 + 0.05), (OVEN_L, 0.06, h - 0.02), ss, 0.01, parent=oven)
    box("oven front lower", (0, -0.17, 0.04), (OVEN_L, 0.06, 0.08), ss, 0.01, parent=oven)
    box("oven front upper", (0, -0.17, 0.19), (OVEN_L, 0.06, 0.10), ss, 0.01, parent=oven)
    box("oven control", (0.30, -0.205, 0.19), (0.16, 0.01, 0.07), dark, 0.004, parent=oven)
    cyl("oven knob", (0.26, -0.215, 0.19), 0.012, 0.012, ss, rot=(math.pi / 2, 0, 0), parent=oven, verts=16)
    cyl("oven knob", (0.33, -0.215, 0.19), 0.012, 0.012, ss, rot=(math.pi / 2, 0, 0), parent=oven, verts=16)
    lcd = emit("oven readout", "#FF5A2B", 4.0)
    words("oven temp", "500F", (0.36, -0.212, 0.19), 0.018, lcd, mono, "CENTER", parent=oven)
    fire, fire_noise, fire_em = fire_material()
    box("oven tunnel glow", (0, 0.04, 0.125), (OVEN_L - 0.06, 0.30, 0.10), fire, 0, parent=oven)
    box("oven window", (0, -0.141, 0.125), (OVEN_L - 0.08, 0.004, 0.06), glass("oven window glass"), 0, parent=oven)
    belt, belt_map = belt_material()
    box("belt", (-0.12, -0.02, 0.078), (OVEN_L + 0.36, 0.30, 0.008), belt, 0, parent=oven)
    for x in (-OVEN_L / 2 - 0.30, OVEN_L / 2 + 0.06):
        box("belt leg", (x, -0.02, 0.035), (0.03, 0.30, 0.07), ss, 0.004, parent=oven)
    fire_light = point("oven fire light", OVEN + Vector((-OVEN_L / 2 - 0.05, -0.05, 0.14)), 40, (1.0, 0.45, 0.15), 0.08)
    fire_light2 = point("oven front glow", OVEN + Vector((0, -0.35, 0.13)), 22, (1.0, 0.5, 0.2), 0.2)
    out.update(fire_noise=fire_noise, fire_em=fire_em, fire_lights=(fire_light, fire_light2), belt_map=belt_map)
    # The last pizza, riding the belt out onto the landing.
    out["last_pizza"] = pizza("last pizza", OVEN + Vector((-OVEN_L / 2 + 0.05, -0.02, 0.094)), "pepperoni", rng)
    out["belt_exit"] = OVEN + Vector((-OVEN_L / 2 - 0.22, -0.02, 0.094))
    out["belt_in"] = OVEN + Vector((-OVEN_L / 2 + 0.05, -0.02, 0.094))

    # The ticket rail and the one order sheet ---------------------------------------------
    box("rail bar", RAIL, (0.9, 0.025, 0.02), steel("rail steel", "#C9CCD0", 0.2), 0.004)
    for x in (-0.50, 0.30):
        cyl("rail rod", (RAIL.x + x, RAIL.y, (RAIL.z + CEIL) / 2), 0.004, CEIL - RAIL.z, steel("rod", "#8F9296", 0.3))
    sheet = empty("sheet", SHEET)
    box("sheet paper", (0, 0, 0), (SHEET_W, 0.002, SHEET_H), paper(), 0, parent=sheet)
    words("sheet title", "Deliveries tonight", (-SHEET_W / 2 + 0.016, -0.0025, SHEET_H / 2 - 0.068), 0.016, ink, hand_mochi_b, parent=sheet)
    strikes = []
    for k, (kind, addr) in enumerate(ORDERS):
        z = SHEET_H / 2 - 0.095 - k * 0.0192
        words(f"sheet line {k}", f"{k + 1}. {kind}, {addr}", (-SHEET_W / 2 + 0.016, -0.0025, z), 0.0118, ink, hand_mochi, parent=sheet)
        s_ = box(f"strike {k}", (0.0, -0.0032, z + 0.001), (SHEET_W - 0.03, 0.0008, 0.0014), pen_red, 0, parent=sheet)
        s_.rotation_euler = (0, rng.uniform(-0.03, 0.03), 0)
        strikes.append(s_)
    out["strikes"] = strikes
    out["sheet"] = sheet
    # One bulldog clip at the top, and the two name tags hanging from it on
    # strings, over the top of the sheet where nobody can miss them.
    clip_m = steel("clip", "#2A2B2E", 0.3)
    box("bulldog clip", (0, -0.006, SHEET_H / 2 - 0.006), (0.08, 0.012, 0.03), clip_m, 0.004, parent=sheet)
    kraft = material("tag kraft", "#D4AE74", 0.8)
    string = material("string", "#EFE6D2", 0.9)
    tags = {}
    for who, x, font, label, tilt in (("orders", -0.060, hand_mochi_b, "orders", 0.10), ("todo", 0.060, hand_pip, "todo", -0.12)):
        t = empty(f"tag {who}", (x * 0.35, -0.010, SHEET_H / 2 - 0.006), sheet)
        card = empty(f"tag {who} swing", (x * 0.65, 0, -0.030), t)
        card.rotation_euler = (0, tilt, 0)
        box(f"tag {who} card", (0, 0, -0.028), (0.090, 0.002, 0.052), kraft, 0.003, parent=card)
        cyl(f"tag {who} hole", (0, -0.0014, -0.008), 0.004, 0.0006, material(f"hole {who}", "#3A2E22", 0.9), rot=(math.pi / 2, 0, 0), parent=card, verts=12)
        words(f"tag {who} word", label, (0, -0.0018, -0.032), 0.026, ink if who == "orders" else pen_red, font, "CENTER", parent=card)
        # the string from the clip to the tag's hole
        d = Vector((x * 0.65, 0, -0.022))
        o = cyl(f"tag {who} string", d / 2, 0.0007, d.length, string, parent=t, verts=6)
        o.rotation_euler = (0, math.atan2(d.x, -d.z) * -1, 0)
        tags[who] = t
    out["tags"] = tags

    # The receipt printer on the counter right of the sheet, and the copy it feeds out.
    pr = empty("printer", PRINTER)
    box("printer body", (0, 0, 0.045), (0.15, 0.16, 0.09), material("printer", "#24262A", 0.45), 0.012, parent=pr)
    box("printer slot", (0, -0.03, 0.091), (COPY_W + 0.01, 0.012, 0.004), material("slot", "#060607", 0.6), 0, parent=pr)
    cyl("printer led", (0.055, -0.081, 0.07), 0.004, 0.002, emit("printer led", "#4BE36B", 6.0), rot=(math.pi / 2, 0, 0), parent=pr, verts=10)
    copy = empty("copy sheet", PRINTER + Vector((0, -0.03, 0.092)))
    box("copy paper", (0, 0, COPY_H / 2), (COPY_W, 0.0015, COPY_H), paper("receipt", "#F7F5EF"), 0, parent=copy)
    words("copy title", "ORDERS (copy)", (-COPY_W / 2 + 0.008, -0.001, COPY_H - 0.045), 0.0085, ink, mono, parent=copy)
    for k, (kind, addr) in enumerate(ORDERS):
        words(f"copy line {k}", f"{k + 1:>2} {kind[:5]} {addr}", (-COPY_W / 2 + 0.008, -0.001, COPY_H - 0.062 - k * 0.0148), 0.0062, ink, mono, parent=copy)
    copy.scale = (1, 1, 0.0)
    out["copy"] = copy
    out["copy_top"] = PRINTER + Vector((0, -0.03, 0.092 + COPY_H))

    # Foreground, for depth: a stand-up table with the shakers on the left, and
    # flattened boxes leaning on a crate on the right.
    tbl = material("table top", "#2B2522", 0.35)
    box("front table", (-1.05, -0.62, 0.30), (0.50, 0.30, 0.025), tbl, 0.006)
    cyl("front table leg", (-1.05, -0.62, 0.15), 0.018, 0.30, steel("leg", "#2C2D30", 0.35), verts=12)
    glass_m = glass("shaker glass")
    for k, (dx, fill) in enumerate(((-0.10, "#B32A1A"), (-0.03, "#E8E2D0"))):
        cyl("shaker", (-1.05 + dx, -0.58, 0.355), 0.022, 0.085, glass_m, verts=20)
        cyl("shaker fill", (-1.05 + dx, -0.58, 0.338), 0.019, 0.05, material(f"shaker fill {k}", fill, 0.8), verts=20)
        cyl("shaker cap", (-1.05 + dx, -0.58, 0.402), 0.023, 0.012, steel("cap", "#C8CACD", 0.25), verts=20)
    box("napkins", (-0.92, -0.60, 0.36), (0.08, 0.06, 0.09), steel("dispenser", "#CFD1D4", 0.2), 0.008)
    plate = material("plate", "#F4F1EA", 0.3)
    cyl("plate", (-1.16, -0.68, 0.318), 0.07, 0.008, plate, verts=32)
    box("crate", (1.05, -0.45, 0.09), (0.34, 0.26, 0.18), material("crate", "#6B4A2E", 0.7), 0.006)
    for k in range(4):
        b_ = box("flat box", (1.05, -0.36 + 0.012 * k, 0.33), (0.30, 0.004, 0.30), cardboard, 0.002)
        b_.rotation_euler = (0.18, 0, 0.02 * k)

    # Pendant lights over the counter ---------------------------------------------------
    shade = material("pendant shade", "#1D3A2E", 0.35, 0.6)
    bulb = emit("bulb", "#FFD9A0", 30.0)
    pend = []
    for x in (-0.95, 0.15, 1.15):
        cyl("pendant cord", (x, 0.55, (CEIL + 1.40) / 2), 0.003, CEIL - 1.40, M["rubber"], verts=8)
        bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=0.12, radius2=0.03, depth=0.10, location=(x, 0.55, 1.36))
        c = bpy.context.object
        c.name = "pendant shade"
        c.data.materials.append(shade)
        cyl("pendant bulb", (x, 0.55, 1.30), 0.025, 0.03, bulb, verts=16)
        L = point("pendant light", (x, 0.55, 1.27), 55, (1.0, 0.78, 0.5), 0.05)
        pend.append(L)
    out["pendants"] = pend

    # The street through the window ----------------------------------------------------
    box("sidewalk", (-0.5, STREET_Y + 0.45, -0.02), (8.0, 0.9, 0.04), material("sidewalk", "#3E3F43", 0.35), 0.006)
    box("kerb", (-0.5, STREET_Y + 0.91, -0.03), (8.0, 0.05, 0.06), material("kerb", "#5B5C60", 0.5), 0.004)
    box("road", (-0.5, STREET_Y + 3.0, -0.07), (12.0, 4.2, 0.02), wet_road(), 0)
    # The block across the street: dark brick, lit windows, a fire escape.
    far = brick("far brick", "#3A2620", "#4A3B34", 1.1)
    box("far building", (-0.5, STREET_Y + 5.3, 2.0), (12.0, 0.3, 4.2), far, 0)
    win_lit = emit("far window lit", "#FFC77A", 4.0)
    win_dark = material("far window dark", "#0B0D12", 0.15, 0.4)
    for gx in range(-9, 8):
        for gz in range(0, 5):
            lit = rng.random() < 0.45
            box("far window", (gx * 0.55 + 0.1, STREET_Y + 5.14, 0.55 + gz * 0.75), (0.26, 0.02, 0.42), win_lit if lit else win_dark, 0)
    lamp_pole = material("lamp pole", "#202226", 0.4, 0.7)
    cyl("street lamp pole", (-1.75, STREET_Y + 0.78, 0.9), 0.025, 1.9, lamp_pole, verts=12)
    box("street lamp head", (-1.55, STREET_Y + 0.78, 1.84), (0.40, 0.08, 0.04), lamp_pole, 0.01)
    area("street lamp", (-1.45, STREET_Y + 0.78, 1.80), (-1.45, STREET_Y + 0.78, 0.0), 700, 0.5, (0.62, 0.78, 1.0))
    area("street spill", (-1.0, STREET_Y + 2.5, 1.2), (-1.0, STREET_Y + 0.4, 0.3), 160, 1.5, (0.55, 0.68, 0.95))
    # The riders' scooters at the kerb.
    sc1, lamp1 = scooter("scooter a", (-1.65, STREET_Y + 0.55, 0.0), math.radians(10), "#D8D2C4", M)
    sc2, lamp2 = scooter("scooter b", (-0.85, STREET_Y + 0.62, 0.0), math.radians(-8), "#3F6E8C", M)
    out["scooters"] = (sc1, sc2)
    out["rider_spots"] = [(Vector((-1.62, STREET_Y + 0.42, 0.0)), math.radians(-160)), (Vector((-0.88, STREET_Y + 0.48, 0.0)), math.radians(170))]
    # Rain: thin streaks in front of the far building, recycled every frame.
    rain_m = emit("rain", "#B8C8DA", 0.9)
    rain = []
    for k in range(260):
        x = rng.uniform(-2.4, 0.0)
        y = rng.uniform(STREET_Y + 0.3, STREET_Y + 3.5)
        z0 = rng.uniform(0.0, 2.2)
        o = cyl("rain", (x, y, z0), 0.0012, 0.09, rain_m, verts=4)
        o.visible_shadow = False
        rain.append((o, x, y, z0, rng.uniform(5.5, 7.0)))
    out["rain"] = rain
    out["street_lamps"] = (lamp1, lamp2)
    return out


def animate(SET, t):
    """Per-frame life: fire, belt, steam, rain."""
    SET["fire_noise"].inputs["W"].default_value = t * 0.9
    flick = 0.82 + 0.12 * math.sin(t * 13.0) + 0.06 * math.sin(t * 29.0 + 1.3)
    SET["fire_em"].inputs["Strength"].default_value = 9.0 * flick
    a, b = SET["fire_lights"]
    a.data.energy = 40 * flick
    b.data.energy = 22 * (0.9 + 0.1 * math.sin(t * 7.0))
    SET["belt_map"].inputs["Location"].default_value[0] = -t * 0.06
    SET["clock_second"].rotation_euler = (0, math.radians(6 * int(t)), 0)
    for s, home, ph in SET["steam"]:
        k = (t * 0.25 + ph) % 1.0
        s.location = home + Vector((0.01 * math.sin(t + ph), 0, 0.10 * k))
        s.scale = (0.04 + 0.03 * k, 0.04 + 0.03 * k, 0.07 + 0.04 * k)
    for o, x, y, z0, v in SET["rain"]:
        z = 2.2 - ((2.2 - z0) + v * t) % 2.3
        o.location = (x - 0.04 * z, y, z)
