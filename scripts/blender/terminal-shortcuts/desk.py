"""VR95's set: a developer's desk at dusk, after the creator's reference photo
(18 Dec 2026): walnut top, wooden shelves with trailing plants, framed forest
prints, string lights, a paper lamp and a window on a fir forest.

One key is 0.30 units wide, so Pip and Mochi (about 0.65 tall) stand on single
keys. The keyboard is at the origin, the monitor behind it, the wall behind
that. Nothing in the set is a volume, so everything stays sharp.
"""
import math
import os
import random

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

from kit import area, blob, box, cone, cylinder, material, point, rgb

PITCH = 0.30
WALL_Y = 4.6
MON = Vector((-0.30, 2.95, 3.02))   # the monitor's centre
MON_H = 4.42
MON_W = MON_H * 1180 / 1250
KB_TILT = math.radians(11)
RGB_STOPS = [(0.0, "#FF8A1E"), (0.28, "#FF4A3D"), (0.52, "#E637A8"), (0.76, "#7C4DFF"), (1.0, "#2E8BFF")]


# Materials --------------------------------------------------------------------------------
def nodes(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes["Principled BSDF"]


def ramp(n, stops):
    r = n.new("ShaderNodeValToRGB")
    e = r.color_ramp.elements
    e[0].position, e[0].color = stops[0][0], rgb(stops[0][1])
    e[1].position, e[1].color = stops[-1][0], rgb(stops[-1][1])
    for pos, col in stops[1:-1]:
        e.new(pos).color = rgb(col)
    return r


def emit(name, color, strength):
    m, n, l, p = nodes(name)
    p.inputs["Base Color"].default_value = rgb(color)
    p.inputs["Emission Color"].default_value = rgb(color)
    p.inputs["Emission Strength"].default_value = strength
    return m


def wood(name, dark, mid, light, rough=0.38, scale=1.0, coat=0.25):
    """Grain that runs along X: stretched noise, plus long dark figure lines."""
    m, n, l, p = nodes(name)
    tc = n.new("ShaderNodeTexCoord")
    mp = n.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.35 * scale, 5.0 * scale, 5.0 * scale)
    l.new(tc.outputs["Object"], mp.inputs["Vector"])
    fig = n.new("ShaderNodeTexNoise")
    fig.inputs["Scale"].default_value = 1.3
    fig.inputs["Detail"].default_value = 9.0
    fig.inputs["Distortion"].default_value = 1.1
    l.new(mp.outputs["Vector"], fig.inputs["Vector"])
    r = ramp(n, [(0.30, dark), (0.5, mid), (0.72, light)])
    l.new(fig.outputs["Fac"], r.inputs["Fac"])
    mp2 = n.new("ShaderNodeMapping")
    mp2.inputs["Scale"].default_value = (1.6 * scale, 60.0 * scale, 60.0 * scale)
    l.new(tc.outputs["Object"], mp2.inputs["Vector"])
    pore = n.new("ShaderNodeTexNoise")
    pore.inputs["Scale"].default_value = 2.0
    pore.inputs["Detail"].default_value = 4.0
    l.new(mp2.outputs["Vector"], pore.inputs["Vector"])
    mix = n.new("ShaderNodeMix")
    mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.4
    l.new(r.outputs["Color"], mix.inputs[6])
    l.new(pore.outputs["Color"], mix.inputs[7])
    l.new(mix.outputs[2], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = rough
    p.inputs["Coat Weight"].default_value = coat
    p.inputs["Coat Roughness"].default_value = 0.22
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.12
    bump.inputs["Distance"].default_value = 0.01
    l.new(pore.outputs["Fac"], bump.inputs["Height"])
    l.new(bump.outputs["Normal"], p.inputs["Normal"])
    return m


def plaster(name, color):
    m, n, l, p = nodes(name)
    noise = n.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 9.0
    noise.inputs["Detail"].default_value = 8.0
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.10
    bump.inputs["Distance"].default_value = 0.02
    l.new(noise.outputs["Fac"], bump.inputs["Height"])
    l.new(bump.outputs["Normal"], p.inputs["Normal"])
    p.inputs["Base Color"].default_value = rgb(color)
    p.inputs["Roughness"].default_value = 0.9
    return m


def felt(name, color):
    m, n, l, p = nodes(name)
    tc = n.new("ShaderNodeTexCoord")
    noise = n.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 55.0
    noise.inputs["Detail"].default_value = 5.0
    l.new(tc.outputs["Object"], noise.inputs["Vector"])
    c = rgb(color)
    r = n.new("ShaderNodeValToRGB")
    r.color_ramp.elements[0].color = (*[v * 0.6 for v in c[:3]], 1)
    r.color_ramp.elements[1].color = (*[min(1, v * 1.35) for v in c[:3]], 1)
    l.new(noise.outputs["Fac"], r.inputs["Fac"])
    l.new(r.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.95
    p.inputs["Sheen Weight"].default_value = 0.3
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.25
    bump.inputs["Distance"].default_value = 0.01
    l.new(noise.outputs["Fac"], bump.inputs["Height"])
    l.new(bump.outputs["Normal"], p.inputs["Normal"])
    return m


def leaf_material(name, deep, mid, pale):
    """Each leaf its own green; light comes through them a little."""
    m, n, l, p = nodes(name)
    info = n.new("ShaderNodeObjectInfo")
    r = ramp(n, [(0.0, deep), (0.6, mid), (1.0, pale)])
    l.new(info.outputs["Random"], r.inputs["Fac"])
    l.new(r.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.42
    p.inputs["Subsurface Weight"].default_value = 0.12
    p.inputs["Subsurface Radius"].default_value = (0.05, 0.10, 0.02)
    p.inputs["Coat Weight"].default_value = 0.15
    return m


def image_plane(name, img, w, h, loc, strength=0.0, parent=None, rough=0.4):
    """An upright picture facing -Y."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="uv")
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = c
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    m, n, l, p = nodes(name)
    t = n.new("ShaderNodeTexImage")
    t.image = img
    l.new(t.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = rough
    if strength:
        p.inputs["Base Color"].default_value = (0, 0, 0, 1)
        l.remove(p.inputs["Base Color"].links[0])
        l.new(t.outputs["Color"], p.inputs["Emission Color"])
        p.inputs["Emission Strength"].default_value = strength
        p.inputs["Specular IOR Level"].default_value = 0.15
    me.materials.append(m)
    o.location = loc
    if parent:
        o.parent = parent
    return o, t


# Pictures ----------------------------------------------------------------------------------
def forest_image(name, w, h, seed, sky, far, near, rows=6, blur=1, dense=1.0, girth=1.0):
    """Firs in mist, back to front: each tree is drawn branch tier by tier."""
    rng = np.random.default_rng(seed)
    yy = np.linspace(0, 1, h)
    a, b = np.array(rgb(sky[0])[:3]), np.array(rgb(sky[1])[:3])
    px = (a * (1 - yy[:, None, None]) + b * yy[:, None, None]) * np.ones((h, w, 1))
    x = np.arange(w)[None, :]
    for r in range(rows):
        k = r / max(1, rows - 1)
        col = np.array(rgb(far)[:3]) * (1 - k) + np.array(rgb(near)[:3]) * k
        for _ in range(int((46 - 30 * k) * dense)):
            cx = rng.uniform(-0.05, 1.05) * w
            tall = rng.uniform(0.45, 0.75) * (0.72 + 0.55 * k) / dense
            top = min(0.99, rng.uniform(0.42, 0.62) + 0.34 * k * rng.uniform(0.6, 1.0))
            base = top - tall
            d = np.clip((top - yy) / tall, 0, 1)
            tiers = 13 + 6 * k
            saw = (d * tiers + rng.uniform(0, 1)) % 1.0
            half = girth * h * 0.115 * tall * d ** 0.8 * (0.45 + 0.75 * saw)
            jag = np.repeat(rng.uniform(0.9, 1.08, (h // 2 + 1, 2)), 2, axis=0)[:h]
            half = np.where((yy < top) & (yy > base - 0.5), np.maximum(half, 1.2), 0)
            left = cx - half * jag[:, 0]
            right = cx + half * jag[:, 1]
            soft = np.clip(x - left[:, None], 0, 1) * np.clip(right[:, None] - x, 0, 1)
            soft *= ((yy < top) & (yy > base - 0.5))[:, None]
            shade = col * (rng.uniform(0.85, 1.12) + 0.10 * saw[:, None, None])
            px = px * (1 - soft[..., None]) + shade * soft[..., None]
        veil = np.clip(0.62 - yy, 0, 1)[:, None, None] * 0.75 * (1 - k) ** 1.4
        px = px * (1 - veil) + a * veil
    for axis in (0, 1) * 3:       # out of focus, like anything past the glass
        c = np.cumsum(np.pad(px, [(blur, blur) if i == axis else (0, 0) for i in range(3)], mode="edge"), axis=axis)
        hi = np.take(c, range(2 * blur, c.shape[axis]), axis=axis)
        lo = np.take(c, range(0, c.shape[axis] - 2 * blur), axis=axis)
        px = (hi - lo) / (2 * blur) if blur else px
    out = np.ones((h, w, 4), dtype=np.float32)
    out[..., :3] = np.clip(px, 0, 1) ** (1 / 2.2)
    img = bpy.data.images.new(name, w, h)
    img.pixels.foreach_set(out.ravel())
    img.update()
    return img


# Plants ------------------------------------------------------------------------------------
# A light breeze from the window. Every vine swings from where it hangs, so the
# tip travels most and lags behind the top; each leaf follows its vine and
# flutters a little on its own stalk. Every wave fits LOOP seconds a whole
# number of times, so the last frame runs into the first.
LOOP = 14.0
STEMS, LEAVES = [], []


def _wave(t, turns, phase):
    return math.sin(2 * math.pi * turns * t / LOOP + phase)


def breeze(t, phase):
    """Gusts: two slow swells, never the same push twice running."""
    return 0.55 + 0.30 * _wave(t, 2, phase * 0.3) + 0.15 * _wave(t, 5, phase)


def sway(t, s, phase, reach):
    """Offset of a point s (0 at the root, 1 at the tip) along a stem."""
    lag = 1.3 * s
    g = breeze(t, phase)
    k = reach * s ** 1.6
    x = -0.35 * g + 0.62 * g * _wave(t, 4, phase - lag) + 0.22 * _wave(t, 9, 1.7 * phase - 2 * lag)
    y = 0.40 * g * _wave(t, 5, phase + 1.1 - lag) + 0.12 * _wave(t, 11, phase)
    return Vector((k * x, k * y, 0.10 * k * abs(x)))


def animate_plants(t):
    for curve, base, along, phase, reach in STEMS:
        for p, q, s in zip(curve.splines[0].points, base, along):
            p.co = (*(q + sway(t, s, phase, reach)), 1)
    for o, base, anchor, s, phase, reach, own in LEAVES:
        g = breeze(t, phase)
        pitch = (0.05 + 0.09 * g) * _wave(t, 6, own) + 0.03 * _wave(t, 13, 2 * own)
        roll = (0.04 + 0.10 * g) * _wave(t, 7, own + 1.0)
        local = Matrix.Rotation(pitch, 4, "X") @ Matrix.Rotation(roll, 4, "Y")
        o.matrix_world = Matrix.Translation(sway(t, s, phase, reach)) @ base @ local


def leaf_mesh(name, mat, notches=0, droop=0.30, fold=0.22):
    """A heart-shaped leaf along +Y, one unit long. notches cuts a monstera."""
    rows, cols = (34 if notches else 12), 4
    verts, faces = [], []
    for i in range(rows + 1):
        s = i / rows
        half = 0.46 * math.sin(math.pi * min(1, s * 0.96 + 0.04) ** 0.62) * (1 - 0.12 * s)
        back = -0.13 * (1 - s) ** 6
        cut = 1.0
        if notches:
            half *= 1.12
            wave = math.sin(s * math.pi * notches)
            cut = 0.42 if (wave > 0.55 and 0.18 < s < 0.92) else 1.0
        for j in range(-cols, cols + 1):
            u = j / cols
            reach = half * (cut if abs(u) > 0.45 and cut < 1 else 1.0)
            verts.append((u * reach, s + back * abs(u) * 2.2, abs(u) * half * fold - droop * s * s))
    w = 2 * cols + 1
    for i in range(rows):
        for j in range(w - 1):
            a = i * w + j
            faces.append((a, a + 1, a + w + 1, a + w))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.materials.append(mat)
    me.polygons.foreach_set("use_smooth", [True] * len(faces))
    return me


def put_leaf(mesh, loc, direction, size, up=Vector((0, -0.6, 1)), roll=0.0, s=0.0, phase=0.0, reach=0.0):
    d = Vector(direction).normalized()
    side = d.cross(up).normalized()
    normal = side.cross(d).normalized()
    m = Matrix((side, d, normal)).transposed().to_4x4()
    o = bpy.data.objects.new("leaf", mesh)
    bpy.context.collection.objects.link(o)
    o.matrix_world = Matrix.Translation(loc) @ m @ Matrix.Rotation(roll, 4, "Y") @ Matrix.Scale(size, 4)
    LEAVES.append((o, o.matrix_world.copy(), Vector(loc), s, phase, reach, (len(LEAVES) * 2.399) % (2 * math.pi)))
    return o


def stem(name, pts, radius, mat, phase=0.0, reach=0.0):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", radius, 3
    sp = cu.splines.new("NURBS")
    sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts):
        p.co = (*q, 1)
    sp.use_endpoint_u, sp.order_u = True, 4
    cu.materials.append(mat)
    o = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(o)
    if reach:
        n = len(pts) - 1
        STEMS.append((cu, [Vector(q) for q in pts], [i / n for i in range(n + 1)], phase, reach))
    return o


def pot(name, loc, r, h, mat, soil):
    cone(name, (loc[0], loc[1], loc[2] + h / 2), r * 0.76, r, h, mat, vertices=48)
    cylinder(name + " rim", (loc[0], loc[1], loc[2] + h), r * 1.06, h * 0.13, mat, vertices=48)
    cylinder(name + " soil", (loc[0], loc[1], loc[2] + h * 1.02), r * 0.93, h * 0.12, soil, vertices=32)


def pothos(rng, base, vines, mesh, stem_mat, size=0.30, crown=14):
    """A trailing plant: a crown over the pot, and vines that fall off the shelf."""
    b = Vector(base)
    for i in range(crown):
        a = i * 2.4
        d = Vector((math.cos(a), math.sin(a) * 0.7 - 0.25, rng.uniform(0.25, 1.0)))
        put_leaf(mesh, b + Vector((math.cos(a) * 0.12, math.sin(a) * 0.12, rng.uniform(0, 0.28))), d, size * rng.uniform(0.9, 1.35), roll=rng.uniform(-0.4, 0.4))
    for dx, length in vines:
        x, y, z = b.x + dx * 0.35, b.y - 0.25, b.z + 0.10
        pts = [b + Vector((dx * 0.15, -0.05, 0.05)), Vector((x, y - 0.15, z))]
        n = max(3, int(length / 0.22))
        wob = rng.uniform(0, 6)
        for k in range(n):
            s = (k + 1) / n
            pts.append(Vector((x + dx * 0.45 * s + 0.10 * math.sin(wob + k * 0.8), y - 0.28 - 0.05 * math.cos(k), z - length * s)))
        phase, reach = rng.uniform(0, 6.28), 0.085 * length
        stem("vine", pts, 0.012, stem_mat, phase, reach)
        for k, p in enumerate(pts[1:]):
            side = 1 if k % 2 else -1
            d = Vector((side * rng.uniform(0.5, 1.0), -rng.uniform(0.25, 0.7), -rng.uniform(0.35, 0.9)))
            put_leaf(mesh, p, d, size * rng.uniform(0.75, 1.25) * (1 - 0.25 * k / len(pts)), up=Vector((0, -1, 0.45)), roll=rng.uniform(-0.3, 0.3),
                     s=(k + 1) / (len(pts) - 1), phase=phase, reach=reach)


def monstera(rng, base, mesh, stem_mat, count=9, size=0.72, reach=0.7, rise=1.1, lean=0.0):
    b = Vector(base)
    for i in range(count):
        a = i * 2.4 + 0.5
        tip = b + Vector((math.cos(a) * reach * rng.uniform(0.5, 1) + lean, math.sin(a) * reach * 0.4 - 0.15, rise * rng.uniform(0.45, 1.0)))
        mid = (b + tip) / 2 + Vector((0, 0, 0.22))
        phase, bend = rng.uniform(0, 6.28), 0.07 * rise
        stem("stalk", [b, b.lerp(mid, 0.6), mid, tip], 0.020, stem_mat, phase, bend)
        put_leaf(mesh, tip, Vector((math.cos(a), -0.55, -0.35)), size * rng.uniform(0.75, 1.1), up=Vector((0, -1, 0.7)), roll=rng.uniform(-0.3, 0.3), s=1.0, phase=phase, reach=bend)


# The keyboard --------------------------------------------------------------------------------
ROWS = [
    [("Esc", 1)] + [(c, 1) for c in "1234567890-="] + [("Del", 2)],
    [("Tab", 1.5)] + [(c, 1) for c in "QWERTYUIOP[]"] + [("\\", 1.5)],
    [("Caps", 1.75)] + [(c, 1) for c in "ASDFGHJKL;'"] + [("Enter", 2.25)],
    [("Shift", 2.25)] + [(c, 1) for c in "ZXCVBNM,."] + [("Shift ", 1.75), ("up", 1), ("/", 1)],
    [("Ctrl", 1.25), ("Opt", 1.25), ("Cmd", 1.25), ("", 6.25), ("Fn", 1), ("Ctl", 1), ("left", 1), ("down", 1), ("right", 1)],
]
ARROW = {"up": 0, "left": math.pi / 2, "down": math.pi, "right": -math.pi / 2}
SHOW = {"Ctl": "Ctrl", "Shift ": "Shift"}


def cap_mesh(name, w, mats):
    """A tall sculpted cap with a dished top: base at z 0, top at 0.19."""
    d = PITCH
    bx, by = w * PITCH / 2 - 0.013, d / 2 - 0.013
    tx, ty = bx - 0.034, by - 0.036
    h = 0.19
    n = 8
    verts = [(-bx, -by, 0), (bx, -by, 0), (bx, by, 0), (-bx, by, 0)]
    faces = [(3, 2, 1, 0)]
    grid = len(verts)
    for j in range(n + 1):
        for i in range(n + 1):
            u, v = i / n * 2 - 1, j / n * 2 - 1
            dish = 0.018 * (1 - u * u) if w < 3 else -0.010 * (1 - v * v)
            verts.append((u * tx, v * ty + 0.008, h - dish))
    g = lambda i, j: grid + j * (n + 1) + i
    for j in range(n):
        for i in range(n):
            faces.append((g(i, j), g(i + 1, j), g(i + 1, j + 1), g(i, j + 1)))
    edge = lambda fn: [fn(i) for i in range(n + 1)]
    faces.append((0, 1, *reversed(edge(lambda i: g(i, 0)))))
    faces.append((1, 2, *reversed(edge(lambda i: g(n, i)))))
    faces.append((2, 3, *edge(lambda i: g(i, n))))
    faces.append((3, 0, *edge(lambda i: g(0, i))))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    for m in mats:
        me.materials.append(m)
    return me


def keyboard(out):
    root = bpy.data.objects.new("keyboard", None)
    bpy.context.collection.objects.link(root)
    root.location = (0, 0.42, 0.30)
    root.rotation_euler = (KB_TILT, 0, 0)
    W, D = 15 * PITCH, 5 * PITCH
    alu = material("kb case", "#26221F", 0.32, 0.85)
    box("kb base", (0, 0, -0.13), (W + 0.26, D + 0.26, 0.20), alu, 0.05, parent=root)
    for x in (-1, 1):
        box("kb side", (x * (W / 2 + 0.085), 0, 0.0), (0.09, D + 0.26, 0.17), alu, 0.03, parent=root)
    box("kb front", (0, -D / 2 - 0.085, 0.0), (W + 0.26, 0.09, 0.17), alu, 0.03, parent=root)
    box("kb back", (0, D / 2 + 0.085, 0.0), (W + 0.26, 0.09, 0.17), alu, 0.03, parent=root)
    # The light between the caps: a lit plate whose colour runs across the board.
    m, n, l, p = nodes("kb rgb")
    tc = n.new("ShaderNodeTexCoord")
    sep = n.new("ShaderNodeSeparateXYZ")
    mr = n.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = -W / 2, W / 2
    r = ramp(n, RGB_STOPS)
    l.new(tc.outputs["Object"], sep.inputs[0])
    l.new(sep.outputs["X"], mr.inputs["Value"])
    l.new(mr.outputs[0], r.inputs["Fac"])
    l.new(r.outputs["Color"], p.inputs["Emission Color"])
    p.inputs["Emission Strength"].default_value = 7.0
    p.inputs["Base Color"].default_value = (0, 0, 0, 1)
    box("kb plate", (0, 0, -0.025), (W, D, 0.01), m, 0, parent=root)
    out["rgb"] = mr
    out["rgb_glow"] = p.inputs["Emission Strength"]

    dark = material("cap dark", "#2B2A2E", 0.48)
    warm = material("cap warm", "#B9713F", 0.5)
    legend = emit("legend", "#FFF3DD", 1.6)
    lit = emit("cap lit", "#FF6A1F", 1.5)
    ink = material("legend ink", "#2A1206", 0.6)
    out["mats"] = dict(dark=dark, warm=warm, legend=legend, lit=lit, ink=ink)
    font = bpy.data.fonts.load("/System/Library/Fonts/HelveticaNeue.ttc")
    meshes, keys = {}, {}
    for j, row in enumerate(ROWS):
        x = -W / 2
        y = D / 2 - (j + 0.5) * PITCH
        for name, w in row:
            cx = x + w * PITCH / 2
            x += w * PITCH
            accent = name in ("Esc", "Enter", "Ctrl", "up", "left", "down", "right")
            mat = warm if accent else dark
            kid = (w, accent)
            if kid not in meshes:
                meshes[kid] = cap_mesh(f"cap {w} {accent}", w, [mat])
            o = bpy.data.objects.new(f"key {name}", meshes[kid])
            bpy.context.collection.objects.link(o)
            o.parent = root
            o.location = (cx, y, 0.03)
            bv = o.modifiers.new("edge", "BEVEL")
            bv.width, bv.segments, bv.limit_method, bv.angle_limit = 0.016, 3, "ANGLE", math.radians(40)
            leg = None
            if name in ARROW:
                me = bpy.data.meshes.new("arrow")
                me.from_pydata([(0, 0.062, 0), (-0.055, -0.005, 0), (-0.018, -0.005, 0), (-0.018, -0.06, 0), (0.018, -0.06, 0), (0.018, -0.005, 0), (0.055, -0.005, 0)], [], [(0, 1, 2, 3, 4, 5, 6)])
                me.materials.append(legend)
                leg = bpy.data.objects.new("arrow", me)
                leg.rotation_euler = (0, 0, ARROW[name])
                leg.location = (0, 0.008, 0.178)
            elif name:
                cu = bpy.data.curves.new("legend", "FONT")
                label = SHOW.get(name, name)
                cu.body, cu.font = label, font
                cu.size = 0.155 if len(label) == 1 else 0.085
                cu.align_x, cu.align_y = "CENTER", "CENTER"
                cu.offset = 0.0025
                cu.materials.append(legend)
                leg = bpy.data.objects.new("legend", cu)
                leg.location = (0, 0.012, 0.1815 if w > 1.2 else 0.178)
            if leg:
                bpy.context.collection.objects.link(leg)
                leg.parent = o
            keys[name] = dict(cap=o, leg=leg, home=o.location.copy(), mat=mat)
    out["keys"], out["kb"] = keys, root


def press(SET, down):
    """Push the named keys in, and light them."""
    mats = SET["mats"]
    for name, k in SET["keys"].items():
        amount = down.get(name, 0.0)
        k["cap"].location = k["home"] + Vector((0, 0, -0.065 * amount))
        hot = amount > 0.5
        slot = k["cap"].material_slots[0]
        slot.link = "OBJECT"
        slot.material = mats["lit"] if hot else k["mat"]
        if k["leg"]:
            s = k["leg"].material_slots[0]
            s.link = "OBJECT"
            s.material = mats["ink"] if hot else mats["legend"]


def key_top(SET, name, down=0.0):
    """Where feet land on a key, in the world."""
    k = SET["keys"][name]
    return SET["kb"].matrix_basis @ (k["home"] + Vector((0, 0.0, 0.172 - 0.065 * down)))


# The room --------------------------------------------------------------------------------------
def frame(loc, w, h, img, mat, mount):
    x, y, z = loc
    t = 0.06
    tilt = bpy.data.objects.new("frame", None)
    bpy.context.collection.objects.link(tilt)
    tilt.location = loc
    tilt.rotation_euler = (math.radians(-5), 0, 0)
    box("mount", (0, 0.02, 0), (w, 0.02, h), mount, 0, parent=tilt)
    for sx in (-1, 1):
        box("rail", (sx * w / 2, 0, 0), (t, 0.07, h + t), mat, 0.008, parent=tilt)
    for sz in (-1, 1):
        box("rail", (0, 0, sz * h / 2), (w + t, 0.07, t), mat, 0.008, parent=tilt)
    image_plane("print", img, w * 0.78, h * 0.80, (0, 0.005, 0), parent=tilt, rough=0.25)


def build(screen_path):
    rng = random.Random(95)
    out = {}
    walnut = wood("walnut", "#2E1609", "#6B3A1C", "#9A5F33", 0.34, 1.0, 0.35)
    plank = wood("shelf plank", "#3A1F0E", "#7A4725", "#A66B3C", 0.5, 1.6, 0.1)
    wall = plaster("wall", "#D8C2A2")
    black = material("black frame", "#14110F", 0.4)
    oak = wood("oak frame", "#6E4A28", "#A97C4C", "#C79A66", 0.5, 3.0, 0.1)
    mount = material("mount", "#EFE7D8", 0.9)

    box("wall", (0, WALL_Y + 0.1, 4), (24, 0.2, 16), wall, 0)
    box("desk", (0, -1.2, -0.09), (15, 11.6, 0.18), walnut, 0.03)
    box("floor", (0, 0, -7.0), (40, 40, 0.1), material("floor", "#2A1A10", 0.6), 0)
    box("desk mat", (0.0, -0.95, 0.012), (6.6, 4.5, 0.024), felt("mat", "#2C2623"), 0.01)

    # Window on the right: a dusk fir forest, cool against the room.
    wx0, wx1, wz0, wz1 = 2.30, 6.3, 1.45, 8.6
    trim = material("window trim", "#E9DDC9", 0.5)
    cut = bpy.context.scene.objects["wall"]
    hole = box("hole", ((wx0 + wx1) / 2, WALL_Y, (wz0 + wz1) / 2), (wx1 - wx0, 2, wz1 - wz0), wall, 0)
    bm = cut.modifiers.new("window", "BOOLEAN")
    bm.object, bm.operation = hole, "DIFFERENCE"
    hole.hide_render = hole.hide_viewport = True
    for x in (wx0, 4.4, wx1):
        box("stile", (x, WALL_Y - 0.04, (wz0 + wz1) / 2), (0.16, 0.16, wz1 - wz0 + 0.16), trim, 0.015)
    for z in (wz0, 4.3, wz1):
        box("rail", ((wx0 + wx1) / 2, WALL_Y - 0.04, z), (wx1 - wx0 + 0.16, 0.16, 0.16), trim, 0.015)
    box("sill", ((wx0 + wx1) / 2, WALL_Y - 0.18, wz0 - 0.09), (wx1 - wx0 + 0.5, 0.5, 0.09), trim, 0.02)
    dusk = forest_image("dusk forest", 900, 1400, 5, ("#A9C6D2", "#5F8FB4"), "#7FA3AE", "#24483C", 7, blur=2, dense=2.1)
    image_plane("outside", dusk, 9.0, 14.0, (5.6, WALL_Y + 3.2, 1.9), strength=1.7)

    # Shelves, with warm light under each.
    prints = [
        forest_image("print a", 420, 560, 11, ("#F0D9AE", "#C98F58"), "#A88A5E", "#2C3A22", 5, blur=2, dense=0.8, girth=2.6),
        forest_image("print b", 420, 560, 12, ("#DDE3D0", "#8FA898"), "#7E9A86", "#1D3327", 6, blur=2, dense=0.8, girth=2.6),
        forest_image("print c", 560, 420, 13, ("#F3C98A", "#B5623A"), "#9C6A4A", "#2B2018", 5, blur=2, dense=0.8, girth=2.2),
    ]
    led = emit("shelf led", "#FFB45E", 7.0)
    iron = material("bracket", "#17130F", 0.45, 0.6)
    for z in (5.30, 7.28):
        box("shelf", (-1.15, WALL_Y - 0.52, z), (6.6, 1.04, 0.15), plank, 0.02)
        box("led strip", (-1.15, WALL_Y - 0.12, z - 0.10), (6.3, 0.03, 0.02), led, 0)
        a = area("shelf light", (-1.15, WALL_Y - 0.22, z - 0.12), (-1.15, WALL_Y + 0.05, z - 2.2), 75, 1.0, (1.0, 0.62, 0.28))
        a.data.shape, a.data.size, a.data.size_y = "RECTANGLE", 6.0, 0.1
        for x in (-3.9, 1.6):
            box("bracket", (x, WALL_Y - 0.5, z - 0.12), (0.07, 0.95, 0.07), iron, 0.01)
            box("bracket down", (x, WALL_Y - 0.06, z - 0.42), (0.07, 0.07, 0.6), iron, 0.01)
    S1, S2 = 5.375, 7.355

    # The title is an object: a cinema lightbox on the lower shelf.
    lb = Vector((-0.32, WALL_Y - 0.66, S1 + 0.445))
    box("lightbox", lb, (2.62, 0.24, 0.89), material("lightbox case", "#1A1613", 0.45), 0.03)
    panel = emit("lightbox panel", "#FFE9C4", 1.5)
    box("lightbox face", lb + Vector((0, -0.122, 0)), (2.50, 0.01, 0.78), panel, 0)
    ltr = material("letters", "#15110E", 0.6)
    bold = bpy.data.fonts.load("/System/Library/Fonts/Supplemental/Arial Narrow Bold.ttf")
    for body, dz in (("10 TERMINAL", 0.19), ("SHORTCUTS", -0.19)):
        cu = bpy.data.curves.new("letters", "FONT")
        cu.body, cu.font, cu.size = body, bold, 0.405
        cu.align_x, cu.align_y, cu.space_character = "CENTER", "CENTER", 1.10
        cu.materials.append(ltr)
        o = bpy.data.objects.new("letters", cu)
        bpy.context.collection.objects.link(o)
        o.location = lb + Vector((0, -0.131, dz))
        o.rotation_euler = (math.pi / 2, 0, 0)
    for dz in (0.39, 0.0, -0.39):
        box("rail", lb + Vector((0, -0.128, dz)), (2.52, 0.014, 0.018), ltr, 0)
    out["lightbox"] = lb

    soil = material("soil", "#20140C", 0.95)
    clay = material("terracotta", "#B5633E", 0.75)
    cream = material("cream pot", "#E6DAC6", 0.55)
    char = material("charcoal pot", "#35302C", 0.6)
    stem_mat = material("stem", "#55702F", 0.6)
    pl = leaf_mesh("pothos leaf", leaf_material("pothos", "#1F4A1C", "#3F7A2C", "#86A843"))
    ml = leaf_mesh("monstera leaf", leaf_material("monstera", "#123A20", "#24592D", "#3B7A3A"), notches=7, droop=0.22, fold=0.30)

    # Lower shelf: a trailing pothos at each end.
    pot("pot a", (-2.72, WALL_Y - 0.62, S1), 0.30, 0.46, cream, soil)
    pothos(rng, (-2.72, WALL_Y - 0.62, S1 + 0.50), [(-0.9, 2.2), (-0.25, 3.2), (0.35, 1.3), (-1.3, 1.5)], pl, stem_mat, 0.34, 18)
    pot("pot b", (1.72, WALL_Y - 0.62, S1), 0.26, 0.40, clay, soil)
    pothos(rng, (1.72, WALL_Y - 0.62, S1 + 0.44), [(0.5, 2.5), (1.0, 1.7), (0.1, 1.0)], pl, stem_mat, 0.32, 16)
    # Upper shelf: prints, books, and a monstera.
    frame((-2.35, WALL_Y - 0.28, S2 + 0.78), 1.05, 1.45, prints[0], black, mount)
    frame((-1.15, WALL_Y - 0.26, S2 + 0.92), 1.25, 1.70, prints[1], oak, mount)
    frame((0.10, WALL_Y - 0.28, S2 + 0.58), 1.15, 1.00, prints[2], black, mount)
    pot("pot c", (1.55, WALL_Y - 0.6, S2), 0.36, 0.55, cream, soil)
    monstera(rng, (1.55, WALL_Y - 0.6, S2 + 0.5), ml, stem_mat, 10, 0.80, 0.85, 1.35)
    pothos(rng, (-3.3, WALL_Y - 0.62, S2 + 0.35), [(0.1, 1.9), (0.7, 1.3), (-0.5, 2.6)], pl, stem_mat, 0.34, 14)
    for k, (fx, fw, fh, fz, fm) in enumerate(((-0.98, 0.80, 0.62, 6.78, oak), (0.42, 0.66, 0.72, 6.76, black))):
        hung = frame((fx, WALL_Y - 0.05, fz), fw, fh, prints[2 - k], fm, mount)
    spines = ["#7A2E22", "#C49A4A", "#2F4A3C", "#D9CBB2", "#37435A", "#8C5A34"]
    x = -2.28
    for i in range(3):      # a few books between the pot and the lightbox
        t, hh = rng.uniform(0.08, 0.13), rng.uniform(0.62, 0.86)
        box("book", (x + t / 2, WALL_Y - 0.55, S1 + hh / 2), (t - 0.008, 0.55, hh), material("spine", spines[i], 0.7), 0.008)
        x += t
    # String lights, swagged along the shelf's front edge.
    wire = material("wire", "#1B120C", 0.6)
    bulb = emit("bulb", "#FFC978", 16.0)
    pts = []
    for i in range(41):
        u = i / 40
        x = -4.2 + 6.3 * u
        pts.append(Vector((x, WALL_Y - 1.07, S1 - 0.10 - 0.16 * abs(math.sin(u * math.pi * 5)))))
    stem("wire", pts, 0.008, wire)
    for i in range(2, 40, 3):
        blob("bulb", pts[i] + Vector((0, 0, -0.06)), (0.035, 0.035, 0.05), bulb, segments=12)
        if i % 6 == 2:
            point("bulb light", pts[i] + Vector((0, -0.1, -0.1)), 2.2, (1.0, 0.65, 0.3), 0.05)

    # The monitor, on a short stand, leaning back a little.
    m_root = bpy.data.objects.new("monitor", None)
    bpy.context.collection.objects.link(m_root)
    m_root.location = MON
    m_root.rotation_euler = (math.radians(-6), 0, 0)
    bezel = material("bezel", "#0C0B0B", 0.35)
    box("monitor body", (0, 0.10, 0), (MON_W + 0.16, 0.16, MON_H + 0.16), bezel, 0.05, parent=m_root)
    box("chin", (0, 0.10, -MON_H / 2 - 0.19), (MON_W + 0.16, 0.16, 0.36), bezel, 0.05, parent=m_root)
    mark = bpy.data.images.load(os.path.join(os.path.dirname(screen_path), "mark.png"))
    mark_h = 0.205
    image_plane("mark", mark, mark_h * mark.size[0] / mark.size[1], mark_h, (0, 0.012, -MON_H / 2 - 0.19), strength=1.3, parent=m_root)
    img = bpy.data.images.load(screen_path)
    out["screen"], out["screen_tex"] = image_plane("screen", img, MON_W, MON_H, (0, 0.015, 0), strength=1.45, parent=m_root)
    box("light bar", (0, -0.16, MON_H / 2 + 0.15), (2.2, 0.12, 0.09), bezel, 0.04, parent=m_root)
    box("light bar glow", (0, -0.17, MON_H / 2 + 0.102), (2.0, 0.06, 0.01), emit("bar", "#FFD9A0", 8.0), 0, parent=m_root)
    out["monitor"] = m_root
    box("stand neck", (MON.x, MON.y + 0.42, 0.9), (0.5, 0.14, 1.8), bezel, 0.04)
    box("stand foot", (MON.x, MON.y + 0.15, 0.03), (1.9, 1.0, 0.06), bezel, 0.03)
    # Warm light on the wall behind the desk, as in the photo.
    g = area("desk glow", (-0.6, WALL_Y - 0.45, 0.25), (-0.6, WALL_Y, 2.6), 170, 1.0, (1.0, 0.55, 0.20))
    g.data.shape, g.data.size, g.data.size_y = "RECTANGLE", 8.0, 0.3

    # Right of the monitor: paper lamp, mug and a rubber duck.
    shade = emit("lamp shade", "#FFC27A", 2.6)
    cylinder("lamp shade", (2.42, 3.35, 1.12), 0.40, 1.35, shade, vertices=48)
    cylinder("lamp base", (2.42, 3.35, 0.24), 0.30, 0.48, oak, vertices=48)
    point("lamp light", (2.40, 2.75, 1.25), 60, (1.0, 0.62, 0.30), 0.4)
    glaze = material("mug", "#D8C8AC", 0.35)
    band = material("mug band", "#7B4A2C", 0.5)
    cylinder("mug", (2.30, 1.72, 0.31), 0.27, 0.60, glaze, vertices=48)
    cylinder("mug foot", (2.30, 1.72, 0.10), 0.274, 0.18, band, vertices=48)
    cylinder("coffee", (2.30, 1.72, 0.606), 0.235, 0.012, material("coffee", "#2A140A", 0.12), vertices=40)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.17, minor_radius=0.04, location=(2.60, 1.66, 0.33), rotation=(math.pi / 2, 0, -0.2))
    bpy.context.object.data.materials.append(glaze)
    yellow = material("duck", "#F2B21C", 0.4)
    dk = Vector((1.22, WALL_Y - 0.72, S1))
    blob("duck body", dk + Vector((0, 0, 0.17)), (0.22, 0.26, 0.17), yellow)
    blob("duck head", dk + Vector((0.02, -0.10, 0.42)), (0.145, 0.145, 0.14), yellow)
    blob("duck bill", dk + Vector((0.03, -0.25, 0.40)), (0.075, 0.08, 0.028), material("bill", "#E5671C", 0.45))
    for s in (-1, 1):
        blob("duck eye", dk + Vector((0.02 + s * 0.06, -0.215, 0.46)), (0.018, 0.018, 0.024), material("duck eye", "#15100C", 0.2))
    # A leafy plant on the desk to the left, and small things in front.
    pot("pot d", (-2.95, 3.45, 0), 0.36, 0.55, clay, soil)
    monstera(rng, (-2.95, 3.45, 0.5), pl, stem_mat, 18, 0.60, 0.50, 1.7, 0.0)
    nb = material("notebook", "#8A4B2A", 0.7)
    box("notebook", (-1.62, -2.75, 0.07), (1.5, 1.05, 0.10), nb, 0.02, rot=(0, 0, 0.16))
    box("pages", (-1.62, -2.75, 0.065), (1.47, 1.02, 0.07), mount, 0.005, rot=(0, 0, 0.16))
    cylinder("pen", (-1.52, -2.72, 0.145), 0.028, 1.15, black, rot=(0, math.pi / 2, 0.5))
    mouse = material("mouse", "#211E1C", 0.38)
    blob("mouse", (1.78, -2.2, 0.10), (0.30, 0.46, 0.20), mouse, rot=(0, 0, -0.12), segments=40)
    box("mouse wheel", (1.75, -2.46, 0.262), (0.035, 0.12, 0.05), emit("wheel", "#FF7A33", 3.0), 0.015, rot=(0.45, 0, -0.12))

    keyboard(out)
    return out
