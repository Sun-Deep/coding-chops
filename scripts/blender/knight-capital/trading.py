"""VR93's trading floor, 1 August 2012, built for a cast about 0.6 m tall.

Rebuilt 16 Dec 2026 after the first cut's floor read as flat black slabs:
trading benches with two tiers of screens, turrets, keyboards, mugs, paper
and chairs; a ceiling grid with light panels; columns; floor-to-ceiling
glass; carpet, laminate and wood with texture in them; haze the sun cuts
shafts through; and the real Lower Manhattan skyline ().

Knight Capital's offices were in Jersey City (SEC order ¶11), across the
Hudson from Lower Manhattan, so the window looks east over the river at the
Financial District with the morning sun behind it: the skyline is a backlit
silhouette in haze.

- Pip's desk in front, his three monitors facing him (the camera sees their
  backs and the red light they throw on his face);
- rows of desks behind him with monitors facing the room, candlestick charts;
- a wall of big chart screens over the window, and a stock-ticker band;
- the window wall, the river and the skyline.

The charts and the ticker are textures and text that the film scrolls each
frame (`set_market(t, red)`): `red` 0 is a calm green-and-red market, 1 is
everything falling.
"""
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
from kit import area, box, material, point, rgb  # noqa: E402

PIP_SPOT = Vector((0.0, 0.0, 0.0))
MOCHI_SPOT = Vector((0.95, 0.10, 0.0))
WINDOW_Y = 2.6
DESK_H = 0.30

TICKERS = ["AAPL", "MSFT", "GE", "XOM", "BAC", "C", "F", "T", "IBM", "JPM", "WFC", "KO", "PFE", "INTC", "CSCO",
           "ORCL", "GS", "MS", "HPQ", "DIS", "VZ", "WMT", "MRK", "CVX", "PG", "JNJ", "AMZN", "NFLX", "RIM", "NOK"]


def emissive_image(name, img, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    out = n.new("ShaderNodeOutputMaterial")
    em = n.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = strength
    tex = n.new("ShaderNodeTexImage")
    tex.image = img
    tex.extension = "REPEAT"
    tc = n.new("ShaderNodeTexCoord")
    mp = n.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value[0] = 0.55
    l.new(tc.outputs["UV"], mp.inputs["Vector"])
    l.new(mp.outputs["Vector"], tex.inputs["Vector"])
    l.new(tex.outputs["Color"], em.inputs["Color"])
    l.new(em.outputs[0], out.inputs["Surface"])
    m["tex"] = tex.name
    return m, mp, em


def chart_image(name, seed, w=1536, h=512, trend=-1.0):
    """A candlestick chart drawn with numpy: navy ground, faint grid, candles
    on a falling random walk, and a thin price line. Repeats along x."""
    rng = np.random.default_rng(seed)
    px = np.zeros((h, w, 4), dtype=np.float32)
    px[..., :3] = np.array(rgb("#0A0F1C")[:3])
    px[..., 3] = 1
    grid = np.array(rgb("#1A2338")[:3])
    for y in range(0, h, 64):
        px[y:y + 2, :, :3] = grid
    for x in range(0, w, 128):
        px[:, x:x + 2, :3] = grid
    n = w // 24
    steps = rng.normal(trend * 0.4, 1.6, n)
    walk = np.cumsum(steps)
    # Make it repeat: subtract the drift so the ends meet, then add a saw.
    if trend >= 0:
        # Calm: make it repeat by taking the drift out, so the ends meet.
        walk = walk - np.linspace(0, walk[-1], n)
    else:
        # Falling: a steady slide with a few sharp drops, never repeating
        # within a shot (the film keeps each scroll under one width).
        walk = walk + np.linspace(0, -n * 0.35, n)
        for d in rng.choice(n, 4, replace=False):
            walk[d:] -= rng.uniform(4, 9)
    walk = (walk - walk.min()) / max(1e-6, np.ptp(walk))
    red, green = np.array(rgb("#E5484D")[:3]), np.array(rgb("#30A46C")[:3])
    for i in range(n):
        x0 = i * 24 + 4
        o = walk[i - 1] if i else walk[-1]
        c = walk[i]
        hi, lo = max(o, c) + rng.uniform(0.01, 0.05), min(o, c) - rng.uniform(0.01, 0.05)
        col = red if c < o else green
        ys = lambda v: int(h * 0.12 + (1 - v) * h * 0.76)
        px[ys(hi):ys(lo), x0 + 7:x0 + 9, :3] = col
        a, b = sorted((ys(o), ys(c)))
        px[a:max(a + 3, b), x0:x0 + 16, :3] = col
    img = bpy.data.images.new(name, w, h, alpha=False, float_buffer=True)
    img.pixels.foreach_set(px[::-1].ravel())
    img.pack()
    return img


def monitor(name, loc, yaw, size, mat_screen, frame_mat, parent=None, stand=True):
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location, root.rotation_euler = loc, (0, 0, yaw)
    w, h = size
    box(f"{name} bezel", (0, 0.012, 0), (w + 0.02, 0.02, h + 0.02), frame_mat, 0.004, parent=root)
    bpy.ops.mesh.primitive_plane_add(size=1)
    scr = bpy.context.object
    scr.name = f"{name} screen"
    scr.scale = (w, h, 1)
    scr.rotation_euler = (math.pi / 2, 0, 0)
    scr.location = (0, 0.0, 0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    scr.data.materials.append(mat_screen)
    scr.parent = root
    if stand:
        box(f"{name} stand", (0, 0.03, -h / 2 - 0.03), (0.02, 0.02, 0.06), frame_mat, 0.003, parent=root)
    return root, scr


def _textured(name, base, rough, kind, scale, contrast=0.12, metal=0.0, bump=0.0):
    """A material with a little life in it: carpet tiles, wood grain, or a
    soft noise, so no surface is one flat colour."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    p = n["Principled BSDF"]
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    tc = n.new("ShaderNodeTexCoord")
    if kind == "carpet":
        tex = n.new("ShaderNodeTexBrick")
        tex.offset = 0.5
        tex.inputs["Scale"].default_value = scale
        tex.inputs["Mortar Size"].default_value = 0.004
        tex.inputs["Brick Width"].default_value = 1.0
        tex.inputs["Row Height"].default_value = 1.0
        tex.inputs["Color1"].default_value = rgb(base)
        c2 = [min(1.0, v * (1 + contrast * 2)) for v in rgb(base)[:3]]
        tex.inputs["Color2"].default_value = (*c2, 1)
        tex.inputs["Mortar"].default_value = rgb(base)
        l.new(tc.outputs["Object"], tex.inputs["Vector"])
        fib = n.new("ShaderNodeTexNoise")
        fib.inputs["Scale"].default_value = 260.0
        fib.inputs["Detail"].default_value = 6.0
        l.new(tc.outputs["Object"], fib.inputs["Vector"])
        mix = n.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "OVERLAY"
        mix.inputs["Factor"].default_value = 0.35
        l.new(tex.outputs["Color"], mix.inputs[6])
        l.new(fib.outputs["Color"], mix.inputs[7])
        l.new(mix.outputs[2], p.inputs["Base Color"])
        bmp = n.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = 0.25
        bmp.inputs["Distance"].default_value = 0.002
        l.new(fib.outputs["Fac"], bmp.inputs["Height"])
        l.new(bmp.outputs["Normal"], p.inputs["Normal"])
        return m
    if kind == "wood":
        tex = n.new("ShaderNodeTexWave")
        tex.inputs["Scale"].default_value = scale
        tex.inputs["Distortion"].default_value = 8.0
        tex.inputs["Detail"].default_value = 3.0
        mp = n.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (1.0, 12.0, 1.0)
        l.new(tc.outputs["Object"], mp.inputs["Vector"])
        l.new(mp.outputs["Vector"], tex.inputs["Vector"])
        ramp = n.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color = rgb(base)
        c2 = [min(1.0, v * (1 + contrast * 3)) for v in rgb(base)[:3]]
        ramp.color_ramp.elements[1].color = (*c2, 1)
        l.new(tex.outputs["Fac"], ramp.inputs["Fac"])
        l.new(ramp.outputs["Color"], p.inputs["Base Color"])
        if "Coat Weight" in p.inputs:
            p.inputs["Coat Weight"].default_value = 0.4
            p.inputs["Coat Roughness"].default_value = 0.15
        return m
    tex = n.new("ShaderNodeTexNoise")
    tex.inputs["Scale"].default_value = scale
    tex.inputs["Detail"].default_value = 4.0
    l.new(tc.outputs["Object"], tex.inputs["Vector"])
    ramp = n.new("ShaderNodeValToRGB")
    c1 = [v * (1 - contrast) for v in rgb(base)[:3]]
    c2 = [min(1.0, v * (1 + contrast)) for v in rgb(base)[:3]]
    ramp.color_ramp.elements[0].color = (*c1, 1)
    ramp.color_ramp.elements[1].color = (*c2, 1)
    l.new(tex.outputs["Fac"], ramp.inputs["Fac"])
    l.new(ramp.outputs["Color"], p.inputs["Base Color"])
    if bump:
        bmp = n.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = bump
        l.new(tex.outputs["Fac"], bmp.inputs["Height"])
        l.new(bmp.outputs["Normal"], p.inputs["Normal"])
    return m


def _cyl(name, loc, r, depth, mat, rot=(0, 0, 0), parent=None, verts=20):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.data.materials.append(mat)
    for p in o.data.polygons:
        p.use_smooth = True
    if parent:
        o.parent = parent
    return o


def _kit_collection(name):
    coll = bpy.data.collections.new(name)
    return coll


def _move_into(coll, objs):
    for o in objs:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        coll.objects.link(o)


def _instance(coll, loc, yaw=0.0, name=None):
    o = bpy.data.objects.new(name or coll.name, None)
    o.instance_type = "COLLECTION"
    o.instance_collection = coll
    o.location = loc
    o.rotation_euler = (0, 0, yaw)
    bpy.context.collection.objects.link(o)
    return o


def build():
    rng = random.Random(93)
    mono = bpy.data.fonts.load("/System/Library/Fonts/Menlo.ttc")
    M = {}
    M["carpet"] = _textured("carpet", "#262A33", 0.95, "carpet", 1.6, 0.10)
    M["wood"] = _textured("desk wood", "#3B2A1E", 0.35, "wood", 3.0, 0.25)
    M["laminate"] = _textured("desk laminate", "#16181D", 0.38, "noise", 40.0, 0.18)
    M["metal"] = material("brushed metal", "#8D939B", 0.32, 0.9)
    M["dark metal"] = material("dark metal", "#2A2D33", 0.4, 0.7)
    M["plastic"] = _textured("monitor plastic", "#121418", 0.45, "noise", 120.0, 0.15)
    M["key"] = material("keys", "#1A1C20", 0.6)
    M["mesh"] = _textured("chair mesh", "#15171B", 0.8, "noise", 300.0, 0.3, bump=0.3)
    M["paper"] = material("paper", "#E9E6DD", 0.85)
    M["ceramic"] = material("mug", "#E8E4DA", 0.25)
    M["mug red"] = material("mug red", "#8E2A26", 0.3)
    M["led green"] = material("phone led", "#5BFF9A", 0.5, emit=6.0)
    M["led amber"] = material("phone amber", "#FFB547", 0.5, emit=5.0)
    M["ceiling"] = _textured("ceiling tile", "#9EA3AA", 0.9, "noise", 30.0, 0.06)
    M["grid"] = material("ceiling grid", "#5B6068", 0.5, 0.4)
    M["panel light"] = material("panel light", "#F3F6FB", 0.4, emit=4.0)
    M["column"] = _textured("column", "#30343B", 0.55, "noise", 8.0, 0.08)
    M["wall"] = _textured("wall", "#23262D", 0.8, "noise", 6.0, 0.08)
    room = []

    # The room ---------------------------------------------------------------
    box("floor", (0, 0.0, -0.01), (16, 12, 0.02), M["carpet"], 0)
    box("ceiling", (0, 0.0, 2.92), (16, 12, 0.04), M["ceiling"], 0)
    # A ceiling grid with square light panels, the way trading floors are lit.
    for gx in np.arange(-7.5, 7.51, 0.6):
        box("grid x", (float(gx), 0.0, 2.895), (0.02, 12, 0.012), M["grid"], 0)
    for gy in np.arange(-5.5, 2.61, 0.6):
        box("grid y", (0.0, float(gy), 2.895), (16, 0.02, 0.012), M["grid"], 0)
    for gx in np.arange(-6.3, 6.31, 1.8):
        for gy in (-3.3, -1.5, 0.3, 2.1):
            box("ceiling panel", (float(gx), gy, 2.893), (0.56, 0.56, 0.01), M["panel light"], 0)
    box("back wall", (0, -5.8, 1.45), (16, 0.06, 2.9), M["wall"], 0)
    for x in (-7.9, 7.9):
        box("side wall", (x, -1.6, 1.45), (0.06, 8.4, 2.9), M["wall"], 0)
    # Columns clad in dark panels, each with a screen wrapped near the top.
    for cx in (-3.75, 3.75):
        _cyl("column", (cx, 2.05, 1.45), 0.22, 2.9, M["column"], verts=32)
        _cyl("column ring", (cx, 2.05, 0.02), 0.25, 0.04, M["dark metal"], verts=32)

    # Monitors ----------------------------------------------------------------
    imgs = [chart_image(f"chart {k}", 10 + k) for k in range(6)]
    calm = [chart_image(f"calm {k}", 40 + k, trend=0.0) for k in range(6)]
    screens = []

    def screen_mat(k, strength=2.2):
        m, mp, em = emissive_image(f"screen {k}", imgs[k % len(imgs)], strength)
        tex = m.node_tree.nodes[m["tex"]]
        screens.append((mp, em, rng.uniform(0.6, 1.4), rng.uniform(0.0, 0.15), tex, imgs[k % 6], calm[k % 6]))
        return m

    def screen(name, loc, yaw, size, mat, parent=None, stand=True, arm=False):
        """A thin-bezel flat panel: the glass, a slim frame, a rounded back
        with its mount, and a neck and foot (or an arm clamp)."""
        root = bpy.data.objects.new(name, None)
        bpy.context.collection.objects.link(root)
        root.location, root.rotation_euler = loc, (0, 0, yaw)
        if parent:
            root.parent = parent
        w, h = size
        made = [root]
        made.append(box(f"{name} frame", (0, 0.009, 0), (w + 0.012, 0.012, h + 0.012), M["plastic"], 0.003, parent=root))
        made.append(box(f"{name} back", (0, 0.020, 0.005), (w * 0.82, 0.018, h * 0.78), M["plastic"], 0.008, parent=root))
        made.append(box(f"{name} mount", (0, 0.034, 0), (0.05, 0.012, 0.05), M["dark metal"], 0.003, parent=root))
        bpy.ops.mesh.primitive_plane_add(size=1)
        scr = bpy.context.object
        scr.name = f"{name} screen"
        scr.scale = (w, h, 1)
        scr.rotation_euler = (math.pi / 2, 0, 0)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        scr.location = (0, -0.001, 0)
        scr.data.materials.append(mat)
        scr.parent = root
        made.append(scr)
        if stand:
            made.append(box(f"{name} neck", (0, 0.04, -h / 2 - 0.035), (0.022, 0.014, 0.07), M["metal"], 0.004, parent=root))
            made.append(box(f"{name} foot", (0, 0.03, -h / 2 - 0.07), (0.09, 0.07, 0.006), M["metal"], 0.003, parent=root))
        if arm:
            made.append(box(f"{name} arm", (0, 0.07, 0), (0.016, 0.07, 0.016), M["metal"], 0.004, parent=root))
        return root, scr, made

    # The props on a desk: keyboard, mouse, a trader's phone turret, a mug,
    # some paper. Placed in the desk's own frame, facing its trader.
    def props(parent, top, flip, seed, made):
        r = random.Random(seed)
        s = -1 if flip else 1
        made.append(box("keyboard", (0, s * 0.07, top + 0.006), (0.17, 0.055, 0.008), M["key"], 0.003, parent=parent))
        made.append(box("mouse", (0.13, s * 0.07, top + 0.007), (0.022, 0.034, 0.012), M["key"], 0.005, parent=parent))
        tx = r.choice((-0.31, 0.31))
        turret = box("turret", (tx, s * 0.05, top + 0.022), (0.11, 0.08, 0.04), M["plastic"], 0.006, parent=parent)
        turret.rotation_euler = (math.radians(-20 * s), 0, 0)
        made.append(turret)
        for b in range(6):
            mat = M["led green"] if r.random() < 0.6 else M["led amber"]
            made.append(box("turret key", (tx - 0.04 + 0.016 * b, s * 0.03, top + 0.044), (0.010, 0.010, 0.003), mat, 0, parent=parent))
        if r.random() < 0.7:
            mx = r.uniform(-0.38, 0.38)
            made.append(_cyl("mug", (mx, s * 0.12, top + 0.022), 0.016, 0.04, r.choice((M["ceramic"], M["mug red"])), parent=parent, verts=16))
        for k in range(r.randint(1, 3)):
            sheet = box("paper", (r.uniform(-0.35, 0.35), s * r.uniform(0.04, 0.13), top + 0.001 + 0.0006 * k),
                        (0.07, 0.10, 0.0008), M["paper"], 0, parent=parent)
            sheet.rotation_euler = (0, 0, r.uniform(-0.5, 0.5))
            made.append(sheet)

    def chair(parent, x, y, yaw, made):
        c = bpy.data.objects.new("chair", None)
        bpy.context.collection.objects.link(c)
        c.parent, c.location, c.rotation_euler = parent, (x, y, 0), (0, 0, yaw)
        made.append(c)
        made.append(box("chair seat", (0, 0, 0.17), (0.17, 0.16, 0.03), M["mesh"], 0.012, parent=c))
        made.append(box("chair back", (0, 0.09, 0.30), (0.16, 0.025, 0.22), M["mesh"], 0.02, parent=c))
        made.append(box("chair spine", (0, 0.085, 0.19), (0.03, 0.015, 0.06), M["dark metal"], 0.004, parent=c))
        made.append(_cyl("chair post", (0, 0, 0.09), 0.012, 0.15, M["metal"], parent=c, verts=12))
        for k in range(5):
            a = k * 2 * math.pi / 5
            leg = box("chair leg", (0.05 * math.cos(a), 0.05 * math.sin(a), 0.02), (0.10, 0.014, 0.012), M["dark metal"], 0.004, parent=c)
            leg.rotation_euler = (0, 0, a)
            made.append(leg)

    # A trading bench position: wood-edged desktop, pedestal, two tiers of
    # screens on a pole (three below, two above), props and a chair.
    def position(x, y, facing_camera, k0, h=DESK_H, tiers=2, with_chair=True, seed=0):
        made = []
        root = bpy.data.objects.new(f"position {x:.1f} {y:.1f}", None)
        bpy.context.collection.objects.link(root)
        root.location = (x, y, 0)
        made.append(root)
        made.append(box("desk top", (0, 0, h), (0.98, 0.36, 0.022), M["laminate"], 0.004, parent=root))
        made.append(box("desk edge", (0, -0.18 if facing_camera else 0.18, h), (0.98, 0.012, 0.024), M["wood"], 0.003, parent=root))
        made.append(box("pedestal", (0.36, 0.02, h / 2), (0.16, 0.30, h - 0.02), M["laminate"], 0.004, parent=root))
        made.append(box("modesty", (0, 0.16 if facing_camera else -0.16, h * 0.55), (0.96, 0.012, h * 0.7), M["laminate"], 0.003, parent=root))
        made.append(box("leg", (-0.47, 0, h / 2), (0.025, 0.32, h), M["dark metal"], 0.003, parent=root))
        yaw = 0 if facing_camera else math.pi
        dy = -0.06 if facing_camera else 0.08
        z1 = h + (0.11 if tiers == 1 else 0.115)
        for j, dx in enumerate((-0.27, 0.0, 0.27)):
            turn = (-0.22 if dx < 0 else 0.22 if dx > 0 else 0) * (1 if facing_camera else -1)
            _, _, m_ = screen(f"monitor {x:.1f} {y:.1f} {j}", (dx, dy, z1), yaw + turn, (0.265, 0.15), screen_mat(k0 + j), root,
                              stand=tiers == 1, arm=tiers == 2)
            made += m_
        if tiers == 2:
            made.append(_cyl("pole", (0, dy + (0.08 if facing_camera else -0.08), h + 0.18), 0.008, 0.36, M["metal"], parent=root, verts=12))
            for j, dx in enumerate((-0.14, 0.14)):
                turn = (-0.12 if dx < 0 else 0.12) * (1 if facing_camera else -1)
                _, _, m_ = screen(f"upper {x:.1f} {y:.1f} {j}", (dx, dy + (0.01 if facing_camera else -0.01), z1 + 0.165), yaw + turn,
                                  (0.265, 0.15), screen_mat(k0 + 3 + j), root, stand=False, arm=True)
                made += m_
        props(root, h + 0.011, not facing_camera, seed, made)
        if with_chair:
            chair(root, rng.uniform(-0.15, 0.15), 0.36 if facing_camera else -0.36, (0 if facing_camera else math.pi) + rng.uniform(-0.5, 0.5), made)
        return root, made

    # Pip's and Mochi's own desks: low, between them and the camera, screens
    # toward them (the camera sees the backs and the red light on their faces).
    for spot, k0 in ((PIP_SPOT, 0), (MOCHI_SPOT, 3)):
        root, _ = position(spot.x, spot.y - 0.34, False, k0, h=0.13, tiers=1, with_chair=False, seed=int(k0 + 5))
    # Mochi's inbox, on her centre monitor (it faces her, along +Y). Lines
    # sit a hair in front of the glass, on her side.
    inbox = []
    ibg = material("inbox bg", "#F2F3F5", 0.6, emit=1.6)
    ink = material("inbox ink", "#1B1D22", 0.6)
    hot = material("inbox hot", "#D93A32", 0.6)
    mx, my, mz = MOCHI_SPOT.x, MOCHI_SPOT.y - 0.34 + 0.08 + 0.003, 0.13 + 0.11
    box("inbox page", (mx, my + 0.002, mz), (0.24, 0.002, 0.145), ibg, 0)
    rot = (math.pi / 2, 0, math.pi)

    def _t(name, body, x, z, size, mat, align="LEFT"):
        c = bpy.data.curves.new(name, "FONT")
        c.body, c.font, c.size, c.align_x, c.align_y = body, mono, size, align, "CENTER"
        c.materials.append(mat)
        o = bpy.data.objects.new(name, c)
        bpy.context.collection.objects.link(o)
        o.location, o.rotation_euler = (mx + x, my + 0.004, mz + z), rot
        return o

    head = _t("inbox head", "Inbox", 0.10, 0.058, 0.016, ink)
    count = _t("inbox count", "0", -0.10, 0.058, 0.016, hot, "RIGHT")
    for k in range(6):
        inbox.append(_t(f"inbox row {k}", "SMARS  Power Peg disabled", 0.11, 0.032 - k * 0.019, 0.0115, ink))

    # The benches behind, screens toward the room: three rows, longer than
    # the frame, each position a little different.
    rows = []
    for row, y in enumerate((0.78, 1.42, 2.02)):
        off = 0.5 if row % 2 else 0.0
        for i, x in enumerate(np.arange(-6.5, 6.51, 1.0)):
            x = float(x) + off
            if abs(x) > 7.2 or (row == 2 and abs(abs(x) - 3.75) < 0.75):
                continue
            root, made = position(x, y, True, (row * 5 + i) % 6, tiers=2, seed=row * 31 + i,
                                  with_chair=rng.random() < 0.75)
            rows.append((x, y))

    # The big screens over the window, and the ticker band.
    wall_mats = []
    for k, x in enumerate((-2.25, -0.75, 0.75, 2.25)):
        screen(f"wall screen {k}", (x, WINDOW_Y - 0.12, 2.15), 0, (1.36, 0.76), screen_mat(k, 3.0), stand=False)
        wall_mats.append(k)
    box("ticker housing", (0, WINDOW_Y - 0.12, 1.62), (16, 0.06, 0.15), M["plastic"], 0.004)
    red = material("ticker red", "#FF4D4F", 0.5, emit=6.0)
    green = material("ticker green", "#3DDC84", 0.5, emit=6.0)
    white = material("ticker white", "#F2F4F8", 0.5, emit=5.0)
    parts, colours = [], []
    for k in range(90):
        sym = TICKERS[k % len(TICKERS)]
        up = rng.random() < 0.18
        piece = f"{sym} {'▲' if up else '▼'}    "
        parts.append(piece)
        colours += [2] * (len(sym) + 1) + [1 if up else 0] * 1 + [2] * 4
    body = "".join(parts)
    cu = bpy.data.curves.new("ticker", "FONT")
    cu.body, cu.font, cu.size = body, mono, 0.09
    cu.align_y = "CENTER"
    for m in (red, green, white):
        cu.materials.append(m)
    for i, ch in enumerate(cu.body_format):
        ch.material_index = colours[i] if i < len(colours) else 2
    ticker = bpy.data.objects.new("ticker", cu)
    bpy.context.collection.objects.link(ticker)
    ticker.location = (-8.0, WINDOW_Y - 0.16, 1.62)
    ticker.rotation_euler = (math.pi / 2, 0, 0)

    # The window wall: floor-to-ceiling glass, slim mullions, a deep sill.
    glass = bpy.data.materials.new("window glass")
    glass.use_nodes = True
    g = glass.node_tree.nodes["Principled BSDF"]
    g.inputs["Base Color"].default_value = rgb("#DDE6EE")
    g.inputs["Roughness"].default_value = 0.0
    g.inputs["Transmission Weight"].default_value = 1.0
    g.inputs["Alpha"].default_value = 0.06
    glass.surface_render_method = "BLENDED"
    win = box("window", (0, WINDOW_Y, 1.0), (16, 0.01, 2.0), glass, 0)
    win.visible_shadow = False
    frame = material("mullion", "#2E3239", 0.35, 0.7)
    for x in np.arange(-7.5, 7.51, 0.75):
        box("mullion", (float(x), WINDOW_Y, 1.0), (0.03, 0.06, 2.0), frame, 0)
    box("transom", (0, WINDOW_Y, 0.04), (16, 0.08, 0.08), frame, 0)
    box("sill", (0, WINDOW_Y - 0.06, 0.06), (16, 0.14, 0.03), M["wood"], 0.004)
    box("wall above", (0, WINDOW_Y + 0.02, 2.47), (16, 0.05, 0.94), M["wall"], 0)

    # Outside: Lower Manhattan across the Hudson, a morning sky behind it.
    world = bpy.context.scene.world.node_tree.nodes["Background"]
    world.inputs["Color"].default_value = rgb("#C9D3DC")
    world.inputs["Strength"].default_value = 0.6
    sky = bpy.data.materials.new("haze")
    sky.use_nodes = True
    n, l = sky.node_tree.nodes, sky.node_tree.links
    n.clear()
    o = n.new("ShaderNodeOutputMaterial")
    em = n.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 2.0
    tc = n.new("ShaderNodeTexCoord")
    sep = n.new("ShaderNodeSeparateXYZ")
    rmp = n.new("ShaderNodeValToRGB")
    mr = n.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.0, 0.5
    r = rmp.color_ramp
    r.elements[0].color, r.elements[1].color = rgb("#FFB066"), rgb("#9DAEC4")
    r.elements.new(0.12).color = rgb("#FAD2A0")
    r.elements.new(0.34).color = rgb("#E6D3C0")
    l.new(tc.outputs["Generated"], sep.inputs[0])
    l.new(sep.outputs["Z"], mr.inputs["Value"])
    l.new(mr.outputs[0], rmp.inputs["Fac"])
    # The sun is above and left of the window, out of frame; the sky glows
    # toward it.
    d = n.new("ShaderNodeVectorMath")
    d.operation = "DISTANCE"
    d.inputs[1].default_value = (0.40, 0.5, 0.24)
    l.new(tc.outputs["Generated"], d.inputs[0])
    fall = n.new("ShaderNodeMapRange")
    fall.inputs["From Min"].default_value, fall.inputs["From Max"].default_value = 0.0, 0.3
    fall.inputs["To Min"].default_value, fall.inputs["To Max"].default_value = 1.0, 0.0
    l.new(d.outputs["Value"], fall.inputs["Value"])
    sq = n.new("ShaderNodeMath")
    sq.operation = "POWER"
    sq.inputs[1].default_value = 2.0
    l.new(fall.outputs[0], sq.inputs[0])
    warm = n.new("ShaderNodeMix")
    warm.data_type = "RGBA"
    warm.blend_type = "ADD"
    l.new(sq.outputs[0], warm.inputs["Factor"])
    l.new(rmp.outputs["Color"], warm.inputs[6])
    warm.inputs[7].default_value = (1.6, 1.0, 0.55, 1.0)
    l.new(warm.outputs[2], em.inputs["Color"])
    l.new(em.outputs[0], o.inputs["Surface"])
    skyo = box("sky", (0, 1400, 300), (4000, 1, 700), sky, 0)
    skyo.visible_shadow = False
    import skyline
    city = skyline.build()

    # Light: low morning sun through the window (behind the cast, cutting
    # shafts through the haze), soft light from the ceiling, a cool fill from
    # the camera side, and red from the monitors on the faces.
    s = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    bpy.context.collection.objects.link(s)
    s.data.energy, s.data.color, s.data.angle = 2.2, (1.0, 0.84, 0.64), math.radians(1.5)
    s.rotation_euler = (math.radians(68), 0, math.radians(200))
    for gx in (-3.6, 0.0, 3.6):
        area("ceiling light", (gx, -0.6, 2.86), (gx, -0.6, 0), 90, 1.8, (0.92, 0.95, 1.0))
    area("room fill", (0, -3.5, 2.0), (0, 0.6, 0.6), 160, 4.0, (0.75, 0.82, 1.0))
    # A rim from behind the pair, the window's warmth on their ears and shoulders.
    rim = area("cast rim", (0.45, 1.3, 1.1), (0.45, 0.0, 0.45), 45, 1.2, (1.0, 0.82, 0.62))
    rim.data.shape = "DISK"
    reds = []
    for k, spot in enumerate((PIP_SPOT, MOCHI_SPOT)):
        lamp = area(f"monitor glow {k}", spot + Vector((0, -0.17, 0.28)), spot + Vector((0, 0, 0.48)), 30, 0.45, (1.0, 0.22, 0.18))
        lamp.data.shape = "RECTANGLE"
        lamp.data.size, lamp.data.size_y = 0.8, 0.18
        reds.append(lamp)
    import look
    haze, haze_vol = look.haze("floor haze", (0, -1.4, 1.45), (16, 8.4, 2.9), 0.012, (0.95, 0.9, 0.85), 0.7)
    # Only the sun draws shafts in the haze; the room's own lights stay out of it.
    for lamp in bpy.data.lights:
        if lamp.name != "sun" and hasattr(lamp, "volume_factor"):
            lamp.volume_factor = 0.0
    return dict(screens=screens, ticker=ticker, reds=reds, wall=wall_mats, inbox=inbox, inbox_count=count,
                inbox_page=bpy.data.objects["inbox page"], inbox_head=head, rows=rows, haze=haze, haze_vol=haze_vol, rim=rim)


def set_market(SET, t, red=1.0, falling=True, frozen=None, emails=None):
    """Scroll every chart and the ticker; red 0..1 pushes the glow on the
    faces; falling picks the crash charts over the calm ones; frozen stops the
    scroll at that time; emails (count) shows Mochi's inbox, None hides it."""
    tt = t if frozen is None else frozen
    for mp, em, speed, phase, tex, crash, calm in SET["screens"]:
        tex.image = crash if falling else calm
        mp.inputs["Location"].default_value[0] = phase + tt * 0.06 * speed
    show = emails is not None
    for o in SET["inbox"] + [SET["inbox_count"], SET["inbox_page"], SET["inbox_head"]]:
        o.hide_render = not show
    if show:
        SET["inbox_count"].data.body = f"{int(emails)} new"
        for k, o in enumerate(SET["inbox"]):
            o.hide_render = k >= min(6, int(emails))
    SET["ticker"].location.x = -8.0 - (tt * 0.55) % 6.0
    for k, lamp in enumerate(SET["reds"]):
        flicker = 0.85 + 0.15 * math.sin(t * 9.0 + k) * math.sin(t * 3.3 + 2 * k)
        lamp.data.energy = 4 + 26 * red * flicker
