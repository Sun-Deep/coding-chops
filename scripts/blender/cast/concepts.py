"""Look stills for a new Days Since Last Incident cast and set.

Two directions, each a junior, a senior and a room, built from the same plush
parts as VR64 so the feel carries over while the people and the place change.

    OPTION=attic       capybara senior and hamster junior, an attic in the rain
    OPTION=greenhouse  owl senior and axolotl junior, a greenhouse at sunrise

Usage:
    OPTION=attic /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup \
        -P scripts/blender/cast/concepts.py
"""
import math
import os
import random
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "no-where"))
import plush  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
OPTION = os.environ.get("OPTION", "attic")
OUT = os.environ.get("OUT", os.path.join(ROOT, "out/cast"))
rgb = plush.rgb


# Helpers --------------------------------------------------------------------


def material(name, color, rough=0.5, metal=0, emit=0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = rgb(color)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    if emit:
        p.inputs["Emission Color"].default_value = rgb(color)
        p.inputs["Emission Strength"].default_value = emit
    return m


def box(name, loc, size, mat, bevel=0.012, rot=None, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object
    o.name, o.location, o.scale = name, loc, size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(mat)
    if bevel:
        b = o.modifiers.new("edge", "BEVEL")
        b.width, b.segments = min(bevel, min(size) * 0.45), 3
    if rot:
        o.rotation_euler = rot
    if parent:
        o.parent = parent
    return o


def blob(name, loc, size, mat, rot=(0, 0, 0), parent=None, segments=24):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=segments // 2, radius=1, location=loc)
    o = bpy.context.object
    o.name, o.scale, o.rotation_euler = name, size, rot
    o.data.materials.append(mat)
    for p in o.data.polygons:
        p.use_smooth = True
    if parent:
        o.parent = parent
    return o


def cone(name, loc, r1, r2, depth, mat, rot=(0, 0, 0), parent=None, vertices=24):
    bpy.ops.mesh.primitive_cone_add(vertices=vertices, radius1=r1, radius2=r2, depth=depth, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.data.materials.append(mat)
    for p in o.data.polygons:
        p.use_smooth = True
    if parent:
        o.parent = parent
    return o


def cylinder(name, loc, r, depth, mat, rot=(0, 0, 0), parent=None, vertices=32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=r, depth=depth, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.data.materials.append(mat)
    for p in o.data.polygons:
        p.use_smooth = True
    if parent:
        o.parent = parent
    return o


def text(name, body, loc, size, mat, font, align="LEFT"):
    c = bpy.data.curves.new(name, "FONT")
    c.body, c.size, c.font, c.align_x = body, size, font, align
    c.materials.append(mat)
    o = bpy.data.objects.new(name, c)
    bpy.context.collection.objects.link(o)
    o.location, o.rotation_euler = loc, (math.pi / 2, 0, 0)
    return o


def area(name, loc, at, energy, size, color):
    d = bpy.data.lights.new(name, "AREA")
    d.energy, d.size, d.color = energy, size, color
    o = bpy.data.objects.new(name, d)
    bpy.context.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(at) - o.location).to_track_quat("-Z", "Y").to_euler()
    return o


def point(name, loc, energy, color, radius=0.1):
    d = bpy.data.lights.new(name, "POINT")
    d.energy, d.color, d.shadow_soft_size = energy, color, radius
    o = bpy.data.objects.new(name, d)
    bpy.context.collection.objects.link(o)
    o.location = loc
    return o


def gradient(name, stops, lo, hi, axis="Z", strength=1.4):
    """An emissive sky whose colour runs along one axis, in metres."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    out = n.new("ShaderNodeOutputMaterial")
    em = n.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = strength
    coord = n.new("ShaderNodeTexCoord")
    sep = n.new("ShaderNodeSeparateXYZ")
    rng_ = n.new("ShaderNodeMapRange")
    rng_.inputs["From Min"].default_value = lo
    rng_.inputs["From Max"].default_value = hi
    ramp = n.new("ShaderNodeValToRGB")
    r = ramp.color_ramp
    r.elements[0].position, r.elements[0].color = stops[0][0], rgb(stops[0][1])
    r.elements[1].position, r.elements[1].color = stops[-1][0], rgb(stops[-1][1])
    for pos, col in stops[1:-1]:
        r.elements.new(pos).color = rgb(col)
    l.new(coord.outputs["Object"], sep.inputs[0])
    l.new(sep.outputs[axis], rng_.inputs["Value"])
    l.new(rng_.outputs[0], ramp.inputs["Fac"])
    l.new(ramp.outputs["Color"], em.inputs["Color"])
    l.new(em.outputs[0], out.inputs["Surface"])
    return m


def leaves(x, y, z, count, spread, rise, seed, mats, size=0.16):
    rng = random.Random(seed)
    for i in range(count):
        a = i * 2.4 + rng.random()
        reach = rng.uniform(0.05, spread)
        blob(
            "leaf",
            (x + reach * math.cos(a), y + 0.4 * reach * math.sin(a), z + rng.uniform(0, rise)),
            (size * rng.uniform(0.8, 1.2), size * 0.22, size * 0.45),
            mats[i % len(mats)],
            (0.3 * math.sin(a), -0.8 * math.cos(a) + 0.2, a * 0.25),
            segments=14,
        )


# Scene ----------------------------------------------------------------------

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x, scene.render.resolution_y = 1080, 1920
scene.render.resolution_percentage = int(os.environ.get("RESOLUTION", "100"))
scene.render.image_settings.file_format = "PNG"
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Punchy"
if hasattr(scene.eevee, "use_raytracing"):
    scene.eevee.use_raytracing = False
world = bpy.data.worlds.new("room")
world.use_nodes = True
scene.world = world
bg = world.node_tree.nodes["Background"]

MONO = bpy.data.fonts.load("/System/Library/Fonts/Menlo.ttc")
SANS = bpy.data.fonts.load("/System/Library/Fonts/Supplemental/Arial Bold.ttf")

DESK_Z = 1.30
SCREEN_Z = 2.50


def desk(top_color, front_color):
    top = material("desk top", top_color, 0.42)
    front = material("desk front", front_color, 0.5)
    box("desk", (0, -0.55, DESK_Z - 0.03), (3.6, 1.3, 0.06), top, 0.02)
    box("desk front", (0, -1.18, DESK_Z - 0.62), (3.6, 0.06, 1.14), front, 0.01)


def screen(frame_color, lines, hang_z):
    """The wall screen, hung on two cords, with the episode's terminal on it."""
    w, h = 1.72, 0.86
    y = 0.82
    box("screen frame", (0, y + 0.02, SCREEN_Z), (w + 0.07, 0.05, h + 0.07), material("screen frame", frame_color, 0.45), 0.02)
    box("screen", (0, y - 0.006, SCREEN_Z), (w, 0.01, h), material("screen", "#0E1330", 0.9, 0, 0.35), 0)
    cord = material("cord", "#1B1414", 0.6)
    for x in (-0.6, 0.6):
        box("cord", (x, y + 0.02, (SCREEN_Z + h / 2 + hang_z) / 2), (0.012, 0.012, hang_z - SCREEN_Z - h / 2), cord, 0)
    ink = material("term", "#F2F4F0", 0.4, 0, 4.2)
    dim = material("term dim", "#9FB0D9", 0.4, 0, 2.0)
    size = 0.088
    for i, line in enumerate(lines):
        text(f"line {i}", line, (-0.76, y - 0.013, SCREEN_Z + 0.24 - i * 0.16), size, ink if i != 1 else dim, MONO)


def sign():
    """The ritual: the days counter, on the desk between them."""
    card = material("sign", "#F2E7CF", 0.7)
    ink = material("sign ink", "#231A15", 0.6)
    box("sign", (0.02, -0.66, DESK_Z + 0.13), (0.30, 0.04, 0.26), card, 0.012, rot=(-0.12, 0, 0))
    for i, line in enumerate(("DAYS SINCE", "LAST INCIDENT")):
        t = text("sign text", line, (0.02, -0.69, DESK_Z + 0.215 - i * 0.04), 0.026, ink, SANS, "CENTER")
        t.rotation_euler = (math.pi / 2 - 0.12, 0, 0)
    box("sign tile", (0.02, -0.69, DESK_Z + 0.07), (0.09, 0.012, 0.11), material("tile", "#FFFDF5", 0.5), 0.006, rot=(-0.12, 0, 0))
    t = text("sign number", "1", (0.02, -0.716, DESK_Z + 0.035), 0.085, ink, SANS, "CENTER")
    t.rotation_euler = (math.pi / 2 - 0.12, 0, 0)


def keyboard(x):
    tray = material("tray", "#1A1B22", 0.35, 0.2)
    key = material("key", "#2B2D36", 0.5)
    box("tray", (x, -0.78, DESK_Z + 0.008), (0.58, 0.22, 0.014), tray, 0.006)
    for r in range(4):
        for c in range(11):
            box("key", (x - 0.25 + c * 0.05, -0.86 + r * 0.05, DESK_Z + 0.022), (0.042, 0.042, 0.016), key, 0.005)


def camera(loc, at, lens, fstop, focus):
    cam = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    bpy.context.collection.objects.link(cam)
    cam.data.sensor_fit = "VERTICAL"
    cam.data.sensor_height = 36
    cam.data.lens = lens
    cam.data.dof.use_dof = True
    cam.data.dof.aperture_fstop = fstop
    cam.location = loc
    cam.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    cam.data.dof.focus_distance = (Vector(focus) - Vector(loc)).length
    scene.camera = cam


TERMINAL = [
    "> git push --force",
    " + 9dd29b3...e959ce0",
    "   main -> main (forced update)",
    "> _",
]


# Option A: an attic in the rain ----------------------------------------------


def attic():
    bg.inputs["Color"].default_value = (0.20, 0.24, 0.36, 1)
    bg.inputs["Strength"].default_value = 0.22

    wall = material("wall", "#7A4E3A", 0.85)
    beam = material("beam", "#3A2419", 0.55)
    box("floor", (0, 0, -0.05), (30, 30, 0.1), material("floor", "#4A3026", 0.6), 0)

    # Back wall with a big round window. Rain and a few warm windows behind it.
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 1.75, 2.6), rotation=(math.pi / 2, 0, 0))
    back = bpy.context.object
    back.name = "back wall"
    back.scale = (12, 8, 1)
    back.data.materials.append(wall)
    hole = back.modifiers.new("window", "BOOLEAN")
    cutter = cylinder("window cutter", (0, 1.75, 2.75), 1.45, 1.0, wall, rot=(math.pi / 2, 0, 0), vertices=96)
    cutter.hide_render = True
    cutter.display_type = "WIRE"
    hole.object = cutter
    bpy.context.view_layer.objects.active = back
    solid = back.modifiers.new("thick", "SOLIDIFY")
    solid.thickness = 0.12
    back.modifiers.move(1, 0)

    bpy.ops.mesh.primitive_torus_add(major_radius=1.48, minor_radius=0.07, major_segments=96, minor_segments=16, location=(0, 1.70, 2.75), rotation=(math.pi / 2, 0, 0))
    ring = bpy.context.object
    ring.name = "window ring"
    ring.data.materials.append(beam)
    for p in ring.data.polygons:
        p.use_smooth = True
    for rot in (0, math.pi / 2):
        box("mullion", (0, 1.72, 2.75), (2.9, 0.05, 0.05), beam, 0.01, rot=(0, rot, 0))

    sky = gradient("rain sky", [(0.0, "#2E5C8A"), (0.35, "#26467A"), (0.7, "#1C2C5C"), (1.0, "#121A3E")], -2.3, 2.2, "Y", 1.5)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 7.0, 2.8), rotation=(math.pi / 2, 0, 0))
    o = bpy.context.object
    o.name, o.scale = "sky", (24, 12, 1)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(sky)
    rng = random.Random(7)
    roofs = material("roofs", "#1A2448", 0.8, 0, 0.6)
    lit = material("lit window", "#FFC47A", 0.5, 0, 3.0)
    x = -4.0
    while x < 4.0:
        w, h = rng.uniform(0.7, 1.4), rng.uniform(1.0, 2.3)
        box("house", (x + w / 2, 5.0, h / 2), (w, 0.5, h), roofs, 0)
        for wz in range(int(h / 0.35)):
            if rng.random() < 0.35:
                box("lit", (x + rng.uniform(0.15, w - 0.15), 4.74, 0.45 + wz * 0.35), (0.12, 0.01, 0.16), lit, 0)
        x += w + 0.1
    rain = material("rain", "#BFD8FF", 0.3, 0, 1.6)
    for i in range(260):
        box("rain", (rng.uniform(-1.6, 1.6), rng.uniform(2.2, 3.6), rng.uniform(1.2, 4.3)), (0.004, 0.004, rng.uniform(0.10, 0.22)), rain, 0, rot=(0, 0.12, 0))

    # Sloped ceiling beams so it reads as an attic.
    for s in (-1, 1):
        for y in (-1.6, -0.2, 1.2):
            box("rafter", (s * 2.05, y, 4.15), (0.14, 0.16, 3.0), beam, 0.01, rot=(0, -s * 0.85, 0))
    box("ridge", (0, -0.2, 5.15), (0.2, 4.0, 0.18), beam, 0.01)

    desk("#C58A4E", "#8E5A33")

    # A brass pendant lamp over the desk, the warm centre of the frame.
    brass = material("brass", "#D9A441", 0.3, 0.8)
    box("lamp cord", (0, -0.35, 4.05), (0.012, 0.012, 1.3), material("cord2", "#1B1414", 0.6), 0)
    cone("lamp shade", (0, -0.35, 3.32), 0.30, 0.06, 0.24, brass, vertices=48)
    blob("lamp bulb", (0, -0.35, 3.20), (0.07, 0.07, 0.07), material("bulb", "#FFD9A0", 0.5, 0, 25))
    point("lamp", (0, -0.35, 3.12), 90, (1.0, 0.72, 0.45), 0.12)

    # Edges of the frame: books and a candle on the left, a plant on the right.
    books = [material(f"book {i}", c, 0.7) for i, c in enumerate(("#D94F3D", "#F1B33C", "#2F8F9D", "#7B5AC6", "#3FA66B"))]
    for i in range(5):
        box("book", (-1.45, -0.30, DESK_Z + 0.03 + i * 0.055), (0.34 - 0.02 * i, 0.24, 0.05), books[i], 0.008, rot=(0, 0, 0.08 * (i % 2 - 0.5)))
    cylinder("candle", (-1.45, -0.32, DESK_Z + 0.36), 0.04, 0.09, material("wax", "#F4E6CC", 0.6))
    blob("flame", (-1.45, -0.32, DESK_Z + 0.43), (0.014, 0.014, 0.03), material("flame", "#FFB347", 0.5, 0, 30))
    point("candle light", (-1.45, -0.36, DESK_Z + 0.46), 6, (1.0, 0.6, 0.3), 0.05)
    cylinder("pot", (1.55, -0.25, DESK_Z + 0.11), 0.13, 0.22, material("pot", "#D0683B", 0.6))
    leaves(1.55, -0.25, DESK_Z + 0.30, 18, 0.32, 0.45, 3, [material("leaf", "#3E9A5B", 0.6), material("leaf2", "#2E7D52", 0.6)])

    # Hanging screen in front of the lower half of the window.
    screen("#3A2419", TERMINAL, 4.0)
    sign()
    keyboard(-0.62)

    # The senior's mug, with tea in it.
    cylinder("mug", (0.95, -0.62, DESK_Z + 0.08), 0.07, 0.16, material("mug", "#2F8F9D", 0.4))
    cylinder("tea", (0.95, -0.62, DESK_Z + 0.155), 0.062, 0.01, material("tea", "#9C5B2E", 0.2))

    # Lights: the warm lamp from above, cool rain light from behind as a rim.
    area("key", (-0.8, -3.6, 3.0), (0, 0, 1.8), 120, 3.0, (1.0, 0.86, 0.72))
    area("rim left", (-1.6, 1.3, 2.6), (-0.5, 0, 1.8), 110, 1.2, (0.55, 0.72, 1.0))
    area("rim right", (1.6, 1.3, 2.6), (0.5, 0, 1.8), 110, 1.2, (0.55, 0.72, 1.0))

    plush.BODY_FUR = 0.050

    # Junior: a golden hamster with cheek pouches, small, quick and scared.
    jr = plush.build("hamster", (-0.52, -0.05, 1.02), "#F0A955", 0.34, 0.86, 0.30, 0.60, 0.112, 0.064, flare=0.18, mouth_gap=2.1)
    cream = plush.fabric("cream", "#FBE6C4")
    pink = plush.glossy("ear pink", "#F79AA8", 0.7)
    for s in (1, -1):
        blob("pouch", plush.surface(jr, s * 0.25, 0.44, -0.02), (0.11, 0.09, 0.10), cream, parent=jr["root"])
        ear = blob("ear", (s * 0.19, 0.0, 0.82), (0.085, 0.035, 0.085), plush.fabric("ear", "#E0923F"), parent=jr["root"])
        blob("ear inside", (s * 0.19, -0.03, 0.82), (0.055, 0.012, 0.055), pink, parent=jr["root"])
        ear.rotation_euler = (0, s * 0.3, 0)
    blob("belly", plush.surface(jr, 0, 0.28, -0.03), (0.17, 0.05, 0.17), cream, parent=jr["root"])
    blob("nose", plush.surface(jr, 0, 0.53, 0.025), (0.018, 0.012, 0.013), pink, parent=jr["root"])
    plush.set_face(jr, wide=0.7, brow_up=0.6, brow_tilt=0.8, open_=0.35, round_=0.8, sweat=0.15, look=(0.5, 0.1), turn=0.2)
    plush.set_arm(jr, "L", jr["root"].matrix_world @ Vector((0.18, -0.38, 0.42)))
    plush.set_arm(jr, "R", jr["root"].matrix_world @ Vector((-0.18, -0.38, 0.40)))

    # Senior: a capybara, wide, calm and unbothered, with an orange on his head.
    sr = plush.build("capybara", (0.52, 0.02, 0.96), "#A9714A", 0.44, 1.02, 0.38, 0.77, 0.165, 0.040, flare=0.22, mouth_gap=4.6, mouth_scale=0.8)
    # A capybara's face is mostly muzzle: wide, blunt and flat on top, nostrils as slits.
    muzzle = plush.fabric("muzzle", "#93603F")
    snout = blob("snout", plush.surface(sr, 0, 0.56, -0.16), (0.24, 0.24, 0.15), muzzle, parent=sr["root"], segments=40)
    snout.data.materials.append(bpy.data.materials["capybara fur"])
    plush.fur(snout, 0.022, 9000, children=4, clump=0.2)
    slit = plush.glossy("nostril", "#2A170E", 0.4)
    for s in (1, -1):
        blob("nostril", snout.location + Vector((s * 0.06, -0.235, 0.07)), (0.026, 0.008, 0.009), slit, (0, s * 0.5, 0), sr["root"])
        blob("ear", (s * 0.31, 0.05, 0.93), (0.045, 0.03, 0.04), plush.fabric("ear", "#6E4329"), parent=sr["root"])
    mouth = bpy.data.objects["capybara mouth"]
    mouth.location = snout.location + Vector((0, -0.235, -0.04))
    orange = plush.fabric("orange", "#FF8A1F", 0.35)
    blob("orange", (0.02, 0.0, 1.07), (0.10, 0.10, 0.09), orange, parent=sr["root"], segments=32)
    blob("leaf on orange", (0.06, 0.0, 1.17), (0.06, 0.018, 0.028), plush.fabric("orange leaf", "#3E9A5B"), (0, -0.5, 0.3), sr["root"])
    plush.set_face(sr, lid=0.55, look=(-0.3, -0.1), smile=0.15, turn=-0.42)
    plush.set_arm(sr, "L", sr["root"].matrix_world @ Vector((0.22, -0.48, 0.36)))
    plush.set_arm(sr, "R", Vector((0.95, -0.62, DESK_Z + 0.10)))

    camera((0.0, -5.6, 2.05), (0.0, 0, 2.20), 46, 2.8, (0, -0.3, 1.75))


# Option B: a greenhouse at sunrise -------------------------------------------


def greenhouse():
    bg.inputs["Color"].default_value = (0.42, 0.34, 0.32, 1)
    bg.inputs["Strength"].default_value = 0.30

    box("floor", (0, 0, -0.05), (30, 30, 0.1), material("floor", "#6B4A3A", 0.6), 0)
    sky = gradient("sunrise", [(0.0, "#FFD27A"), (0.25, "#FFA868"), (0.5, "#FF8FA3"), (0.78, "#B79BE8"), (1.0, "#7FA6E8")], -2.8, 2.7, "Y", 1.6)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 7.0, 2.8), rotation=(math.pi / 2, 0, 0))
    o = bpy.context.object
    o.name, o.scale = "sky", (26, 14, 1)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(sky)
    blob("sun", (0.9, 6.8, 1.55), (0.7, 0.05, 0.7), material("sun", "#FFF1C2", 0.5, 0, 6))
    hills = material("hills", "#C87A86", 0.8, 0, 0.5)
    for x, r in ((-3.0, 2.2), (0.0, 1.6), (3.4, 2.6)):
        blob("hill", (x, 6.0, -0.4), (r * 1.6, 0.3, r * 0.75), hills)

    # Glass house: dark green iron, a pitched roof, panes left open.
    iron = material("iron", "#21382E", 0.45, 0.3)
    for x in (-3.0, -1.75, -0.6, 0.6, 1.75, 3.0):
        box("post", (x, 1.6, 2.0), (0.06, 0.06, 4.0), iron, 0.005)
    for z in (1.35, 2.7, 3.95):
        box("rail", (0, 1.6, z), (7.0, 0.05, 0.05), iron, 0.005)
    for s in (-1, 1):
        for y in (-1.6, -0.3, 1.0):
            box("rafter", (s * 1.8, y, 4.75), (0.06, 0.06, 4.0), iron, 0.005, rot=(0, -s * 1.0, 0))
    box("ridge", (0, -0.3, 6.0), (0.08, 4.4, 0.08), iron, 0.005)
    desk("#D9B07A", "#A8784A")

    # Plants everywhere at the edges, and hanging pots.
    greens = [material("leaf", "#4FAE5E", 0.6), material("leaf2", "#2E7D52", 0.6), material("leaf3", "#7CC46A", 0.6)]
    terracotta = material("pot", "#D0683B", 0.6)
    for x, y, z, n, spread, rise, seed in (
        (-1.55, -0.2, DESK_Z + 0.25, 22, 0.4, 0.7, 1),
        (1.6, -0.15, DESK_Z + 0.25, 22, 0.4, 0.8, 2),
        (-2.3, 1.2, 0.6, 40, 0.9, 1.6, 3),
        (2.3, 1.2, 0.6, 40, 0.9, 1.6, 4),
    ):
        if z > 1:
            cylinder("pot", (x, y, DESK_Z + 0.11), 0.14, 0.22, terracotta)
        leaves(x, y, z, n, spread, rise, seed, greens)
    for x in (-1.2, 1.25):
        box("hanger", (x, -0.4, 4.15), (0.008, 0.008, 0.9), iron, 0)
        cylinder("hanging pot", (x, -0.4, 3.62), 0.13, 0.16, terracotta)
        rng = random.Random(int(x * 10))
        for i in range(14):
            a = i * 2.4
            blob("trail", (x + 0.14 * math.cos(a), -0.4 + 0.08 * math.sin(a), 3.55 - rng.uniform(0, 0.55)), (0.05, 0.02, 0.07), greens[i % 3], segments=10)

    # Warm bulbs strung along the rail under the roof.
    bulb = material("bulb", "#FFC67A", 0.5, 0, 14)
    for i in range(11):
        x = -2.5 + i * 0.5
        blob("bulb", (x, 0.9, 3.55 - 0.1 * math.sin(math.pi * (i % 4) / 4)), (0.035, 0.035, 0.045), bulb, segments=12)

    screen("#21382E", TERMINAL, 3.95)
    sign()
    keyboard(-0.62)

    # The senior's thermos cup, end of a night shift.
    cylinder("cup", (0.98, -0.62, DESK_Z + 0.08), 0.065, 0.16, material("cup", "#F2EAD8", 0.5))
    cylinder("cup band", (0.98, -0.62, DESK_Z + 0.08), 0.067, 0.05, material("band", "#2F8F9D", 0.5))

    area("key", (-0.6, -3.6, 3.0), (0, 0, 1.8), 130, 3.0, (1.0, 0.90, 0.80))
    area("sun rim left", (-1.6, 1.4, 2.4), (-0.5, 0, 1.8), 140, 1.3, (1.0, 0.70, 0.45))
    area("sun rim right", (1.6, 1.4, 2.4), (0.5, 0, 1.8), 140, 1.3, (1.0, 0.62, 0.55))

    plush.BODY_FUR = 0.040

    # Junior: a pink axolotl, gills that droop when she is scared.
    jr = plush.build("axolotl", (-0.52, -0.05, 1.02), "#FF9EC4", 0.36, 0.84, 0.31, 0.58, 0.16, 0.052, flare=0.16, mouth_gap=2.2, mouth_scale=1.1)
    gill = plush.fabric("gill", "#E2457E", 0.4)
    for s in (1, -1):
        for k, (tilt, z) in enumerate(((0.55, 0.74), (0.15, 0.66), (-0.25, 0.58))):
            base = plush.surface(jr, s * 0.33, z, -0.06)
            droop = -0.35  # scared
            o = blob("gill", base + Vector((s * 0.09, 0.02, 0.0)), (0.11, 0.028, 0.035), gill, (0, -s * (tilt + droop), 0), jr["root"], 16)
            for f in range(3):
                blob("frill", o.location + Vector((s * (0.03 + f * 0.035), -0.02, 0.03 * math.cos(tilt + droop))), (0.018, 0.012, 0.03), gill, parent=jr["root"], segments=10)
    plush.set_face(jr, wide=0.8, brow_up=0.6, brow_tilt=0.8, open_=0.35, round_=0.7, sweat=0.2, look=(0.5, 0.1), turn=0.2)
    plush.set_arm(jr, "L", jr["root"].matrix_world @ Vector((0.18, -0.38, 0.42)))
    plush.set_arm(jr, "R", jr["root"].matrix_world @ Vector((-0.18, -0.38, 0.40)))

    # Senior: a plum owl with ear tufts and a face disc, coming off the night shift.
    sr = plush.build("owl", (0.52, 0.02, 0.96), "#6E58B0", 0.43, 1.02, 0.37, 0.68, 0.135, 0.070, flare=0.20, mouth_gap=2.2, mouth_scale=0.6)
    disc = plush.fabric("face disc", "#F6E8D2")
    for s in (1, -1):
        c = plush.surface(sr, s * 0.135, 0.68, -0.005)
        blob("disc", c, (0.15, 0.03, 0.145), disc, parent=sr["root"], segments=32)
        cone("tuft", (s * 0.27, -0.02, 1.0), 0.05, 0.0, 0.14, plush.fabric("tuft", "#4F3C8A"), (0.2, s * 0.6, 0), sr["root"])
    cone("beak", plush.surface(sr, 0, 0.58, 0.03), 0.032, 0.0, 0.075, plush.glossy("beak", "#F4B43C", 0.4), (math.pi / 2 + 0.6, 0, 0), sr["root"])
    belly = plush.fabric("belly", "#C9B6EE")
    blob("belly", plush.surface(sr, 0, 0.28, -0.04), (0.24, 0.05, 0.22), belly, parent=sr["root"])
    chevron = plush.fabric("chevron", "#8D76C9")
    for row, z in enumerate((0.34, 0.25, 0.16)):
        for k in range(3 - row % 2):
            x = (k - (2 - row % 2) / 2) * 0.09
            blob("chevron", plush.surface(sr, x, z, 0.008), (0.03, 0.01, 0.012), chevron, (0, 0.5 if k % 2 else -0.5, 0), sr["root"], 10)
    mouth = bpy.data.objects["owl mouth"]
    mouth.location = plush.surface(sr, 0, 0.535, 0.03)
    plush.set_face(sr, lid=0.5, look=(-0.3, -0.1), smile=0.1, turn=-0.3)
    plush.set_arm(sr, "L", sr["root"].matrix_world @ Vector((0.22, -0.48, 0.36)))
    plush.set_arm(sr, "R", Vector((0.98, -0.62, DESK_Z + 0.10)))

    camera((0.0, -5.6, 2.05), (0.0, 0, 2.20), 46, 2.8, (0, -0.3, 1.75))


{"attic": attic, "greenhouse": greenhouse}[OPTION]()
bpy.context.view_layer.update()
os.makedirs(OUT, exist_ok=True)
scene.render.filepath = os.path.join(OUT, f"{OPTION}.png")
bpy.ops.render.render(write_still=True)
print("RENDERED", scene.render.filepath, flush=True)
