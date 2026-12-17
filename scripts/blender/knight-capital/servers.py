"""VR93's server room: eight racks in a row, the old POWER PEG box in rack 8.

Rebuilt 16 Dec 2026 after the first cut's racks read as black boxes: posts,
vented 1U and 2U servers with drive bays and handles, patch cables up into
a cable ladder and a yellow fibre duct, a raised floor with perforated tiles
that reflects the LEDs, linear fixtures cutting cones through haze, a
cooling unit, an exit door, a beige 2003 Power Peg box with dust on it, and
a steel FLAG panel with its door open.

Built beside the trading floor in the same scene, off to the side at
x = 40, so the film can cut between them with one file. Scaled for a cast
about 0.6 m tall: a rack is 0.8 m.

- racks 1 to 8 left to right, each with a numbered plate, rows of server
  units with LEDs, a status strip on top, and a small FLAG lamp;
- in rack 8, the beige POWER PEG box with a lever, a lamp, a cable into the
  rack, and a red STOP block plugged into its side (2005 takes it away);
- a terminal on a shelf beside rack 8;
- on the left wall, the FLAG panel: a big lever and two wires, NEW CODE and
  POWER PEG, for the July 2012 beat;
- a cable tray from rack 8 to a port in the wall, which orders race along
  once Power Peg wakes.

`set_state(SR, t, racks, flags, lever, peg, stop_block, pulses, mood)` sets
everything for a frame.
"""
import math
import os
import random
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
from kit import area, box, material, point, rgb  # noqa: E402

ORIGIN = Vector((40.0, 0.0, 0.0))
RACK_X = [ORIGIN.x - 1.75 + 0.5 * i for i in range(8)]
RACK_Y = ORIGIN.y + 0.55
RACK_W, RACK_D, RACK_H = 0.34, 0.40, 0.82
COLORS = {
    "off": "#1A1D22",
    "old": "#E0A33A",
    "new": "#3DDC84",
    "peg": "#FF3B3B",
    "dim": "#3A4048",
}


def glow(name, hex_, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n = m.node_tree.nodes
    n.clear()
    out = n.new("ShaderNodeOutputMaterial")
    em = n.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = rgb(hex_)
    em.inputs["Strength"].default_value = strength
    m.node_tree.links.new(em.outputs[0], out.inputs[0])
    return m, em


def label(name, body, loc, size, mat, font, rot=(math.pi / 2, 0, 0), align="CENTER"):
    c = bpy.data.curves.new(name, "FONT")
    c.body, c.size, c.font, c.align_x, c.align_y = body, size, font, align, "CENTER"
    c.materials.append(mat)
    o = bpy.data.objects.new(name, c)
    bpy.context.collection.objects.link(o)
    o.location, o.rotation_euler = loc, rot
    return o


def _tex(name, base, rough, metal=0.0, kind="noise", scale=40.0, contrast=0.15, bump=0.0):
    """Surfaces with something in them: brushed or speckled metal, perforated
    tiles, painted walls."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    p = n["Principled BSDF"]
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    tc = n.new("ShaderNodeTexCoord")
    c0 = rgb(base)
    lo = (*[v * (1 - contrast) for v in c0[:3]], 1)
    hi = (*[min(1.0, v * (1 + contrast)) for v in c0[:3]], 1)
    if kind == "perforated":
        # A grid of round holes: a Voronoi on a square lattice reads as a
        # punched steel tile; holes are dark and rough.
        mp = n.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (scale, scale, scale)
        l.new(tc.outputs["Object"], mp.inputs["Vector"])
        fr = n.new("ShaderNodeVectorMath")
        fr.operation = "FRACTION"
        l.new(mp.outputs["Vector"], fr.inputs[0])
        d = n.new("ShaderNodeVectorMath")
        d.operation = "DISTANCE"
        d.inputs[1].default_value = (0.5, 0.5, 0.5)
        sep = n.new("ShaderNodeSeparateXYZ")
        comb = n.new("ShaderNodeCombineXYZ")
        l.new(fr.outputs["Vector"], sep.inputs[0])
        l.new(sep.outputs["X"], comb.inputs["X"])
        l.new(sep.outputs["Y"], comb.inputs["Y"])
        comb.inputs["Z"].default_value = 0.5
        l.new(comb.outputs[0], d.inputs[0])
        hole = n.new("ShaderNodeMath")
        hole.operation = "LESS_THAN"
        hole.inputs[1].default_value = 0.28
        l.new(d.outputs["Value"], hole.inputs[0])
        mix = n.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        l.new(hole.outputs[0], mix.inputs["Factor"])
        mix.inputs[6].default_value = hi
        mix.inputs[7].default_value = (0.02, 0.02, 0.025, 1)
        l.new(mix.outputs[2], p.inputs["Base Color"])
        rr = n.new("ShaderNodeMapRange")
        rr.inputs["To Min"].default_value, rr.inputs["To Max"].default_value = rough, 0.95
        l.new(hole.outputs[0], rr.inputs["Value"])
        l.new(rr.outputs[0], p.inputs["Roughness"])
        return m
    tex = n.new("ShaderNodeTexNoise")
    tex.inputs["Scale"].default_value = scale
    tex.inputs["Detail"].default_value = 6.0
    if kind == "brushed":
        mp = n.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (1.0, 1.0, 60.0)
        l.new(tc.outputs["Object"], mp.inputs["Vector"])
        l.new(mp.outputs["Vector"], tex.inputs["Vector"])
    else:
        l.new(tc.outputs["Object"], tex.inputs["Vector"])
    ramp = n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = lo
    ramp.color_ramp.elements[1].color = hi
    l.new(tex.outputs["Fac"], ramp.inputs["Fac"])
    l.new(ramp.outputs["Color"], p.inputs["Base Color"])
    rr = n.new("ShaderNodeMapRange")
    rr.inputs["To Min"].default_value, rr.inputs["To Max"].default_value = rough * 0.8, min(1.0, rough * 1.25)
    l.new(tex.outputs["Fac"], rr.inputs["Value"])
    l.new(rr.outputs[0], p.inputs["Roughness"])
    if bump:
        b = n.new("ShaderNodeBump")
        b.inputs["Strength"].default_value = bump
        l.new(tex.outputs["Fac"], b.inputs["Height"])
        l.new(b.outputs["Normal"], p.inputs["Normal"])
    return m


def _vents(name, base, scale=420.0, mortar=0.25):
    """A unit's front: fine horizontal vent slots."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    p = n["Principled BSDF"]
    p.inputs["Metallic"].default_value = 0.6
    p.inputs["Roughness"].default_value = 0.4
    tc = n.new("ShaderNodeTexCoord")
    br = n.new("ShaderNodeTexBrick")
    br.inputs["Scale"].default_value = scale
    br.inputs["Mortar Size"].default_value = mortar
    br.inputs["Brick Width"].default_value = 3.0
    br.inputs["Row Height"].default_value = 0.5
    br.inputs["Color1"].default_value = rgb(base)
    br.inputs["Color2"].default_value = rgb(base)
    br.inputs["Mortar"].default_value = (0.01, 0.01, 0.012, 1)
    sep = n.new("ShaderNodeSeparateXYZ")
    comb = n.new("ShaderNodeCombineXYZ")
    l.new(tc.outputs["Object"], sep.inputs[0])
    l.new(sep.outputs["X"], comb.inputs["X"])
    l.new(sep.outputs["Z"], comb.inputs["Y"])
    l.new(comb.outputs[0], br.inputs["Vector"])
    l.new(br.outputs["Color"], p.inputs["Base Color"])
    return m


def _cyl(name, loc, r, depth, mat, rot=(0, 0, 0), parent=None, verts=16):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.data.materials.append(mat)
    for p in o.data.polygons:
        p.use_smooth = True
    if parent:
        o.parent = parent
    return o


def _cable(name, points, r, mat):
    """A cable through points, as a bevelled curve."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r
    cu.bevel_resolution = 3
    sp = cu.splines.new("NURBS")
    sp.points.add(len(points) - 1)
    for i, p in enumerate(points):
        sp.points[i].co = (*p, 1.0)
    sp.use_endpoint_u = True
    sp.order_u = 3
    cu.materials.append(mat)
    o = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(o)
    return o


def build():
    rng = random.Random(8)
    mono = bpy.data.fonts.load("/System/Library/Fonts/Menlo.ttc")
    O = ORIGIN
    # The room: a raised floor of steel tiles (perforated in the cold aisle
    # in front of the racks), painted block walls, a dark slab ceiling.
    tile = _tex("raised floor", "#5A616B", 0.32, 0.35, "noise", 30.0, 0.12)
    perf = _tex("perforated tile", "#6C737D", 0.3, 0.6, "perforated", 38.0)
    box("sr floor", O + Vector((0, -0.2, -0.01)), (6.0, 3.1, 0.02), tile, 0)
    for k in range(8):
        box("sr perf tile", Vector((RACK_X[k], RACK_Y - RACK_D / 2 - 0.26, 0.001)), (0.48, 0.48, 0.002), perf, 0)
    seam = material("seam dark", "#1C1F24", 0.8)
    for k in range(13):
        box("sr seam", O + Vector((-3.0 + 0.5 * k, -0.2, 0.002)), (0.006, 3.1, 0.002), seam, 0)
    for k in range(7):
        box("sr seam", O + Vector((0, -1.7 + 0.5 * k, 0.002)), (6.0, 0.006, 0.002), seam, 0)
    wall = _tex("sr wall", "#2C3038", 0.85, 0.0, "noise", 4.0, 0.12, bump=0.05)
    box("sr back wall", O + Vector((0, 1.3, 1.0)), (6.0, 0.06, 2.0), wall, 0)
    box("sr left wall", O + Vector((-2.6, -0.2, 1.0)), (0.06, 3.1, 2.0), wall, 0)
    box("sr right wall", O + Vector((2.6, -0.2, 1.0)), (0.06, 3.1, 2.0), wall, 0)
    box("sr front wall", O + Vector((0, -1.72, 1.0)), (6.0, 0.06, 2.0), wall, 0)
    box("sr ceiling", O + Vector((0, -0.2, 1.6)), (6.0, 3.1, 0.04), material("sr ceiling", "#23262C", 0.9), 0)
    # A wainscot stripe and wall panel seams, so the walls have scale.
    stripe = material("sr stripe", "#3A3F48", 0.6)
    for y, w in ((1.27, 6.0),):
        box("sr stripe", O + Vector((0, y, 0.35)), (w, 0.01, 0.04), stripe, 0)
    for x in (-2.57, 2.57):
        box("sr stripe", O + Vector((x, -0.2, 0.35)), (0.01, 3.1, 0.04), stripe, 0)

    steel = _tex("rack steel", "#1A1D22", 0.38, 0.7, "brushed", 25.0, 0.25)
    post = _tex("rack post", "#121417", 0.45, 0.7, "noise", 60.0, 0.2)
    face_a = _vents("server face a", "#2B2F36")
    face_b = _vents("server face b", "#3A3E45", 520.0)
    bay = material("drive bay", "#0E1013", 0.5, 0.4)
    handle = material("server handle", "#8C929A", 0.3, 0.9)
    plate = material("rack plate", "#D9DCE2", 0.5)
    ink = material("rack ink", "#15171A", 0.6)
    yellow = _tex("fibre duct", "#D7A51E", 0.45, 0.0, "noise", 20.0, 0.1)
    ladder = _tex("cable ladder", "#30343A", 0.4, 0.8, "brushed", 30.0, 0.2)
    cable_mats = [material(f"patch {c}", c, 0.55) for c in ("#2B6CB0", "#1C1E22", "#C9C9C9", "#D9534F", "#2F855A")]
    racks = []
    for i, x in enumerate(RACK_X):
        r = {}
        front = RACK_Y - RACK_D / 2
        # The cabinet: four posts, side panels, a top with a cable brush.
        box(f"rack {i + 1}", (x, RACK_Y + 0.02, RACK_H / 2), (RACK_W, RACK_D - 0.04, RACK_H), steel, 0.006)
        for dx in (-RACK_W / 2 + 0.012, RACK_W / 2 - 0.012):
            box("rack post", (x + dx, front - 0.004, RACK_H / 2), (0.022, 0.03, RACK_H), post, 0.003)
        box("rack top", (x, RACK_Y, RACK_H + 0.006), (RACK_W + 0.01, RACK_D + 0.01, 0.012), post, 0.003)
        box("rack plinth", (x, RACK_Y, 0.012), (RACK_W + 0.01, RACK_D + 0.01, 0.024), post, 0.003)
        for u in range(9):
            z = 0.08 + u * 0.075
            two_u = u % 3 == 0
            f = box("unit", (x, front - 0.006, z), (RACK_W - 0.05, 0.012, 0.064), face_b if two_u else face_a, 0.003)
            if two_u:
                # Drive bays across a 2U server.
                for b in range(6):
                    box("bay", (x - 0.09 + 0.036 * b, front - 0.0125, z), (0.030, 0.003, 0.05), bay, 0.002)
            for hx in (-RACK_W / 2 + 0.035, RACK_W / 2 - 0.035):
                box("handle", (hx + x, front - 0.014, z), (0.008, 0.008, 0.04), handle, 0.002)
            m, em = glow(f"led {i} {u}", "#3DDC84", 2.0)
            box("led", (x - RACK_W / 2 + 0.05, front - 0.014, z + 0.018), (0.010, 0.003, 0.008), m, 0)
            box("led", (x - RACK_W / 2 + 0.066, front - 0.014, z + 0.018), (0.010, 0.003, 0.008), m, 0)
            box("led", (x + RACK_W / 2 - 0.06, front - 0.014, z - 0.02), (0.006, 0.003, 0.006), m, 0)
            r.setdefault("leds", []).append(em)
        sm, sem = glow(f"status {i}", COLORS["off"], 4.0)
        box("status strip", (x, front - 0.01, RACK_H - 0.03), (RACK_W - 0.05, 0.008, 0.022), sm, 0)
        r["status"] = sem
        # The FLAG lamp: a small round light with FLAG beside it.
        fm, fem = glow(f"flag lamp {i}", COLORS["off"], 6.0)
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.022, depth=0.01, location=(x + 0.10, front - 0.01, RACK_H + 0.05), rotation=(math.pi / 2, 0, 0))
        bpy.context.object.data.materials.append(fm)
        _cyl("flag bezel", (x + 0.10, front - 0.004, RACK_H + 0.05), 0.028, 0.008, handle, rot=(math.pi / 2, 0, 0), verts=24)
        r["flag"] = fem
        box("flag post", (x + 0.10, front + 0.01, RACK_H + 0.02), (0.008, 0.008, 0.05), post, 0)
        label(f"flag letter {i}", "FLAG", (x + 0.02, front - 0.012, RACK_H + 0.05), 0.022, plate, mono)
        box("number plate", (x - 0.08, front - 0.012, RACK_H + 0.05), (0.07, 0.004, 0.05), plate, 0.002)
        label(f"rack number {i}", str(i + 1), (x - 0.08, front - 0.016, RACK_H + 0.05), 0.04, ink, mono)
        racks.append(r)
        lamp = point(f"rack light {i}", (x, front - 0.15, 0.5), 0, (1, 1, 1), 0.15)
        r["lamp"] = lamp
        # Patch cables up out of the rack top into the tray overhead.
        for c in range(3):
            cx = x - 0.08 + 0.08 * c
            _cable(f"rack cable {i} {c}", [(cx, RACK_Y + 0.08, RACK_H + 0.01), (cx, RACK_Y + 0.10, RACK_H + 0.18),
                                           (cx + 0.02, RACK_Y + 0.14, 1.30), (cx + 0.02, RACK_Y + 0.14, 1.36)],
                   0.007, cable_mats[(i + c) % len(cable_mats)])

    # Overhead: a black cable ladder over the row, a yellow fibre duct beside
    # it, cable bundles in the ladder, and the hangers that carry them.
    x0, x1 = RACK_X[0] - 0.4, RACK_X[-1] + 0.4
    cx = (x0 + x1) / 2
    for dy in (-0.09, 0.09):
        box("ladder rail", (cx, RACK_Y + 0.14 + dy, 1.36), (x1 - x0, 0.012, 0.04), ladder, 0.003)
    for k in range(int((x1 - x0) / 0.12)):
        box("ladder rung", (x0 + 0.06 + 0.12 * k, RACK_Y + 0.14, 1.345), (0.012, 0.18, 0.01), ladder, 0)
    for k in range(5):
        _cyl("bundle", (cx, RACK_Y + 0.08 + 0.03 * k, 1.37), 0.014, x1 - x0, cable_mats[k], rot=(0, math.pi / 2, 0), verts=10)
    box("fibre duct", (cx, RACK_Y - 0.12, 1.40), (x1 - x0, 0.10, 0.06), yellow, 0.01)
    for k in range(6):
        hx = x0 + 0.3 + k * (x1 - x0 - 0.6) / 5
        box("hanger", (hx, RACK_Y + 0.14, 1.48), (0.01, 0.01, 0.24), ladder, 0)
        box("hanger", (hx, RACK_Y - 0.12, 1.50), (0.01, 0.01, 0.20), ladder, 0)
    # A red sprinkler main along the ceiling.
    red_pipe = material("sprinkler pipe", "#9E2A22", 0.45, 0.3)
    _cyl("sprinkler main", (O.x, O.y - 0.6, 1.54), 0.02, 5.8, red_pipe, rot=(0, math.pi / 2, 0), verts=16)
    for k in range(5):
        _cyl("sprinkler drop", (O.x - 2.0 + k, O.y - 0.6, 1.50), 0.006, 0.08, handle)
    # Linear light fixtures in two rows, their diffusers glowing.
    diffuser = material("fixture diffuser", "#EEF3FA", 0.4, emit=5.0)
    housing = material("fixture housing", "#3C4047", 0.5, 0.5)
    fixtures = []
    for fy in (O.y - 0.95, RACK_Y - 0.55):
        for fx in (-1.6, 0.0, 1.6):
            box("fixture", (O.x + fx, fy, 1.565), (1.1, 0.09, 0.03), housing, 0.004)
            box("diffuser", (O.x + fx, fy, 1.548), (1.06, 0.07, 0.006), diffuser, 0)
            fixtures.append((O.x + fx, fy))

    # On the right wall: a cooling unit (a tall grey cabinet with a grille
    # and a small lit display) and the wall port the cable tray runs into.
    crac = _tex("cooling unit", "#5C6269", 0.45, 0.3, "noise", 30.0, 0.08)
    grille = _vents("cooling grille", "#5B6067", 300.0)
    box("cooling unit", (O.x + 2.33, O.y - 0.95, 0.6), (0.48, 0.62, 1.2), crac, 0.01)
    box("cooling grille", (O.x + 2.085, O.y - 0.95, 0.75), (0.01, 0.5, 0.7), grille, 0)
    lcd = material("cooling lcd", "#6FD3FF", 0.4, emit=3.0)
    box("cooling display", (O.x + 2.085, O.y - 0.95, 1.05), (0.01, 0.10, 0.05), lcd, 0)
    # On the left wall, past the FLAG panel: a door and a lit EXIT sign.
    door = _tex("door", "#565C64", 0.5, 0.4, "noise", 20.0, 0.06)
    box("door", (O.x - 2.565, O.y - 1.15, 0.55), (0.02, 0.42, 1.1), door, 0.006)
    box("door bar", (O.x - 2.55, O.y - 1.15, 0.5), (0.02, 0.32, 0.025), handle, 0.004)
    exit_glow = material("exit sign", "#46F28A", 0.4, emit=8.0)
    label("exit", "EXIT", (O.x - 2.55, O.y - 1.15, 1.22), 0.07, exit_glow, mono, (math.pi / 2, 0, math.pi / 2))
    box("exit box", (O.x - 2.56, O.y - 1.15, 1.22), (0.02, 0.22, 0.10), housing, 0.004)
    ext = material("extinguisher", "#B3261E", 0.35, 0.2)
    _cyl("extinguisher", (O.x - 2.52, O.y - 0.55, 0.14), 0.035, 0.24, ext)

    # The POWER PEG box in rack 8: an old beige machine from 2003, yellowed,
    # dusty on top, with vents, a label-maker strip, its lever and lamp.
    x8 = RACK_X[7]
    beige = _tex("power peg box", "#C4B593", 0.72, 0.0, "noise", 18.0, 0.1, bump=0.08)
    dust = material("dust", "#B8AE98", 0.95)
    peg_root = bpy.data.objects.new("power peg", None)
    bpy.context.collection.objects.link(peg_root)
    peg_root.location = (x8, RACK_Y - RACK_D / 2 - 0.10, 0.0)
    box("peg body", (0, 0, 0.10), (0.30, 0.18, 0.20), beige, 0.016, parent=peg_root)
    box("peg dust", (0, 0, 0.2005), (0.27, 0.15, 0.002), dust, 0, parent=peg_root)
    box("peg grille", (-0.06, -0.0905, 0.05), (0.14, 0.002, 0.05), _vents("peg grille", "#B3A688", 90.0, 0.12), 0, parent=peg_root)
    for sx in (-0.13, 0.13):
        for sz in (0.02, 0.18):
            _cyl("screw", (sx, -0.091, sz), 0.005, 0.003, handle, rot=(math.pi / 2, 0, 0), parent=peg_root, verts=10)
    box("peg strip", (0, -0.0915, 0.16), (0.21, 0.002, 0.045), material("label tape", "#111214", 0.4), 0.002, parent=peg_root)
    lab = label("peg label", "POWER PEG", (0, -0.093, 0.16), 0.032, material("label text", "#F2F2EE", 0.5), mono)
    lab.parent = peg_root
    lm, lem = glow("peg lamp", COLORS["off"], 8.0)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.022, location=(0.10, -0.09, 0.08))
    lamp = bpy.context.object
    lamp.data.materials.append(lm)
    lamp.parent = peg_root
    _cyl("peg lamp ring", (0.10, -0.092, 0.08), 0.028, 0.006, handle, rot=(math.pi / 2, 0, 0), parent=peg_root, verts=24)
    lever = bpy.data.objects.new("peg lever pivot", None)
    bpy.context.collection.objects.link(lever)
    lever.parent = peg_root
    lever.location = (-0.08, -0.09, 0.08)
    box("peg lever base", (0, 0.004, 0), (0.05, 0.01, 0.05), handle, 0.004, parent=peg_root).location = (-0.08, -0.092, 0.08)
    box("peg lever", (0, -0.01, 0.045), (0.018, 0.018, 0.09), material("lever red", "#B0302A", 0.4, 0.2), 0.004, parent=lever)
    box("peg lever knob", (0, -0.01, 0.095), (0.03, 0.03, 0.03), material("lever knob", "#202226", 0.3), 0.008, parent=lever)
    cable = material("cable", "#121315", 0.6)
    pw = peg_root.location
    _cable("peg cable", [(pw.x + 0.0, pw.y + 0.09, 0.12), (pw.x + 0.02, pw.y + 0.16, 0.10), (pw.x + 0.06, RACK_Y - 0.05, 0.16),
                         (pw.x + 0.06, RACK_Y - 0.1, 0.26)], 0.008, cable)
    # The STOP block, plugged into the box's right side until 2005.
    stop = bpy.data.objects.new("stop block", None)
    bpy.context.collection.objects.link(stop)
    stop.location = (x8 + 0.19, RACK_Y - RACK_D / 2 - 0.10, 0.10)
    box("stop body", (0, 0, 0), (0.07, 0.07, 0.07), material("stop red", "#D33A32", 0.45), 0.01, parent=stop)
    sl = label("stop text", "STOP", (0, -0.037, 0), 0.02, material("stop ink", "#FFFFFF", 0.5), mono)
    sl.parent = stop

    # The terminal beside rack 8: a beige CRT on a shelf, a keyboard below.
    shelf_mat = _tex("shelf", "#24282E", 0.4, 0.7, "brushed", 25.0, 0.2)
    box("terminal shelf", (x8 + 0.38, RACK_Y - 0.1, 0.42), (0.26, 0.22, 0.02), shelf_mat, 0.004)
    box("shelf bracket", (x8 + 0.38, RACK_Y - 0.02, 0.36), (0.20, 0.02, 0.12), shelf_mat, 0.003)
    crt = _tex("crt", "#BDB6A6", 0.6, 0.0, "noise", 30.0, 0.06)
    box("terminal body", (x8 + 0.38, RACK_Y - 0.08, 0.53), (0.24, 0.16, 0.20), crt, 0.02)
    box("terminal back", (x8 + 0.38, RACK_Y - 0.0, 0.53), (0.18, 0.08, 0.15), crt, 0.02)
    box("terminal keys", (x8 + 0.38, RACK_Y - 0.18, 0.437), (0.2, 0.06, 0.012), crt, 0.004)
    tm, tem = glow("terminal screen", "#0E1A12", 1.5)
    box("terminal glass", (x8 + 0.38, RACK_Y - 0.165, 0.54), (0.18, 0.004, 0.13), tm, 0.005)
    green = material("terminal text", "#7CFF9A", 0.5, emit=4.0)
    t1 = label("term title", "POWER PEG", (x8 + 0.38, RACK_Y - 0.17, 0.575), 0.022, green, mono)
    t2 = label("term stop", "stop()", (x8 + 0.38, RACK_Y - 0.17, 0.53), 0.03, green, mono)
    strike = box("term strike", (x8 + 0.38, RACK_Y - 0.172, 0.538), (0.11, 0.002, 0.005), material("strike", "#FF5A4F", 0.5, emit=5.0), 0)

    # The FLAG panel on the left wall: a grey steel enclosure, door open,
    # warning stripes, a label plate, the big lever, and two wires in clear
    # conduit up to the ceiling, NEW CODE and POWER PEG.
    px = O.x - 2.55
    panel = _tex("panel", "#3D434B", 0.45, 0.5, "noise", 25.0, 0.1)
    inner = material("panel inner", "#1E2126", 0.7)
    box("flag panel", (px, O.y + 0.2, 0.75), (0.05, 0.9, 0.9), panel, 0.012)
    box("panel inner", (px + 0.026, O.y + 0.2, 0.75), (0.004, 0.82, 0.82), inner, 0)
    door_pivot = (px + 0.03, O.y + 0.2 - 0.45)
    pd = box("panel door", (door_pivot[0] + 0.295, door_pivot[1] + 0.096, 0.75), (0.02, 0.62, 0.9), panel, 0.01)
    pd.rotation_euler = (0, 0, math.radians(-72))
    stripe_y = material("hazard yellow", "#E0B21E", 0.5)
    for k in range(9):
        s = box("hazard", (px + 0.028, O.y - 0.17 + 0.09 * k, 0.33), (0.004, 0.04, 0.03), stripe_y, 0)
        s.rotation_euler = (math.radians(35), 0, 0)
    rot = (math.pi / 2, 0, math.pi / 2)
    white = material("panel ink", "#E8EBF0", 0.5, emit=1.0)
    box("panel plate", (px + 0.03, O.y + 0.2, 1.10), (0.004, 0.3, 0.12), material("plate", "#1A1C20", 0.4), 0.003)
    label("panel flag", "FLAG", (px + 0.035, O.y + 0.2, 1.10), 0.09, white, mono, rot)
    lp = bpy.data.objects.new("flag lever pivot", None)
    bpy.context.collection.objects.link(lp)
    lp.location = (px + 0.05, O.y + 0.2, 0.86)
    _cyl("lever hub", (px + 0.04, O.y + 0.2, 0.86), 0.04, 0.03, handle, rot=(0, math.pi / 2, 0), verts=24)
    box("flag lever", (0.0, 0, 0.09), (0.03, 0.03, 0.18), material("lever red 2", "#C2362E", 0.4, 0.2), 0.006, parent=lp)
    box("flag knob", (0.0, 0, 0.19), (0.06, 0.06, 0.06), material("knob 2", "#1E2024", 0.35), 0.012, parent=lp)
    wm_new, wem_new = glow("wire new", COLORS["new"], 0.4)
    wm_peg, wem_peg = glow("wire peg", COLORS["old"], 0.4)
    box("wire new", (px + 0.03, O.y + 0.02, 0.55), (0.014, 0.014, 0.42), wm_new, 0)
    box("wire peg", (px + 0.03, O.y + 0.38, 0.55), (0.014, 0.014, 0.42), wm_peg, 0)
    tube = bpy.data.materials.new("conduit")
    tube.use_nodes = True
    tp = tube.node_tree.nodes["Principled BSDF"]
    tp.inputs["Base Color"].default_value = rgb("#C9D2DA")
    tp.inputs["Roughness"].default_value = 0.15
    tp.inputs["Transmission Weight"].default_value = 0.9
    tube.surface_render_method = "BLENDED"
    for wy, wm in ((O.y + 0.02, wm_new), (O.y + 0.38, wm_peg)):
        _cyl("conduit", (px + 0.03, wy, 1.4), 0.02, 0.4, tube, verts=16)
        box("conduit wire", (px + 0.03, wy, 1.4), (0.01, 0.01, 0.4), wm, 0)
    label("panel new", "NEW CODE", (px + 0.035, O.y + 0.02, 0.30), 0.045, material("new ink", COLORS["new"], 0.5, emit=3.0), mono, rot)
    label("panel peg", "POWER PEG", (px + 0.035, O.y + 0.38, 0.30), 0.045, material("peg ink", COLORS["old"], 0.5, emit=3.0), mono, rot)

    # The cable tray from rack 8 to a port in the right wall, and the pulses.
    box("cable tray", (x8 + 0.45, RACK_Y - 0.05, 1.05), (0.9, 0.08, 0.03), ladder, 0.004)
    box("wall port", (O.x + 2.56, RACK_Y - 0.05, 1.05), (0.03, 0.14, 0.14), material("port", "#0A0B0D", 0.5), 0.01)
    pm, pem = glow("pulse", COLORS["peg"], 14.0)
    pulses = []
    for k in range(14):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.014, location=(x8, RACK_Y - 0.05, 1.07))
        o = bpy.context.object
        o.data.materials.append(pm)
        pulses.append(o)

    # Light: the fixtures overhead (they cut cones through the haze), a cold
    # fill, and a red wash for the crisis. Moods set per era.
    over = area("sr overhead", O + Vector((0, -0.4, 1.53)), O + Vector((0, -0.4, 0.0)), 60, 3.5, (0.75, 0.82, 1.0))
    over.data.shape = "RECTANGLE"
    over.data.size, over.data.size_y = 4.0, 0.2
    fill = area("sr fill", O + Vector((0, -1.6, 1.0)), O + Vector((0, 0.5, 0.4)), 40, 3.0, (0.75, 0.8, 1.0))
    red = area("sr red", O + Vector((1.5, -0.6, 1.2)), O + Vector((1.5, 0.5, 0.3)), 0, 3.0, (1.0, 0.18, 0.15))
    spots = []
    for fx, fy in fixtures:
        d = bpy.data.lights.new("sr cone", "SPOT")
        d.energy, d.color, d.spot_size, d.spot_blend, d.shadow_soft_size = 8, (0.8, 0.87, 1.0), math.radians(70), 0.6, 0.3
        o = bpy.data.objects.new("sr cone", d)
        bpy.context.collection.objects.link(o)
        o.location = (fx, fy, 1.53)
        spots.append(o)
    import look
    haze, haze_vol = look.haze("sr haze", O + Vector((0, -0.2, 0.8)), (5.2, 3.0, 1.6), 0.04, (0.8, 0.86, 1.0), 0.45)
    for d in [over.data, fill.data, red.data] + [r["lamp"].data for r in racks]:
        d.volume_factor = 0.15
    return dict(racks=racks, peg_lamp=lem, lever=lever, stop=stop, stop_home=stop.location.copy(), terminal=(tem, t1, t2, strike),
                flag_lever=lp, wires=(wem_new, wem_peg), pulses=pulses, over=over, fill=fill, red=red, spots=spots,
                diffuser=diffuser, haze=haze, haze_vol=haze_vol)


def set_state(SR, t, racks, flags, lever=0.0, peg="off", stop_away=0.0, pulses=0.0, mood="night", wires=(0.4, 0.4),
              flag_lever=0.0, terminal=(0.0, 0.0)):
    """racks: 8 colour names; flags: 8 values 0..1 (the FLAG lamp lit yes);
    lever: Power Peg's lever, 0 off, 1 on; peg: its lamp colour name;
    stop_away 0..1 carries the STOP block off; pulses 0..1 how hard rack 8
    fires orders down the cable; mood: 'dust', 'night', 'crisis', 'empty';
    flag_lever 0..1 throws the panel's FLAG lever; terminal (on, strike)."""
    for i, r in enumerate(SR["racks"]):
        col = rgb(COLORS[racks[i]])
        r["status"].inputs["Color"].default_value = col
        r["status"].inputs["Strength"].default_value = 1.0 if racks[i] == "off" else 6.0
        for u, em in enumerate(r["leds"]):
            blink = 0.5 + 0.5 * math.sin(t * (7 + u) + i * 1.7 + u)
            em.inputs["Color"].default_value = col
            em.inputs["Strength"].default_value = (0.3 if racks[i] == "off" else 1.0 + 3.0 * blink * (2.0 if racks[i] == "peg" else 1.0))
        r["flag"].inputs["Color"].default_value = rgb("#FFD24A") if flags[i] > 0.5 else rgb(COLORS["off"])
        r["flag"].inputs["Strength"].default_value = 1.0 + 9.0 * flags[i]
        r["lamp"].data.color = col[:3]
        r["lamp"].data.energy = 0.0 if racks[i] == "off" else (2.5 if racks[i] != "peg" else 6.0)
    SR["peg_lamp"].inputs["Color"].default_value = rgb(COLORS[peg])
    SR["peg_lamp"].inputs["Strength"].default_value = 0.5 if peg == "off" else 10.0
    SR["lever"].rotation_euler = (math.radians(-60 + 60 * lever), 0, 0)
    k = max(0.0, min(1.0, stop_away))
    SR["stop"].location = SR["stop_home"] + Vector((0.5 * k, -0.6 * k * k, 0.6 * math.sin(math.pi * min(k, 0.5) * 2) * 0.3 + 0.9 * k))
    for o in SR["stop"].children:
        o.hide_render = k >= 0.999
    SR["stop"].hide_render = k >= 0.999
    tem, t1, t2, strike = SR["terminal"]
    tem.inputs["Strength"].default_value = 0.2 + 1.8 * terminal[0]
    t1.hide_render = t2.hide_render = terminal[0] < 0.5
    strike.hide_render = terminal[1] < 0.5 or terminal[0] < 0.5
    SR["flag_lever"].rotation_euler = (math.radians(-35 + 70 * flag_lever), 0, 0)
    SR["wires"][0].inputs["Strength"].default_value = wires[0] * 8.0
    SR["wires"][1].inputs["Strength"].default_value = wires[1] * 8.0
    x8 = RACK_X[7]
    for j, o in enumerate(SR["pulses"]):
        ph = (t * 2.2 + j / len(SR["pulses"])) % 1.0
        o.location = (x8 + ph * (ORIGIN.x + 2.55 - x8), RACK_Y - 0.05, 1.075)
        o.hide_render = pulses < 0.05 or (j / len(SR["pulses"])) > pulses
    moods = {
        "dust": (25, 18, 0, (0.85, 0.82, 0.75)),
        "night": (14, 10, 0, (0.45, 0.58, 1.0)),
        "crisis": (18, 12, 55, (0.75, 0.82, 1.0)),
        "empty": (10, 8, 0, (0.7, 0.72, 0.78)),
    }
    o_e, f_e, r_e, col = moods[mood]
    SR["over"].data.energy, SR["over"].data.color = o_e * 3, col
    SR["fill"].data.energy, SR["fill"].data.color = f_e * 3, col
    SR["red"].data.energy = r_e * (0.85 + 0.15 * math.sin(t * 8))
    for o in SR["spots"]:
        o.data.energy = o_e * 0.45
        o.data.color = col
    SR["diffuser"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1.5 + o_e * 0.15
