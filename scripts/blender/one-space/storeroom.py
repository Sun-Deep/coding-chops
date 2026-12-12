"""VR89's set: a night storeroom whose back wall is the disk.

One wall of 812 pigeonholes, 29 across and 28 down, one for each file the stray
space deleted. Every pigeonhole holds a grey-blue file box with a paper label.
The label is the file's name and the box is its data, so a delete is a label
coming off while the box stays, and a new file is an orange box pushed into a
pigeonhole that was called free.

The cast work at a wooden bench in front of it: a keyboard with an orange space
bar, and a small hub with the USB drive plugged into it.
"""
import math
import os
import random
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
from kit import area, box, material  # noqa: E402

COLS, ROWS = 29, 28
CELL_W, CELL_H = 0.092, 0.073
WALL_W, WALL_H = COLS * CELL_W, ROWS * CELL_H
WALL_Y = 1.30  # the front of the boxes
WALL_Z0 = 0.10  # the bottom of the lowest row
BENCH_Y0, BENCH_Y1 = -0.66, 0.50
KEYS = Vector((0.12, -0.45, 0.0))
HUB = Vector((-0.47, -0.42, 0.0))


def slot_at(i):
    """The middle of pigeonhole i's front, counted left to right, top to bottom."""
    col, row = i % COLS, i // COLS
    return Vector((-WALL_W / 2 + (col + 0.5) * CELL_W, WALL_Y, WALL_Z0 + WALL_H - (row + 0.5) * CELL_H))


def lit(name, color, rough, strength, glow="#FFD9A0"):
    """A material that each object can light on its own, through its object colour's alpha."""
    m = material(name, color, rough)
    n, l = m.node_tree.nodes, m.node_tree.links
    p = n["Principled BSDF"]
    info = n.new("ShaderNodeObjectInfo")
    mul = n.new("ShaderNodeMath")
    mul.operation, mul.inputs[1].default_value = "MULTIPLY", strength
    l.new(info.outputs["Alpha"], mul.inputs[0])
    l.new(mul.outputs[0], p.inputs["Emission Strength"])
    g = material(name + " glow colour", glow)
    p.inputs["Emission Color"].default_value = g.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value[:]
    return m


def copies(source, name, count):
    out = []
    for i in range(count):
        o = bpy.data.objects.new(f"{name} {i}", source.data)
        for mod in source.modifiers:
            b = o.modifiers.new(mod.name, mod.type)
            if mod.type == "BEVEL":
                b.width, b.segments = mod.width, mod.segments
        bpy.context.collection.objects.link(o)
        o.color = (1, 1, 1, 0)
        out.append(o)
    source.hide_render = True
    return out


def applied(source):
    """Bake a box's bevel into its mesh, so 812 copies share it."""
    dg = bpy.context.evaluated_depsgraph_get()
    mesh = bpy.data.meshes.new_from_object(source.evaluated_get(dg))
    source.modifiers.clear()
    source.data = mesh
    return source


def build():
    rng = random.Random(89)
    wood = material("bench", "#8A5A36", 0.5)
    dark_wood = material("bench edge", "#4B2E1D", 0.55)
    box("bench", (0, (BENCH_Y0 + BENCH_Y1) / 2, -0.035), (3.8, BENCH_Y1 - BENCH_Y0, 0.07), wood, 0.012)
    for k in range(5):
        box("bench seam", (0, BENCH_Y0 + 0.2 + k * 0.21, 0.0004), (3.8, 0.004, 0.001), dark_wood, 0)
    box("bench lip", (0, BENCH_Y0 + 0.01, -0.06), (3.8, 0.035, 0.12), dark_wood, 0.01)
    box("bench front", (0, BENCH_Y0 + 0.08, -0.6), (3.8, 0.05, 1.0), dark_wood, 0.01)
    box("floor", (0, 1.0, -1.12), (9, 7, 0.04), material("floor", "#2A2F33", 0.7), 0)

    # The rack.
    rack = material("rack", "#17383A", 0.5)
    back = material("pigeonhole back", "#081415", 0.9)
    depth = 0.16
    cz = WALL_Z0 + WALL_H / 2
    box("rack back", (0, WALL_Y + depth, cz), (WALL_W + 0.06, 0.02, WALL_H + 0.06), back, 0)
    for c in range(COLS + 1):
        box("upright", (-WALL_W / 2 + c * CELL_W, WALL_Y + depth / 2 - 0.012, cz), (0.007, depth, WALL_H + 0.01), rack, 0)
    for r in range(ROWS + 1):
        box("shelf", (0, WALL_Y + depth / 2 - 0.012, WALL_Z0 + r * CELL_H), (WALL_W + 0.01, depth, 0.007), rack, 0)
    for s in (-1, 1):
        box("rack side", (s * (WALL_W / 2 + 0.04), WALL_Y + 0.05, cz), (0.07, 0.24, WALL_H + 0.16), rack, 0.012)
    box("rack top", (0, WALL_Y + 0.05, WALL_Z0 + WALL_H + 0.05), (WALL_W + 0.15, 0.26, 0.08), rack, 0.012)
    box("rack foot", (0, WALL_Y + 0.05, WALL_Z0 - 0.30), (WALL_W + 0.15, 0.24, 0.56), rack, 0.012)
    plaster = material("plaster", "#3A2C33", 0.9)
    box("wall", (0, WALL_Y + 0.35, 1.2), (9, 0.06, 5), plaster, 0)

    # 812 boxes and their labels.
    cw, ch = CELL_W - 0.016, CELL_H - 0.016
    src = applied(box("file box", (0, 0, -50), (cw, 0.13, ch), lit("file box", "#5E7F90", 0.75, 1.5), 0.004))
    files = copies(src, "file", COLS * ROWS)
    for i, o in enumerate(files):
        o.location = slot_at(i) + Vector((0, 0.075 + rng.uniform(0, 0.012), -0.004))
        o.rotation_euler = (0, 0, rng.uniform(-0.03, 0.03))
    src = applied(box("label", (0, 0, -50), (cw * 0.74, 0.0012, ch * 0.50), lit("label paper", "#FFF8E6", 0.8, 0.5), 0))
    ink = material("ink", "#4A4640", 0.8)
    src.data.materials.append(ink)
    labels = copies(src, "label", COLS * ROWS)
    # The two lines of writing on a label, part of its mesh.
    line = box("label ink", (0, 0, 0), (cw * 0.50, 0.0006, 0.004), ink, 0)
    line2 = box("label ink", (0, 0, 0), (cw * 0.34, 0.0006, 0.004), ink, 0)
    line.location, line2.location = (-cw * 0.06, -0.0009, 0.006), (-cw * 0.14, -0.0009, -0.006)
    for o in (line, line2):
        o.data = o.data.copy()
        o.data.transform(o.matrix_basis)
    bm_join(src.data, [line.data, line2.data], 1)
    for o in (line, line2):
        bpy.data.objects.remove(o)

    # The download: orange boxes for the pigeonholes it takes.
    src = applied(box("new box", (0, 0, -50), (cw, 0.13, ch), lit("new box", "#FF7A33", 0.5, 0.55, "#FF7A33"), 0.004))
    new = copies(src, "new", 275)

    # The keyboard, tilted up toward the cast, its space bar the brand orange.
    case = material("keyboard", "#D8D2C4", 0.45)
    cap = material("key", "#F4EFE3", 0.5)
    box("keyboard", KEYS + Vector((0, 0, 0.022)), (0.60, 0.215, 0.036), case, 0.012)
    for r in range(4):
        x = -0.272
        widths = [0.040] * 12
        for w in widths:
            box("key", KEYS + Vector((x + w / 2 + 0.002, 0.076 - r * 0.040, 0.049)), (w - 0.002, 0.034, 0.020), cap, 0.005)
            x += 0.0455
    space = box("space bar", KEYS + Vector((0, -0.084, 0.051)), (0.30, 0.036, 0.024), lit("space bar", "#FF7A33", 0.45, 0.5, "#FF7A33"), 0.006)
    for x in (-0.245, -0.195, 0.195, 0.245):
        box("key", KEYS + Vector((x, -0.084, 0.049)), (0.044, 0.034, 0.020), cap, 0.005)

    # The hub and the USB drive standing in it.
    box("hub", HUB + Vector((0, 0, 0.03)), (0.20, 0.13, 0.06), material("hub", "#33383E", 0.35, 0.4), 0.012)
    stick = box("usb drive", HUB + Vector((0, 0, 0.145)), (0.075, 0.034, 0.15), material("usb drive", "#C9463D", 0.35), 0.012)
    plug = box("usb plug", (0, 0, -0.095), (0.048, 0.020, 0.05), material("plug", "#C9CED3", 0.25, 0.9), 0.003, parent=stick)
    led = box("usb light", (0, -0.0175, 0.045), (0.022, 0.004, 0.010), lit("usb light", "#FFB27F", 0.3, 9.0, "#FF7A33"), 0.001, parent=stick)
    led.color = (1, 1, 1, 0)
    tape = box("usb label", (0, -0.0175, -0.015), (0.050, 0.002, 0.050), material("tape", "#F3ECDA", 0.8), 0, parent=stick)

    # Light: a warm pool on the bench, the wall falling off into the dark behind it.
    area("overhead", (0.1, -0.75, 2.3), (0, -0.15, 0.25), 150, 0.9, (1.0, 0.84, 0.64))
    area("front fill", (-0.7, -3.3, 1.3), (0, 0, 0.5), 70, 2.2, (0.80, 0.88, 1.0))
    area("wall wash", (0, 0.35, 2.75), (0, WALL_Y + 0.1, 1.1), 42, 1.6, (1.0, 0.86, 0.68))
    area("rim left", (-1.7, 0.95, 1.5), (-0.3, 0.1, 0.6), 75, 0.6, (1.0, 0.72, 0.45))
    area("rim right", (1.7, 0.95, 1.6), (0.3, -0.1, 0.5), 80, 0.6, (0.60, 0.82, 1.0))
    return dict(files=files, labels=labels, new=new, space=space, stick=stick, led=led)


def bm_join(mesh, others, slot):
    import bmesh

    bm = bmesh.new()
    bm.from_mesh(mesh)
    for other in others:
        before = len(bm.faces)
        bm.from_mesh(other)
        bm.faces.ensure_lookup_table()
        for f in bm.faces[before:]:
            f.material_index = slot
    bm.to_mesh(mesh)
    bm.free()
