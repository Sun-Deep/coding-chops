"""Lower Manhattan as Knight's window saw it on 1 August 2012.

Knight Capital's floor was at 545 Washington Boulevard, Jersey City (SEC
order ¶11). The set's +y points from there toward the World Trade Center,
so the window frames the Financial District across the Hudson.

Footprints and heights come from the OpenStreetMap extract in
third_party/osm-nyc (© OpenStreetMap contributors, ODbL). The extract holds
plain building ways, so a few towers mapped as relations or parts are added
by hand, and towers finished after 2012 are left out. One World Trade
Center stands at its August 2012 height, no spire, with a crane on top.

Scale: 0.35 set units to the metre, like the cast. The city is drawn closer
than it is (`PULL` set units), the way a long lens stacks a skyline.
"""
import json
import math
import os
import re

import bpy
import numpy as np
from mathutils import Vector

from kit import box, rgb

HERE = os.path.dirname(__file__)
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
OSM = os.path.join(ROOT, "third_party/osm-nyc/buildings.json")
CACHE = os.path.join(ROOT, "out/vr93/skyline.json")

VIEW = (40.7262, -74.0346)       # 545 Washington Blvd
WTC = (40.7130, -74.0132)
SCALE = 0.35
PULL = 560.0
BOX = (40.6985, 40.7230, -74.0215, -73.9990)

# Built after 1 August 2012 (or not yet topped out), from the extract's names
# and dates; unnamed towers over 180 m with no date are newer too.
LATE = ("2 World Trade Center", "3 World Trade Center", "Four Seasons", "Jenga", "Link Apartments", "19 Dutch",
        "25 Park Row", "161 Maiden Lane")
# Crowns of the towers people know: height of the crown (m) and its shape.
CROWNS = {"40 Wall Street": (60, "pyramid"), "70 Pine Street": (55, "spire"), "Woolworth Building": (55, "gothic")}
# Towers the extract misses (relations or parts): name, lat, lon, height m, width m, depth m.
EXTRA = [
    ("40 Wall Street", 40.7069, -74.0094, 283, 34, 34),
    ("70 Pine Street", 40.7063, -74.0077, 290, 30, 30),
    ("60 Wall Street", 40.7059, -74.0083, 227, 40, 40),
    ("Woolworth Building", 40.7124, -74.0083, 241, 26, 26),
    ("4 World Trade Center", 40.7101, -74.0118, 297, 50, 45),
    ("225 Liberty Street", 40.7124, -74.0158, 225, 50, 50),
    ("200 Liberty Street", 40.7113, -74.0156, 176, 50, 50),
    ("250 Vesey Street", 40.7145, -74.0159, 194, 50, 50),
    ("200 Vesey Street", 40.7136, -74.0150, 176, 45, 45),
    ("200 West Street", 40.7149, -74.0146, 228, 40, 70),
    ("One World Trade Center", 40.7130, -74.0132, 386, 61, 61),
]


def _metres(v):
    if not v:
        return None
    m = re.findall(r"[\d.]+", str(v))
    if not m:
        return None
    x = float(m[0])
    return x * 0.3048 if ("'" in str(v) or "ft" in str(v)) else x


def _footprints():
    if os.path.exists(CACHE):
        return json.load(open(CACHE))
    raw = json.load(open(OSM))["elements"]
    out = []
    for e in raw:
        g, t = e.get("geometry"), e.get("tags", {})
        if e.get("type") != "way" or not g or len(g) < 4:
            continue
        lat = sum(p["lat"] for p in g) / len(g)
        lon = sum(p["lon"] for p in g) / len(g)
        if not (BOX[0] < lat < BOX[1] and BOX[2] < lon < BOX[3]):
            continue
        name = t.get("name", "")
        if t.get("building") == "construction" or name == "One World Trade Center":
            continue
        if any(k in name for k in LATE):
            continue
        date = re.findall(r"\d{4}", t.get("start_date", ""))
        if date and int(date[0]) > 2012:
            continue
        h = _metres(t.get("height"))
        if h is None:
            lv = _metres(t.get("building:levels"))
            h = lv * 3.5 + 2 if lv else 14.0
        if h > 180 and not name and not date:
            continue
        out.append(dict(h=h, p=[[p["lat"], p["lon"]] for p in g]))
    os.makedirs(os.path.dirname(CACHE), exist_ok=True)
    json.dump(out, open(CACHE, "w"))
    return out


def _frame():
    lat0, lon0 = VIEW
    kx = math.cos(math.radians(lat0)) * 111320
    ky = 110574

    def en(lat, lon):
        return (lon - lon0) * kx, (lat - lat0) * ky

    e, n = en(*WTC)
    b = math.atan2(e, n)
    sb, cb = math.sin(b), math.cos(b)

    def to_set(lat, lon):
        e, n = en(lat, lon)
        x = (e * cb - n * sb) * SCALE
        y = (e * sb + n * cb) * SCALE - PULL
        return x, y

    return to_set, math.degrees(b)


def _tower_mat():
    """Curtain walls in the morning haze: dark glass panes between lighter
    spandrels and mullions (a brick texture laid on each facade), a tone per
    building, a few panes catching the sun, and the haze colour taking over
    with distance from the camera."""
    m = bpy.data.materials.new("skyline tower")
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    p = n["Principled BSDF"]
    tc = n.new("ShaderNodeTexCoord")
    sep = n.new("ShaderNodeSeparateXYZ")
    add = n.new("ShaderNodeMath")
    comb = n.new("ShaderNodeCombineXYZ")
    l.new(tc.outputs["Object"], sep.inputs[0])
    l.new(sep.outputs["X"], add.inputs[0])
    l.new(sep.outputs["Y"], add.inputs[1])
    l.new(add.outputs[0], comb.inputs["X"])
    l.new(sep.outputs["Z"], comb.inputs["Y"])
    brick = n.new("ShaderNodeTexBrick")
    brick.offset = 0.0
    brick.inputs["Scale"].default_value = 0.3
    brick.inputs["Color1"].default_value = (1, 1, 1, 1)
    brick.inputs["Color2"].default_value = (0, 0, 0, 1)
    brick.inputs["Mortar"].default_value = (0, 0, 0, 1)
    brick.inputs["Mortar Size"].default_value = 0.07
    brick.inputs["Brick Width"].default_value = 0.5
    brick.inputs["Row Height"].default_value = 0.45
    brick.inputs["Bias"].default_value = 0.0
    l.new(comb.outputs[0], brick.inputs["Vector"])
    attr = n.new("ShaderNodeAttribute")
    attr.attribute_name = "tone"
    stone = n.new("ShaderNodeValToRGB")
    r = stone.color_ramp
    r.elements[0].color = rgb("#6D7178")
    r.elements[1].color = rgb("#C9BDA8")
    r.elements.new(0.4).color = rgb("#9A9C9E")
    r.elements.new(0.7).color = rgb("#B7A68B")
    l.new(attr.outputs["Fac"], stone.inputs["Fac"])
    pane = n.new("ShaderNodeValToRGB")
    r = pane.color_ramp
    r.elements[0].color = rgb("#1C2633")
    r.elements[1].color = rgb("#3F5266")
    l.new(attr.outputs["Fac"], pane.inputs["Fac"])
    # Mortar Fac is 1 on the frames, 0 on the panes.
    face = n.new("ShaderNodeMix")
    face.data_type = "RGBA"
    l.new(brick.outputs["Fac"], face.inputs["Factor"])
    l.new(pane.outputs["Color"], face.inputs[6])
    l.new(stone.outputs["Color"], face.inputs[7])
    # A few panes catch the low sun.
    glint = n.new("ShaderNodeMath")
    glint.operation = "GREATER_THAN"
    glint.inputs[1].default_value = 0.994
    l.new(brick.outputs["Color"], glint.inputs[0])
    cam = n.new("ShaderNodeCameraData")
    fade = n.new("ShaderNodeMapRange")
    fade.inputs["From Min"].default_value = 140.0
    fade.inputs["From Max"].default_value = 760.0
    fade.inputs["To Min"].default_value = 0.08
    fade.inputs["To Max"].default_value = 0.82
    l.new(cam.outputs["View Distance"], fade.inputs["Value"])
    air = n.new("ShaderNodeMix")
    air.data_type = "RGBA"
    l.new(fade.outputs[0], air.inputs["Factor"])
    l.new(face.outputs[2], air.inputs[6])
    air.inputs[7].default_value = rgb("#E9C29A")
    l.new(air.outputs[2], p.inputs["Base Color"])
    # The haze glows: far towers lift off in warm light; glinting panes flare.
    em_amt = n.new("ShaderNodeMath")
    em_amt.operation = "MULTIPLY"
    em_amt.inputs[1].default_value = 0.35
    l.new(fade.outputs[0], em_amt.inputs[0])
    em_glint = n.new("ShaderNodeMath")
    em_glint.operation = "MULTIPLY_ADD"
    em_glint.inputs[1].default_value = 0.8
    l.new(glint.outputs[0], em_glint.inputs[0])
    l.new(em_amt.outputs[0], em_glint.inputs[2])
    emc = n.new("ShaderNodeMix")
    emc.data_type = "RGBA"
    l.new(glint.outputs[0], emc.inputs["Factor"])
    l.new(air.outputs[2], emc.inputs[6])
    emc.inputs[7].default_value = rgb("#FFD9A6")
    l.new(emc.outputs[2], p.inputs["Emission Color"])
    l.new(em_glint.outputs[0], p.inputs["Emission Strength"])
    rough = n.new("ShaderNodeMapRange")
    rough.inputs["To Min"].default_value, rough.inputs["To Max"].default_value = 0.12, 0.8
    l.new(brick.outputs["Fac"], rough.inputs["Value"])
    l.new(rough.outputs[0], p.inputs["Roughness"])
    met = n.new("ShaderNodeMapRange")
    met.inputs["To Min"].default_value, met.inputs["To Max"].default_value = 0.6, 0.0
    l.new(brick.outputs["Fac"], met.inputs["Value"])
    l.new(met.outputs[0], p.inputs["Metallic"])
    return m


def build():
    to_set, bearing = _frame()
    V, loops, starts, tones = [], [], [], []
    rng = np.random.default_rng(812)

    def add_prism(P, h):
        P = np.asarray(P, dtype=np.float64)
        if np.allclose(P[0], P[-1]):
            P = P[:-1]
        if len(P) < 3:
            return
        x, y = P[:, 0], P[:, 1]
        if np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y) < 0:
            P = P[::-1]
        n = len(P)
        o = len(V)
        base = -16.0
        for px, py in P:
            V.append((px, py, base))
        for px, py in P:
            V.append((px, py, base + h))
        tone = float(rng.random())
        starts.append(len(loops))
        loops.extend(range(o + n, o + 2 * n))
        tones.append(tone)
        for i in range(n):
            j = (i + 1) % n
            starts.append(len(loops))
            loops.extend((o + i, o + j, o + n + j, o + n + i))
            tones.append(tone)

    for f in _footprints():
        P = [to_set(lat, lon) for lat, lon in f["p"]]
        add_prism(P, max(4.0, f["h"]) * SCALE)
    b = math.radians(bearing)
    crowns = []
    for name, lat, lon, h, w, d in EXTRA:
        cx, cy = to_set(lat, lon)
        hw, hd = w * SCALE / 2, d * SCALE / 2
        if name == "One World Trade Center":
            # Square base, chamfered corners rising to a square turned 45°:
            # drawn as a stack that narrows, the way it read under construction.
            for k in range(8):
                s = 1.0 - 0.28 * k / 7
                a = math.radians(45 * k / 7)
                P = [(cx + math.cos(a + q) * hw * s * 1.41, cy + math.sin(a + q) * hw * s * 1.41)
                     for q in (math.pi / 4, 3 * math.pi / 4, 5 * math.pi / 4, 7 * math.pi / 4)]
                add_prism(P, h * SCALE * (k + 1) / 8)
            continue
        P = [(cx - hw, cy - hd), (cx + hw, cy - hd), (cx + hw, cy + hd), (cx - hw, cy + hd)]
        crown = CROWNS.get(name)
        body = h - (crown[0] if crown else 0)
        add_prism(P, body * SCALE)
        if crown:
            # Setback, then a pyramid or a spire: the tops people know.
            ch, kind = crown
            top = -16.0 + body * SCALE
            if kind == "pyramid":
                crowns.append((cx, cy, top, hw * 0.75, ch * SCALE * 0.75, 4))
                crowns.append((cx, cy, top + ch * SCALE * 0.7, 0.6, ch * SCALE * 0.3, 8))
            elif kind == "spire":
                crowns.append((cx, cy, top, hw * 0.55, ch * SCALE, 8))
            else:
                crowns.append((cx, cy, top, hw * 0.65, ch * SCALE * 0.6, 4))
                crowns.append((cx, cy, top + ch * SCALE * 0.55, 0.9, ch * SCALE * 0.45, 8))
    for k, (cx, cy, z, r, hgt, nv) in enumerate(crowns):
        P = [(cx + r * math.cos(a), cy + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, nv, endpoint=False) + math.pi / nv]
        o = len(V)
        for px, py in P:
            V.append((px, py, z))
        V.append((cx, cy, z + hgt))
        tone = 0.95
        for i in range(nv):
            j = (i + 1) % nv
            starts.append(len(loops))
            loops.extend((o + i, o + j, o + nv))
            tones.append(tone)
    me = bpy.data.meshes.new("skyline")
    me.vertices.add(len(V))
    me.vertices.foreach_set("co", np.asarray(V, dtype=np.float32).ravel())
    me.loops.add(len(loops))
    me.loops.foreach_set("vertex_index", np.asarray(loops, dtype=np.int32))
    me.polygons.add(len(starts))
    me.polygons.foreach_set("loop_start", np.asarray(starts, dtype=np.int32))
    me.update(calc_edges=True)
    at = me.attributes.new("tone", "FLOAT", "FACE")
    at.data.foreach_set("value", np.asarray(tones, dtype=np.float32))
    me.materials.append(_tower_mat())
    city = bpy.data.objects.new("skyline", me)
    bpy.context.collection.objects.link(city)
    city.visible_shadow = False

    # The crane on One World Trade Center, August 2012.
    cx, cy = to_set(*WTC)
    top = -16.0 + 386 * SCALE
    steel = bpy.data.materials.new("crane")
    steel.use_nodes = True
    steel.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = rgb("#4A4E55")
    box("crane mast", (cx, cy, top + 9), (1.2, 1.2, 18), steel, 0)
    box("crane jib", (cx + 9, cy, top + 17.5), (28, 0.8, 0.9), steel, 0)
    box("crane counter", (cx - 7, cy, top + 17), (4, 1.4, 1.6), steel, 0)

    # The Hudson, between the Jersey shore under the window and Manhattan.
    water = bpy.data.materials.new("hudson")
    water.use_nodes = True
    wn, wl = water.node_tree.nodes, water.node_tree.links
    wp = wn["Principled BSDF"]
    wp.inputs["Base Color"].default_value = rgb("#1E2A36")
    wp.inputs["Roughness"].default_value = 0.08
    wave = wn.new("ShaderNodeTexWave")
    wave.inputs["Scale"].default_value = 0.08
    wave.inputs["Distortion"].default_value = 6.0
    wave.inputs["Detail"].default_value = 4.0
    bump = wn.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.12
    wl.new(wave.outputs["Fac"], bump.inputs["Height"])
    wl.new(bump.outputs["Normal"], wp.inputs["Normal"])
    me = bpy.data.meshes.new("hudson")
    me.from_pydata([(-1600, 30, -15.8), (1600, 30, -15.8), (1600, 1390, -15.8), (-1600, 1390, -15.8)], [], [(0, 1, 2, 3)])
    me.materials.append(water)
    bpy.context.collection.objects.link(bpy.data.objects.new("hudson", me))

    return dict(city=city, bearing=bearing)
