"""Egg and Potato, and the kitchen counter they work on. Built for VR75.

The creator asked for a new cast: Egg (she) and Potato (he), made in Blender.
They are food at the size of food, so the world is a kitchen counter at night
and everything on it is big to them:

- A tablet on a stand against the tiled backsplash is their wall screen. Its
  picture is a Remotion composition mapped on per frame by the film script.
- A thick cookbook is their desk. Egg's keyboard sits on it in front of her,
  Potato's mug in front of him.
- In front of the book, the shop's stock as a shelf of small shoe boxes with
  a price tag on each: black boxes are Nike, kraft boxes every other brand.
  Two tote bags hang at the end, one black. A tag turns orange when the
  UPDATE halves its price, which is the only orange in the room.
- A receipt printer at the right end of the book prints an order.

The faces are rebuilt from `plushie.py`'s rig: whites, irises, pupils, two
highlights, lids in the body's own material, brows, a mouth with teeth and a
tongue that turns into a curve when closed. Nothing deforms: every expression
is transforms set per frame by `set_face`. Points on a body are found by
casting a ray at its mesh, so the same rig sits on an egg and on a lumpy
potato.

Egg: a cream shell, lashes and a pink bow. Potato: a lumpy brown skin with
dark eyes in it, round glasses and a sprout. Teal tiles behind them, so the
two of them and the room are three different colours at thumbnail size.

Usage:
    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P scripts/blender/cast/pantry.py
    STILLS=wide,egg,potato picks the stills.
"""
import math
import os
import random
import sys

import bpy
from mathutils import Vector, noise
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "no-where"))
sys.path.insert(0, HERE)
import plush  # noqa: E402
from kit import area, box, cylinder, material, point, rgb  # noqa: E402
from plush import ball, glossy  # noqa: E402
from plushie import cap, tint  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
OUT = os.environ.get("OUT", os.path.join(ROOT, "out/cast"))

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x, scene.render.resolution_y = 1080, 1920
scene.render.resolution_percentage = int(os.environ.get("RESOLUTION", "100"))
scene.render.image_settings.file_format = "PNG"
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Punchy"
ee = scene.eevee
for prop, value in (("use_raytracing", False), ("taa_render_samples", int(os.environ.get("TAA", "24")))):
    if hasattr(ee, prop):
        setattr(ee, prop, value)
world = bpy.data.worlds.new("kitchen night")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.05, 0.08, 0.13, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.5
scene.world = world


def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(o)
    o.location = loc
    if parent:
        o.parent = parent
    return o


# Materials --------------------------------------------------------------------


def shell(name, color):
    """Egg shell: satin, a faint speckle, light passing a little way in."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    p = n["Principled BSDF"]
    p.inputs["Roughness"].default_value = 0.36
    p.inputs["Subsurface Weight"].default_value = 0.12
    p.inputs["Subsurface Radius"].default_value = (0.04, 0.03, 0.02)
    tex = n.new("ShaderNodeTexNoise")
    tex.inputs["Scale"].default_value = 140
    ramp = n.new("ShaderNodeValToRGB")
    base = rgb(color)
    ramp.color_ramp.elements[0].position = 0.42
    ramp.color_ramp.elements[0].color = tuple(c * 0.93 for c in base[:3]) + (1,)
    ramp.color_ramp.elements[1].position = 0.62
    ramp.color_ramp.elements[1].color = base
    l.new(tex.outputs["Fac"], ramp.inputs["Fac"])
    l.new(ramp.outputs["Color"], p.inputs["Base Color"])
    return m


def skin(name, color):
    """Potato skin: matte, mottled, with darker freckles and a fine bump."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    p = n["Principled BSDF"]
    p.inputs["Roughness"].default_value = 0.78
    base = rgb(color)
    mott = n.new("ShaderNodeTexNoise")
    mott.inputs["Scale"].default_value = 9
    mott.inputs["Detail"].default_value = 6
    ramp = n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[0].color = tuple(c * 0.78 for c in base[:3]) + (1,)
    ramp.color_ramp.elements[1].position = 0.68
    ramp.color_ramp.elements[1].color = tuple(min(1, c * 1.12) for c in base[:3]) + (1,)
    l.new(mott.outputs["Fac"], ramp.inputs["Fac"])
    dots = n.new("ShaderNodeTexVoronoi")
    dots.inputs["Scale"].default_value = 34
    dot_ramp = n.new("ShaderNodeValToRGB")
    dot_ramp.color_ramp.elements[0].position = 0.0
    dot_ramp.color_ramp.elements[0].color = (0, 0, 0, 1)
    dot_ramp.color_ramp.elements[1].position = 0.09
    dot_ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
    l.new(dots.outputs["Distance"], dot_ramp.inputs["Fac"])
    mix = n.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.55
    l.new(ramp.outputs["Color"], mix.inputs["A"])
    l.new(dot_ramp.outputs["Color"], mix.inputs["B"])
    l.new(mix.outputs["Result"], p.inputs["Base Color"])
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.25
    fine = n.new("ShaderNodeTexNoise")
    fine.inputs["Scale"].default_value = 60
    l.new(fine.outputs["Fac"], bump.inputs["Height"])
    l.new(bump.outputs["Normal"], p.inputs["Normal"])
    return m


# Bodies -------------------------------------------------------------------------


def lathe(name, profile, depth_k, parent, bumps=None):
    """A body turned from (z, radius) pairs; depth_k squeezes it front to back."""
    segments = 96
    verts, faces = [], []
    for z, r in profile:
        for i in range(segments):
            b = i * math.tau / segments
            v = Vector((r * math.cos(b), r * depth_k * math.sin(b), z))
            if bumps and r > 1e-4:
                v = bumps(v, r)
            verts.append(tuple(v))
    rings = len(profile)
    for j in range(rings - 1):
        for i in range(segments):
            a0 = j * segments + i
            b0 = j * segments + (i + 1) % segments
            faces.append((a0, b0, b0 + segments, a0 + segments))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    for p in mesh.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(o)
    o.parent = parent
    return o


def egg_profile(height, width, z0, rings=64):
    out = []
    for j in range(rings + 1):
        t = j / rings * math.pi
        z = z0 + height * (1 - math.cos(t)) / 2
        r = width * math.sin(t) * (1 + 0.13 * math.cos(t))
        out.append((z, max(r, 1e-5)))
    return out


def potato_profile(height, width, z0, rings=64):
    out = []
    for j in range(rings + 1):
        t = j / rings * math.pi
        z = z0 + height * (1 - math.cos(t)) / 2
        r = width * math.sin(t) ** 0.85 * (1 + 0.05 * math.cos(t))
        out.append((z, max(r, 1e-5)))
    return out


def surface(person, x, z, out=0.0):
    """A point on the front of a body at this sideways offset and height, in root space."""
    hit, normal, _, _ = person["bvh"].ray_cast(Vector((x, -5.0, z)), Vector((0, 1, 0)))
    if hit is None:
        raise ValueError((person["name"], x, z))
    return hit + normal * out


def build(name, location, body_mat, profile, depth_k, eye_z, eye_gap, eye_size, iris, brow_color, bumps=None,
          mouth_gap=1.9, mouth_scale=1.0, lashes=False, brow_rise=1.45, brow_size=(0.90, 0.26, 0.21), arm_color=None):
    root = empty(name, location)
    person = dict(name=name, root=root, base=Vector(location), eye_z=eye_z, eye_gap=eye_gap, brow_rise=brow_rise)
    body = lathe(name + " body", profile, depth_k, root, bumps)
    body.data.materials.append(body_mat)
    person["body"] = body
    person["skin"] = body_mat
    person["bvh"] = BVHTree.FromPolygons([v.co.copy() for v in body.data.vertices], [tuple(p.vertices) for p in body.data.polygons])
    person["h"] = max(z for z, _ in profile)
    person["w"] = max(r for _, r in profile)

    white = glossy(name + " eye white", "#F7F4EE", 0.16)
    iris_mat = glossy(name + " iris", iris, 0.12, 0.25)
    pupil_mat = glossy(name + " pupil", "#07070B", 0.05)
    shine = glossy(name + " shine", "#FFFFFF", 0.2, 7)
    brow_mat = glossy(name + " brow", brow_color, 0.6)
    lash_mat = glossy(name + " lash", "#14101A", 0.4)
    eyes = {}
    for side, s in (("L", 1), ("R", -1)):
        centre = surface(person, s * eye_gap, eye_z, 0.004)
        eye_root = empty(f"{name} eye {side}", centre, root)
        e = eye_size
        sclera = ball(f"{name} white {side}", (0, 0, 0), (e, e * 0.5, e * 1.1), white, eye_root, 32)
        iris_o = ball(f"{name} iris {side}", (0, 0, 0), (e * 0.60, e * 0.12, e * 0.62), iris_mat, eye_root, 24)
        pupil = ball(f"{name} pupil {side}", (0, 0, 0), (e * 0.34, e * 0.08, e * 0.36), pupil_mat, eye_root, 20)
        big = ball(f"{name} shine {side}", (0, 0, 0), (e * 0.17,) * 3, shine, eye_root, 12)
        small = ball(f"{name} shine2 {side}", (0, 0, 0), (e * 0.085,) * 3, shine, eye_root, 10)
        lid_frame = empty(f"{name} lid frame {side}", (0, 0, 0), eye_root)
        upper = cap(f"{name} lid {side}", body_mat, lid_frame, True)
        lower = cap(f"{name} lower lid {side}", body_mat, lid_frame, False)
        brow = ball(f"{name} brow {side}", (0, 0, 0), tuple(e * k for k in brow_size), brow_mat, eye_root, 20)
        lash = []
        if lashes:
            for k, (dx, rot) in enumerate(((0.92, 0.75), (1.06, 1.05))):
                lash.append(ball(f"{name} lash {side}{k}", (s * e * dx, -e * 0.30, e * (0.62 - 0.22 * k)),
                                 (e * 0.28, e * 0.05, e * 0.07), lash_mat, eye_root, 10))
                lash[-1].rotation_euler = (0, -s * rot, 0)
        eyes[side] = dict(root=eye_root, white=sclera, iris=iris_o, pupil=pupil, big=big, small=small, upper=upper,
                          lower=lower, lid_frame=lid_frame, brow=brow, lash=lash, centre=centre.copy(), size=e, s=s)
    person["eyes"] = eyes

    blush = glossy(name + " blush", "#FF8FA3", 0.8)
    person["cheeks"] = [
        ball(f"{name} cheek", surface(person, s * (eye_gap + eye_size * 1.0), eye_z - eye_size * 1.5, 0.002),
             (eye_size * 0.58, eye_size * 0.10, eye_size * 0.34), blush, root, 18)
        for s in (1, -1)
    ]

    mouth_at = surface(person, 0, eye_z - eye_size * mouth_gap, 0.010)
    person["mouth_scale"] = mouth_scale
    mouth_root = empty(name + " mouth", mouth_at, root)
    person["mouth_root"] = mouth_root
    inside = glossy(name + " mouth inside", "#3A0F1A", 0.5)
    tongue = glossy(name + " tongue", "#F0647A", 0.4)
    teeth = glossy(name + " teeth", "#FBF8F0", 0.25)
    person["open"] = ball(name + " open mouth", (0, 0, 0), (0.05, 0.012, 0.05), inside, mouth_root, 28)
    person["tongue"] = ball(name + " tongue", (0, -0.006, -0.018), (0.03, 0.008, 0.016), tongue, mouth_root, 18)
    person["teeth"] = ball(name + " teeth", (0, -0.008, 0.02), (0.03, 0.006, 0.008), teeth, mouth_root, 18)
    curve = bpy.data.curves.new(name + " line", "CURVE")
    curve.dimensions, curve.bevel_depth, curve.bevel_resolution = "3D", 0.0062, 4
    curve.use_fill_caps = True
    spline = curve.splines.new("BEZIER")
    spline.bezier_points.add(2)
    curve.materials.append(pupil_mat)
    line = bpy.data.objects.new(name + " mouth line", curve)
    bpy.context.collection.objects.link(line)
    line.parent = mouth_root
    person["line"] = line
    person["mouth_width"] = eye_gap * 0.80

    # Short arms in the body's own colour, ending in a round mitt a shade lighter.
    arm_mat = material(name + " arm", arm_color, 0.55) if arm_color else body_mat
    mitt_mat = material(name + " mitt", tint(arm_color, 1.25), 0.55) if arm_color else body_mat
    thick = person["w"] * 0.13
    person["arm_len"] = person["w"] * 0.95
    arms, paws = {}, {}
    for side in ("L", "R"):
        arm = plush.capsule(f"{name} arm {side}", thick, person["arm_len"], arm_mat, arm_mat)
        arms[side] = arm
        paws[side] = ball(f"{name} mitt {side}", (0, 0, 0), (thick * 1.25, thick * 1.25, thick * 1.05), mitt_mat, None, 24)
    person["arms"], person["paws"] = arms, paws
    person["shoulder"] = eye_z - eye_size * 3.4
    return person


def set_arm(person, side, paw):
    """Point an arm from the shoulder so its mitt lands on this world position."""
    arm = person["arms"][side]
    s = 1 if side == "L" else -1
    root = person["root"]
    local = surface(person, s * person["w"] * 0.80, person["shoulder"], -0.03)
    shoulder = root.matrix_world @ local
    paw = Vector(paw)
    direction = (paw - shoulder).normalized()
    reach = (paw - shoulder).length
    stretch = max(1.0, reach / (person["arm_len"] * 0.86))
    arm.rotation_mode = "QUATERNION"
    arm.rotation_quaternion = direction.to_track_quat("Z", "Y")
    arm.scale = (1.0, 1.0, stretch)
    arm.location = paw - direction * (person["arm_len"] * stretch / 2)
    mitt = person["paws"][side]
    mitt.rotation_mode = "QUATERNION"
    mitt.rotation_quaternion = arm.rotation_quaternion
    mitt.location = paw


def set_face(person, turn=0.0, lean=0.0, tilt=0.0, squash=0.0, shake=(0, 0, 0), wide=0.0, lid=0.0, squint=0.0,
             look=(0.0, 0.0), pupil=1.0, brow_up=0.0, brow_tilt=0.0, open_=0.0, round_=0.0, smile=0.0, blink=0.0,
             blush=1.0, hop=0.0):
    """The same numbers as `plushie.set_face`: wide, lid, squint, look, pupil,
    brow_up, brow_tilt (positive lifts the inner ends, fear), smile -1..1,
    open_ and round_ for speech, blink 0..1. hop lifts the whole body."""
    root = person["root"]
    root.rotation_euler = (lean, tilt, turn)
    root.location = person["base"] + Vector(shake) + Vector((0, 0, hop))
    root.scale = (1 + squash * 0.5, 1 + squash * 0.5, 1 - squash)

    shut = max(0.0, min(1.0, blink))
    for eye in person["eyes"].values():
        e = eye["size"]
        grow = 1 + 0.20 * wide
        eye["white"].scale = (e * grow, e * 0.5, e * 1.1 * grow)
        x = max(-1, min(1, look[0])) * 0.40 * e
        z = max(-1, min(1, look[1])) * 0.42 * e
        dome = math.sqrt(max(0.05, 1 - (x / (e * grow)) ** 2 - (z / (e * 1.1 * grow)) ** 2))
        y = -0.5 * e * dome
        eye["iris"].location = (x, y + 0.035 * e, z)
        k = max(0.55, min(1.4, pupil))
        eye["pupil"].scale = (e * 0.34 * k, e * 0.08, e * 0.36 * k)
        eye["pupil"].location = (x, y - 0.035 * e, z)
        eye["big"].location = (x - 0.20 * e, y - 0.13 * e, z + 0.24 * e)
        eye["small"].location = (x + 0.17 * e, y - 0.13 * e, z - 0.20 * e)
        for dot in (eye["big"], eye["small"]):
            dot.hide_render = shut > 0.6
        for part in (eye["iris"], eye["pupil"]):
            part.hide_render = max(lid, shut) > 0.72
        cover = max(lid, shut)
        eye["lid_frame"].scale = (e * 1.07 * grow, e * 0.5 * 1.16, e * 1.1 * 1.07 * grow)
        eye["upper"].rotation_euler = (math.radians(-58 + 6 * wide + cover * 134), 0, 0)
        eye["lower"].rotation_euler = (math.radians(66 + 4 * wide - squint * 52 - shut * 20), 0, 0)
        rise = e * (person["brow_rise"] + 0.26 * wide + 0.50 * brow_up) - 0.26 * cover * e
        at = surface(person, eye["s"] * person["eye_gap"], person["eye_z"] + rise, 0.012) - eye["centre"]
        eye["brow"].location = (0, at.y, rise)
        eye["brow"].rotation_euler = (0, eye["s"] * brow_tilt * 0.62, 0)
        for lash in eye["lash"]:
            lash.hide_render = shut > 0.6

    e0 = person["eyes"]["L"]["size"]
    for cheek in person["cheeks"]:
        cheek.scale = (e0 * 0.58 * blush, e0 * 0.10, e0 * 0.34 * blush)

    speaking = open_ > 0.06
    width = person["mouth_width"]
    k = person["mouth_scale"]
    person["open"].hide_render = not speaking
    person["tongue"].hide_render = not speaking
    person["teeth"].hide_render = not (speaking and open_ > 0.30)
    person["line"].hide_render = speaking
    if speaking:
        wide_mouth = (1.0 - 0.45 * round_) * (0.78 + 0.5 * open_) * (1 + 0.18 * max(0.0, smile))
        tall = (0.014 + 0.060 * open_) * k
        person["open"].scale = (width * 0.62 * wide_mouth * k, 0.010, tall)
        person["tongue"].location = (0, -0.007, -tall * 0.52)
        person["tongue"].scale = (width * 0.40 * wide_mouth * k, 0.007, tall * 0.36)
        person["teeth"].location = (0, -0.009, tall * 0.70)
        person["teeth"].scale = (width * 0.44 * wide_mouth * k, 0.005, tall * 0.20)
    points = person["line"].data.splines[0].bezier_points
    w = width * (0.55 + 0.16 * abs(smile)) * k
    bend = 0.034 * smile * k
    for point_, (px, pz) in zip(points, ((-w, bend), (0, -bend), (w, bend))):
        point_.co = (px, 0, pz)
        point_.handle_left_type = "AUTO"
        point_.handle_right_type = "AUTO"


# The kitchen --------------------------------------------------------------------

COUNTER = material("counter wood", "#B07A4A", 0.45)
COUNTER_EDGE = material("counter edge", "#7E5232", 0.5)
TILE = material("tile", "#2F7C7A", 0.28)
GROUT = material("grout", "#D9E4DF", 0.8)
CABINET = material("cabinet", "#21403F", 0.6)
WARM = material("under light", "#FFD49A", 0.5, 0, 9)
BLACK = material("device black", "#141418", 0.35)
ALU = material("aluminium", "#A7ABB3", 0.32, 0.8)

box("counter", (0, -0.15, -0.06), (4.2, 2.4, 0.12), COUNTER, 0.01)
box("counter front", (0, -1.36, -0.30), (4.2, 0.04, 0.48), COUNTER_EDGE, 0.006)

# Teal subway tiles on the backsplash, one row at a time so the grout reads.
WALL_Y = 1.02
box("grout wall", (0, WALL_Y + 0.02, 1.2), (4.2, 0.02, 2.6), GROUT, 0)
TW, TH = 0.30, 0.15
for r in range(int(2.4 / TH) + 1):
    off = (TW / 2) * (r % 2)
    for c in range(-8, 9):
        box("tile", (c * TW + off, WALL_Y, 0.08 + r * TH), (TW - 0.012, 0.02, TH - 0.012), TILE, 0.004)
box("upper cabinets", (0, 0.80, 2.55), (4.2, 0.50, 0.7), CABINET, 0.02)
box("under cabinet light", (0, 0.70, 2.19), (3.6, 0.03, 0.02), WARM, 0)
area("under cabinet glow", (0, 0.62, 2.12), (0, 0.6, 0), 140, 3.0, (1.0, 0.8, 0.55))

# The tablet: their wall screen.
SCREEN_W, SCREEN_H = 1.84, 1.15
SCREEN_C = Vector((0.10, 0.72, 1.18))
SCREEN_TILT = math.radians(8)
TABLET = empty("tablet", SCREEN_C)
TABLET.rotation_euler = (SCREEN_TILT, 0, 0)
box("tablet body", (0, 0.022, 0), (SCREEN_W + 0.09, 0.03, SCREEN_H + 0.09), BLACK, 0.02, parent=TABLET)
PANEL = material("screen glass", "#0B1220", 0.2, 0, 0.6)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0.004, 0), rotation=(math.pi / 2, 0, 0))
SCREEN_PLANE = bpy.context.object
SCREEN_PLANE.name = "screen"
SCREEN_PLANE.scale = (SCREEN_W, SCREEN_H, 1)
SCREEN_PLANE.data.materials.append(PANEL)
SCREEN_PLANE.parent = TABLET
# A folding stand behind it.
box("stand leg", (SCREEN_C.x, 0.95, 0.30), (0.5, 0.03, 0.62), ALU, 0.01, rot=(math.radians(-22), 0, 0))
box("stand lip", (SCREEN_C.x, 0.66, 0.60), (1.0, 0.10, 0.03), ALU, 0.01)
SCREEN_LIGHT = area("screen light", (SCREEN_C.x, 0.45, 1.15), (0, -1.5, 0.4), 60, 1.6, (0.75, 0.85, 1.0))

# The cookbook desk.
BOOK_TOP = 0.17
COVER = material("book cover", "#7A2E2A", 0.55)
PAGES = material("book pages", "#F1E6CF", 0.8)
box("book cover", (0, -0.42, BOOK_TOP / 2), (1.46, 0.42, BOOK_TOP), COVER, 0.012)
box("book pages", (0, -0.425, BOOK_TOP / 2), (1.43, 0.43, BOOK_TOP - 0.025), PAGES, 0.004)

# Egg's keyboard on the book.
KEYBOARD = empty("keyboard", (-0.28, -0.355, BOOK_TOP))
KEY_MAT = material("key", "#EDEBE6", 0.45)
box("keyboard base", (0, 0, 0.008), (0.44, 0.15, 0.016), material("keyboard base", "#BFC3CA", 0.35, 0.6), 0.006, parent=KEYBOARD)
KEYS = []
for r in range(4):
    for c in range(11):
        k = box("key", (-0.19 + c * 0.038, 0.048 - r * 0.033, 0.021), (0.031, 0.027, 0.012), KEY_MAT, 0.003, parent=KEYBOARD)
        KEYS.append(k)
ENTER = box("enter", (0.21, 0.0, 0.021), (0.034, 0.06, 0.012), material("enter", "#D8D4CC", 0.45), 0.003, parent=KEYBOARD)
ENTER_HOME = ENTER.location.copy()

# Potato's mug.
MUG = empty("mug", (0.50, -0.30, BOOK_TOP + 0.065))
mug_mat = material("mug", "#3E6FB0", 0.35)
cylinder("mug wall", (0, 0, 0), 0.055, 0.13, mug_mat, parent=MUG, vertices=40)
cylinder("tea", (0, 0, 0.061), 0.049, 0.008, material("tea", "#7A4A1E", 0.15), parent=MUG, vertices=40)
bpy.ops.mesh.primitive_torus_add(major_radius=0.035, minor_radius=0.010, location=(0.064, 0, 0), rotation=(math.pi / 2, 0, 0))
o = bpy.context.object
o.name, o.parent = "mug handle", MUG
o.data.materials.append(mug_mat)

# The receipt printer at the right end of the book, and its paper.
PRINTER = empty("printer", (0.62, -0.53, BOOK_TOP))
box("printer body", (0, 0, 0.045), (0.16, 0.14, 0.09), material("printer", "#E8E6E1", 0.4), 0.012, parent=PRINTER)
box("printer slot", (0, -0.02, 0.091), (0.11, 0.012, 0.004), BLACK, 0.001, parent=PRINTER)
RECEIPT_MAT = material("receipt", "#FBF9F4", 0.7)
RECEIPT = box("receipt", (0, 0, 0), (0.095, 0.002, 1.0), RECEIPT_MAT, 0)
RECEIPT.parent = PRINTER
RECEIPT_INK = material("receipt ink", "#55525A", 0.6)
RECEIPT_LINES = []
for i in range(14):
    w = 0.07 if i % 3 else 0.05
    ln = box(f"receipt line {i}", (0, 0, 0), (w, 0.001, 0.006), RECEIPT_INK, 0)
    ln.parent = PRINTER
    RECEIPT_LINES.append(ln)


def receipt(length):
    """Paper out of the printer, in metres. It rises from the slot and leans back."""
    length = max(0.0, length)
    RECEIPT.hide_render = length < 0.004
    RECEIPT.scale = (1, 1, max(length, 0.001))
    RECEIPT.location = (0, -0.02, 0.092 + length / 2)
    RECEIPT.rotation_euler = (math.radians(-10), 0, 0)
    for i, ln in enumerate(RECEIPT_LINES):
        z = 0.012 + i * 0.016
        ln.hide_render = z > length - 0.008
        ln.location = (-(0.07 - ln.dimensions.x) / 2 * 0, -0.0215 + z * math.sin(math.radians(10)) * 0, 0.092 + length - z)
        ln.rotation_euler = (math.radians(-10), 0, 0)


# The stock: shoe boxes on the counter in front of the book.
KRAFT = material("kraft box", "#B98B57", 0.75)
KRAFT_LID = material("kraft lid", "#A97B49", 0.7)
NIKE = material("black box", "#1C1C22", 0.5)
NIKE_LID = material("black lid", "#2A2A31", 0.45)
TAG_WHITE = (0.93, 0.92, 0.89, 1)
TAG_ORANGE = rgb("#FF7A33")
STRING = material("tag string", "#3A3530", 0.6)
BOX_W, BOX_H, BOX_D = 0.105, 0.062, 0.075
COLS, LAYERS = 12, 2
NIKE_BOXES = {(2, 0), (7, 0), (10, 1), (4, 1)}
BOXES = []  # (root, tag, tag material, is_nike, column)
for layer in range(LAYERS):
    for c in range(COLS):
        nike = (c, layer) in NIKE_BOXES
        x = -0.66 + c * (BOX_W + 0.012) + (0.03 if layer else 0)
        y = -0.88 + (0.06 if layer else 0)
        z = layer * (BOX_H + 0.004)
        rootb = empty(f"shoebox {layer} {c}", (x, y, z))
        box("shoebox", (0, 0, BOX_H / 2), (BOX_W, BOX_D, BOX_H), NIKE if nike else KRAFT, 0.004, parent=rootb)
        box("shoebox lid", (0, 0, BOX_H - 0.008), (BOX_W + 0.006, BOX_D + 0.006, 0.018), NIKE_LID if nike else KRAFT_LID, 0.004, parent=rootb)
        tag_root = empty("tag pivot", (0.018, -BOX_D / 2 - 0.004, BOX_H - 0.010), rootb)
        tag_mat = material(f"tag {layer} {c}", "#EDEBE3", 0.6)
        tag = box("tag", (0, 0, -0.030), (0.046, 0.003, 0.052), tag_mat, 0.004, parent=tag_root)
        box("tag string", (0, 0, 0.002), (0.003, 0.002, 0.012), STRING, 0, parent=tag_root)
        BOXES.append((rootb, tag_root, tag_mat, nike, c, layer))

# Two tote bags on a hook stand: the black one is Nike.
BAG_STAND = empty("bag stand", (0.86, -0.86, 0))
box("bag post", (0, 0.03, 0.12), (0.012, 0.012, 0.24), ALU, 0.003, parent=BAG_STAND)
box("bag arm", (0.0, 0.03, 0.235), (0.16, 0.012, 0.012), ALU, 0.003, parent=BAG_STAND)
BAGS = []
for i, (dx, nike) in enumerate(((-0.05, True), (0.05, False))):
    broot = empty(f"bag {i}", (dx, 0.03, 0.235), BAG_STAND)
    mat = NIKE if nike else material("canvas bag", "#D8CBB0", 0.85)
    box("bag body", (0, 0, -0.10), (0.075, 0.025, 0.09), mat, 0.006, parent=broot)
    box("bag strap", (0, 0, -0.035), (0.04, 0.008, 0.05), mat, 0.003, parent=broot)
    tag_root = empty("bag tag pivot", (0.02, -0.016, -0.06), broot)
    tag_mat = material(f"bag tag {i}", "#EDEBE3", 0.6)
    box("tag", (0, 0, -0.02), (0.028, 0.003, 0.034), tag_mat, 0.003, parent=tag_root)
    BAGS.append((broot, tag_root, tag_mat, nike))


def set_tag(tag_root, tag_mat, k, flip):
    """k 0..1 from white to the orange of a halved price; flip 0..1 swings the tag once as it changes."""
    col = [TAG_WHITE[i] + (TAG_ORANGE[i] - TAG_WHITE[i]) * k for i in range(3)] + [1]
    p = tag_mat.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = col
    p.inputs["Emission Color"].default_value = col
    p.inputs["Emission Strength"].default_value = 0.6 * k
    tag_root.rotation_euler = (-0.55 * math.sin(math.pi * flip), 0, 0)


# Props at the edges: an egg carton for her, a sack for him, a pot of basil.
CARTON = material("carton", "#C9BBA0", 0.9)
carton = empty("carton", (-1.15, -0.10, 0))
box("carton tray", (0, 0, 0.04), (0.42, 0.24, 0.08), CARTON, 0.02, parent=carton)
for i in range(3):
    ball(f"carton egg {i}", (-0.12 + i * 0.12, 0.0, 0.11), (0.05, 0.05, 0.066), shell(f"carton egg {i}", "#E9D8BF"), carton, 24)
box("carton lid", (0, 0.20, 0.17), (0.42, 0.04, 0.26), CARTON, 0.02, rot=(math.radians(-20), 0, 0), parent=carton)
SACK = material("sack", "#9A7E55", 0.95)
sack = empty("sack", (1.18, -0.05, 0))
ball("sack body", (0, 0, 0.2), (0.22, 0.18, 0.22), SACK, sack, 24)
ball("sack neck", (0, 0, 0.41), (0.09, 0.08, 0.05), SACK, sack, 16)
pot = empty("basil", (-0.95, 0.62, 0))
cylinder("pot", (0, 0, 0.09), 0.09, 0.18, material("terracotta", "#B5603F", 0.7), parent=pot)
LEAF = material("basil leaf", "#4F8F3A", 0.5)
rng = random.Random(4)
for i in range(16):
    a = i * 2.4
    rr = rng.uniform(0.02, 0.09)
    ball("leaf", (rr * math.cos(a), rr * math.sin(a), 0.2 + rng.uniform(0, 0.16)), (0.04, 0.012, 0.025), LEAF, pot, 12).rotation_euler = (
        0.5 * math.sin(a), 0.3, a)


# The cast ------------------------------------------------------------------------

EGG_H, EGG_W = 0.60, 0.205
egg = build(
    "Egg", (-0.30, -0.06, 0), shell("Egg shell", "#F4EEE3"), egg_profile(EGG_H, EGG_W, 0.0), 0.94,
    eye_z=0.385, eye_gap=0.068, eye_size=0.040, iris="#3F6FA8", brow_color="#5B4030", lashes=True,
    brow_rise=1.55, brow_size=(0.85, 0.22, 0.16), arm_color="#EFE6D6",
)


def potato_bumps(v, r):
    n = noise.noise(Vector((v.x * 5.0, v.y * 5.0, v.z * 4.0)))
    n2 = noise.noise(Vector((v.x * 11.0 + 3, v.y * 11.0, v.z * 9.0)))
    # Smoother across the face, so the eyes and mouth sit on it cleanly.
    face = math.exp(-((v.x / 0.16) ** 2 + ((v.z - 0.30) / 0.14) ** 2)) * (1 if v.y < 0 else 0)
    k = (0.050 * n + 0.012 * n2) * (1 - 0.8 * face)
    return v + v.normalized() * 0 + Vector((v.x, v.y, 0)).normalized() * k * r / 0.25 if r > 0.02 else v


POT_H, POT_W = 0.50, 0.25
potato = build(
    "Potato", (0.27, -0.06, 0), skin("Potato skin", "#B88A55"), potato_profile(POT_H, POT_W, 0.0), 0.80,
    eye_z=0.315, eye_gap=0.075, eye_size=0.040, iris="#4A6B3A", brow_color="#3A2616", bumps=potato_bumps,
    brow_rise=1.95, brow_size=(1.0, 0.30, 0.25), arm_color="#A87C4B",
)

# Egg's pink bow, on the top of her shell, a little to one side.
BOW_MAT = glossy("bow", "#E2557A", 0.35)
BOW = empty("bow", surface(egg, 0.075, EGG_H - 0.075, 0.004), egg["root"])
BOW.rotation_euler = (math.radians(-25), math.radians(-30), 0)
ball("bow knot", (0, 0, 0), (0.016, 0.014, 0.016), glossy("bow knot", "#C8406A", 0.35), BOW, 18)
for s in (1, -1):
    loop = ball("bow loop", (s * 0.040, 0.004, 0.0), (0.036, 0.012, 0.024), BOW_MAT, BOW, 20)
    loop.rotation_euler = (0, -s * 0.45, 0)
    tail = ball("bow tail", (s * 0.016, 0.004, -0.030), (0.010, 0.008, 0.024), BOW_MAT, BOW, 14)
    tail.rotation_euler = (0, s * 0.35, 0)

# Potato's round glasses and his sprout.
rim = glossy("glasses rim", "#1A1410", 0.25)
lens_mat = bpy.data.materials.new("lens")
lens_mat.use_nodes = True
lp = lens_mat.node_tree.nodes["Principled BSDF"]
lp.inputs["Base Color"].default_value = (0.85, 0.92, 1.0, 1)
lp.inputs["Roughness"].default_value = 0.04
lp.inputs["Alpha"].default_value = 0.08
if hasattr(lens_mat, "surface_render_method"):
    lens_mat.surface_render_method = "BLENDED"
GLASSES = empty("glasses", (0, 0, 0), potato["root"])
for s in (1, -1):
    c = surface(potato, s * 0.075, 0.315, 0.035)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.058, minor_radius=0.0075, major_segments=48, minor_segments=12, location=c,
                                     rotation=(math.pi / 2, 0, 0))
    o = bpy.context.object
    o.name, o.parent = "glasses rim", GLASSES
    o.data.materials.append(rim)
    for p in o.data.polygons:
        p.use_smooth = True
    cylinder("lens", c, 0.055, 0.003, lens_mat, (math.pi / 2, 0, 0), GLASSES, 40)
cylinder("glasses bridge", surface(potato, 0, 0.325, 0.04), 0.0075, 0.04, rim, (0, math.pi / 2, 0), GLASSES, 10)
SPROUT = empty("sprout", surface(potato, 0.03, POT_H - 0.03, -0.01) + Vector((0, 0.08, 0)), potato["root"])
STEM = material("sprout stem", "#7FA650", 0.5)
cylinder("sprout stem", (0, 0, 0.035), 0.006, 0.07, STEM, parent=SPROUT, vertices=12)
for s in (1, -1):
    ball("sprout leaf", (s * 0.025, 0, 0.075), (0.028, 0.008, 0.014), material("sprout leaf", "#8CC152", 0.45), SPROUT, 14).rotation_euler = (
        0, s * 0.5, 0)

# Light ----------------------------------------------------------------------------

KEY = area("key", (-1.4, -2.2, 1.9), (0, -0.1, 0.4), 260, 1.6, (1.0, 0.86, 0.72))
FILL = area("fill", (1.8, -1.8, 1.0), (0, 0, 0.4), 90, 2.0, (0.7, 0.82, 1.0))
RIM = area("rim", (0.0, 0.5, 1.2), (0, -0.2, 0.3), 60, 1.2, (0.55, 0.95, 0.9))
point("window glow", (1.6, 0.6, 1.4), 40, (0.45, 0.6, 1.0), 0.6)

bpy.context.view_layer.update()

cam = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
bpy.context.collection.objects.link(cam)
cam.data.sensor_fit, cam.data.sensor_height = "VERTICAL", 36
cam.data.dof.use_dof = True
cam.data.clip_start = 0.02
scene.camera = cam


def aim(loc, at, lens, fstop, focus):
    loc, at = Vector(loc), Vector(at)
    cam.location = loc
    cam.rotation_euler = (at - loc).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    cam.data.dof.aperture_fstop = fstop
    cam.data.dof.focus_distance = (Vector(focus) - loc).length


def look_still():
    set_face(egg, turn=0.30, wide=0.9, brow_up=0.7, brow_tilt=0.8, open_=0.55, round_=0.3, look=(0.0, -0.05), pupil=0.85)
    set_arm(egg, "L", Vector((-0.20, -0.40, 0.30)))
    set_arm(egg, "R", Vector((-0.55, -0.38, 0.30)))
    set_face(potato, turn=-0.35, lid=0.2, brow_up=0.1, look=(-0.5, 0.1), smile=0.1)
    set_arm(potato, "L", Vector((0.62, -0.40, 0.21)))
    set_arm(potato, "R", Vector((0.18, -0.40, 0.21)))
    for rootb, tag_root, tag_mat, nike, c, layer in BOXES:
        set_tag(tag_root, tag_mat, 1.0, 0.0)
    for broot, tag_root, tag_mat, nike in BAGS:
        set_tag(tag_root, tag_mat, 1.0 if nike else 0.0, 0.0)
    receipt(0.22)
    bpy.context.view_layer.update()


if __name__ == "__main__":
    look_still()
    shots = {
        "wide": ((0.0, -3.05, 0.95), (0.0, 0.0, 0.80), 34, 6.0, (0, -0.1, 0.4)),
        "egg": ((-0.20, -1.35, 0.45), (-0.36, 0.0, 0.38), 50, 2.8, (-0.36, -0.15, 0.40)),
        "potato": ((0.25, -1.35, 0.42), (0.40, 0.0, 0.33), 50, 2.8, (0.40, -0.15, 0.33)),
    }
    for name in os.environ.get("STILLS", "wide,egg,potato").split(","):
        aim(*shots[name])
        scene.render.filepath = os.path.join(OUT, f"pantry-{name}.png")
        bpy.ops.render.render(write_still=True)
        print("RENDERED", name, flush=True)
