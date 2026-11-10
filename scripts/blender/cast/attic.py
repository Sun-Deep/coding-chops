"""The bath attic: the set and cast for Days Since Last Incident from VR65 on.

A capybara senior who never leaves his wooden hot tub, an orange on his head
and a rubber duck in the water. A hamster junior perched on a stack of books
beside him. A projector on the rafters throws the terminal through the steam
onto a pull-down screen over a round window with rain behind it.

Vertical only, 1080 x 1920. The series is not cut for a horizontal frame.

Usage:
    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup \
        -P scripts/blender/cast/attic.py
"""
import math
import os
import random
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "no-where"))
sys.path.insert(0, HERE)
import plush  # noqa: E402
from kit import area, blob, box, cone, cylinder, gradient, leaves, material, point, rgb, text  # noqa: E402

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
for prop, value in (("use_raytracing", False), ("volumetric_samples", 96), ("volumetric_end", 14.0), ("volumetric_tile_size", "4")):
    if hasattr(ee, prop):
        setattr(ee, prop, value)
world = bpy.data.worlds.new("attic")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.20, 0.22, 0.32, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.22
scene.world = world

MONO = bpy.data.fonts.load("/System/Library/Fonts/Menlo.ttc")
SANS = bpy.data.fonts.load("/System/Library/Fonts/Supplemental/Arial Bold.ttf")

WOOD = material("wall", "#946148", 0.85)
BEAM = material("beam", "#3A2419", 0.55)
BRASS = material("brass", "#D9A441", 0.3, 0.8)


def volume(name, loc, size, density, color="#FFFFFF", noise_scale=0.0, falloff=False):
    """A box of haze. With noise and falloff it is a soft cloud of steam."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name, o.scale = name, size
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    out = n.new("ShaderNodeOutputMaterial")
    vol = n.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = rgb(color)
    l.new(vol.outputs[0], out.inputs["Volume"])
    amount = n.new("ShaderNodeMath")
    amount.operation = "MULTIPLY"
    amount.inputs[1].default_value = density
    l.new(amount.outputs[0], vol.inputs["Density"])
    if not noise_scale:
        amount.inputs[0].default_value = 1.0
    else:
        coord = n.new("ShaderNodeTexCoord")
        noise = n.new("ShaderNodeTexNoise")
        noise.name = "noise"
        noise.noise_dimensions = "4D"
        noise.inputs["Scale"].default_value = noise_scale
        noise.inputs["Detail"].default_value = 6
        ramp = n.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.48
        ramp.color_ramp.elements[1].position = 0.78
        l.new(coord.outputs["Object"], noise.inputs["Vector"])
        l.new(noise.outputs["Fac"], ramp.inputs["Fac"])
        shape = ramp.outputs["Color"]
        if falloff:
            grad = n.new("ShaderNodeTexGradient")
            grad.gradient_type = "SPHERICAL"
            mul = n.new("ShaderNodeMath")
            mul.operation = "MULTIPLY"
            l.new(coord.outputs["Object"], grad.inputs["Vector"])
            l.new(ramp.outputs["Color"], mul.inputs[0])
            l.new(grad.outputs["Fac"], mul.inputs[1])
            shape = mul.outputs[0]
        l.new(shape, amount.inputs[0])
    o.data.materials.append(m)
    return o


def spot(name, loc, at, energy, color, size, blend):
    d = bpy.data.lights.new(name, "SPOT")
    d.energy, d.color, d.spot_size, d.spot_blend = energy, color, size, blend
    d.shadow_soft_size = 0.03
    o = bpy.data.objects.new(name, d)
    bpy.context.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


# The room --------------------------------------------------------------------

# Floorboards, warm and a little uneven, and a round rug under the tub.
rng = random.Random(11)
planks = [material(f"plank {i}", c, 0.6) for i, c in enumerate(("#5A3A2A", "#634030", "#523426"))]
for i in range(-14, 14):
    box("plank", (0, i * 0.2 + 0.1, -0.02), (12, 0.19, 0.04), planks[rng.randrange(3)], 0.004)
cylinder("rug", (0.45, -0.05, 0.005), 1.05, 0.012, material("rug", "#B5523B", 0.95), vertices=96)
cylinder("rug ring", (0.45, -0.05, 0.007), 0.92, 0.012, material("rug ring", "#E3A04A", 0.95), vertices=96)
cylinder("rug centre", (0.45, -0.05, 0.009), 0.82, 0.012, material("rug centre", "#B5523B", 0.95), vertices=96)

# Back wall with the round window cut through it.
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 1.75, 2.6), rotation=(math.pi / 2, 0, 0))
back = bpy.context.object
back.name, back.scale = "back wall", (14, 8, 1)
back.data.materials.append(WOOD)
cutter = cylinder("window cutter", (0, 1.75, 2.35), 1.5, 1.0, WOOD, rot=(math.pi / 2, 0, 0), vertices=128)
cutter.hide_render = True
hole = back.modifiers.new("window", "BOOLEAN")
hole.object = cutter
solid = back.modifiers.new("thick", "SOLIDIFY")
solid.thickness = 0.12
back.modifiers.move(1, 0)
bpy.ops.mesh.primitive_torus_add(major_radius=1.53, minor_radius=0.075, major_segments=128, minor_segments=16, location=(0, 1.70, 2.35), rotation=(math.pi / 2, 0, 0))
ring = bpy.context.object
ring.name = "window ring"
ring.data.materials.append(BEAM)
for p in ring.data.polygons:
    p.use_smooth = True
for rot in (0, math.pi / 2):
    box("mullion", (0, 1.72, 2.35), (3.0, 0.05, 0.05), BEAM, 0.01, rot=(0, rot, 0))
box("sill", (0, 1.62, 0.84), (1.4, 0.24, 0.06), BEAM, 0.01)

# Outside: a rainy blue night over roofs with a few lit windows.
sky = gradient("rain sky", [(0.0, "#3A6A98"), (0.35, "#26467A"), (0.7, "#1C2C5C"), (1.0, "#121A3E")], -2.3, 2.2, "Y", 1.5)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 7.0, 2.8), rotation=(math.pi / 2, 0, 0))
o = bpy.context.object
o.name, o.scale = "sky", (24, 12, 1)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
o.data.materials.append(sky)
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
RAIN = []
for i in range(300):
    RAIN.append(box("rain", (rng.uniform(-1.7, 1.7), rng.uniform(2.2, 3.6), rng.uniform(0.8, 4.0)), (0.004, 0.004, rng.uniform(0.10, 0.22)), rain, 0, rot=(0, 0.12, 0)))

# Sloped rafters, so it reads as an attic in the wide shot.
for s in (-1, 1):
    for y in (-2.4, -1.0, 0.4, 1.5):
        box("rafter", (s * 2.4, y, 3.9), (0.16, 0.18, 3.8), BEAM, 0.01, rot=(0, -s * 0.85, 0))
    bpy.ops.mesh.primitive_plane_add(size=1, location=(s * 2.48, -0.5, 3.95), rotation=(0, -s * 0.85 + math.pi / 2, 0))
    o = bpy.context.object
    o.name, o.scale = "roof", (4.0, 5.0, 1)
    o.data.materials.append(WOOD)
box("ridge", (0, -0.5, 5.35), (0.2, 5.0, 0.18), BEAM, 0.01)

# The pull-down screen, hung in front of the lower half of the window.
SCREEN = Vector((-0.05, 1.12, 2.12))
SW, SH = 1.78, 0.92
cylinder("roller", SCREEN + Vector((0, 0, SH / 2 + 0.07)), 0.045, SW + 0.24, material("roller", "#2B2D36", 0.4, 0.3), rot=(0, math.pi / 2, 0))
box("screen cloth", SCREEN + Vector((0, 0.01, 0.02)), (SW + 0.12, 0.008, SH + 0.14), material("cloth", "#EDEBE5", 0.9), 0)
box("screen image", SCREEN - Vector((0, 0.002, 0)), (SW, 0.006, SH), material("projection", "#141A3A", 0.9, 0, 0.6), 0)
box("bottom bar", SCREEN + Vector((0, 0, -SH / 2 - 0.08)), (SW + 0.16, 0.03, 0.03), material("bar", "#2B2D36", 0.4, 0.3), 0.008)
cord = material("cord", "#1B1414", 0.6)
for sx in (-0.75, 0.75):
    box("hanger", SCREEN + Vector((sx, 0, SH / 2 + 0.45)), (0.01, 0.01, 0.7), cord, 0)
box("pull cord", SCREEN + Vector((0.6, -0.01, -SH / 2 - 0.2)), (0.006, 0.006, 0.22), cord, 0)
ink = material("term", "#F2F4F0", 0.4, 0, 3.6)
dim = material("term dim", "#9FB0D9", 0.4, 0, 1.8)
LINE_OBJS = []
for i, line in enumerate(("> git push --force", " + 7e70522...6dfa5f9", "   main -> main (forced update)", "> _")):
    glow = material(f"term {i}", "#F2F4F0" if i != 1 else "#9FB0D9", 0.4, 0, 3.6 if i != 1 else 1.8)
    LINE_OBJS.append(text(f"line {i}", line, SCREEN + Vector((-0.78, -0.012, 0.25 - i * 0.165)), 0.09, glow, MONO))

# The projector, hung from a rafter in front of them, and its beam.
PROJECTOR = Vector((0.0, -1.7, 3.25))
proj = box("projector", PROJECTOR, (0.32, 0.26, 0.11), material("projector", "#E9E4DA", 0.5), 0.02)
cylinder("lens", PROJECTOR + Vector((0, 0.14, 0)), 0.04, 0.05, material("lens", "#111214", 0.1), rot=(math.pi / 2, 0, 0))
box("mount", PROJECTOR + Vector((0, 0, 0.3)), (0.02, 0.02, 0.5), cord, 0)
spot("projector beam", PROJECTOR + Vector((0, 0.2, 0)), SCREEN, 260, (0.85, 0.9, 1.0), 0.42, 0.25)

# A brass pendant over the hamster, the warm centre of the left half.
LAMP = Vector((-0.95, -0.15, 2.95))
box("lamp cord", LAMP + Vector((0, 0, 0.75)), (0.012, 0.012, 1.4), cord, 0)
cone("lamp shade", LAMP + Vector((0, 0, 0.1)), 0.24, 0.05, 0.2, BRASS, vertices=48)
blob("lamp bulb", LAMP, (0.06, 0.06, 0.06), material("bulb", "#FFD9A0", 0.5, 0, 25))
point("lamp", LAMP - Vector((0, 0, 0.08)), 110, (1.0, 0.72, 0.45), 0.12)

# The hot tub: a wooden barrel tub, steam coming off it.
TUB = Vector((0.45, 0.0, 0.0))
TUB_R, TUB_H = 0.62, 0.74
staves = [material(f"stave {i}", c, 0.55) for i, c in enumerate(("#C98A52", "#BD7F49", "#D3955C"))]
for i in range(44):
    a = i * math.tau / 44
    box(
        "stave",
        TUB + Vector((TUB_R * math.cos(a), TUB_R * math.sin(a), TUB_H / 2)),
        (0.05, TUB_R * math.tau / 44 + 0.004, TUB_H),
        staves[i % 3],
        0.006,
        rot=(0, 0, a),
    )
for z in (0.14, 0.58):
    bpy.ops.mesh.primitive_torus_add(major_radius=TUB_R + 0.028, minor_radius=0.016, major_segments=96, minor_segments=8, location=TUB + Vector((0, 0, z)))
    band = bpy.context.object
    band.name = "band"
    band.data.materials.append(material("band", "#3A3330", 0.35, 0.7))
WATER_Z = 0.64
water = material("water", "#4FB6B0", 0.04)
water.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = rgb("#7FE0D6")
water.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.25
cylinder("water", TUB + Vector((0, 0, WATER_Z)), TUB_R - 0.02, 0.02, water, vertices=96)
STEAM = volume("steam", TUB + Vector((0.12, -0.12, 1.12)), (1.4, 1.1, 1.0), 2.0, "#FFF4EA", noise_scale=2.2, falloff=True)

# The duck, floating in front of him.
DUCK = TUB + Vector((-0.30, -0.30, WATER_Z + 0.02))
yellow = material("duck", "#F7C531", 0.35)
DUCK_ROOT = bpy.data.objects.new("duck", None)
bpy.context.collection.objects.link(DUCK_ROOT)
DUCK_ROOT.location = DUCK
blob("duck body", (0, 0, 0), (0.075, 0.06, 0.05), yellow, parent=DUCK_ROOT)
blob("duck head", (0.035, -0.01, 0.07), (0.042, 0.042, 0.042), yellow, parent=DUCK_ROOT)
cone("duck beak", (0.035, -0.055, 0.065), 0.018, 0.0, 0.035, material("beak", "#EE7A22", 0.4), rot=(math.pi / 2, 0, 0), parent=DUCK_ROOT)
for s in (1, -1):
    blob("duck eye", (0.035 + s * 0.02, -0.035, 0.085), (0.007, 0.004, 0.008), material("duck eye", "#14110F", 0.2), parent=DUCK_ROOT)

# His laptop, on a stool beside the tub, turned to face him.
# Rim height, so his paw reaches the keys without leaving the water.
STOOL = TUB + Vector((0.88, -0.24, 0))
cylinder("stool", STOOL + Vector((0, 0, 0.70)), 0.2, 0.04, staves[0])
for a in (0.4, 2.5, 4.6):
    box("stool leg", STOOL + Vector((0.13 * math.cos(a), 0.13 * math.sin(a), 0.34)), (0.035, 0.035, 0.68), staves[1], 0.005)
laptop = bpy.data.objects.new("laptop", None)
bpy.context.collection.objects.link(laptop)
laptop.location = STOOL + Vector((0, 0, 0.73))
LAPTOP = laptop
laptop.rotation_euler = (0, 0, 2.3)
box("laptop base", (0, 0, 0.008), (0.30, 0.21, 0.014), material("alu", "#C8C7C2", 0.35, 0.6), 0.004, parent=laptop)
box("laptop lid", (0, 0.11, 0.105), (0.30, 0.01, 0.2), material("alu2", "#C8C7C2", 0.35, 0.6), 0.004, rot=(-0.25, 0, 0), parent=laptop)
box("laptop glow", (0, 0.103, 0.105), (0.27, 0.004, 0.17), material("laptop screen", "#9FC2FF", 0.5, 0, 2.0), 0, rot=(-0.25, 0, 0), parent=laptop)

# Her perch: a stack of fat books, and the days sign leaning on the tub.
PERCH = Vector((-0.62, -0.08, 0))
book_colors = ("#2F8F9D", "#D94F3D", "#F1B33C", "#7B5AC6")
z = 0
for i, (c, h) in enumerate(zip(book_colors, (0.13, 0.11, 0.12, 0.10))):
    box("book", PERCH + Vector((0.02 * (i % 2), 0, z + h / 2)), (0.62 - 0.03 * i, 0.46, h), material(f"book {i}", c, 0.7), 0.012, rot=(0, 0, 0.06 * (i % 2 - 0.5)))
    box("pages", PERCH + Vector((0.02 * (i % 2), -0.005, z + h / 2)), (0.6 - 0.03 * i, 0.47, h * 0.8), material("pages", "#F2E7CF", 0.8), 0.006, rot=(0, 0, 0.06 * (i % 2 - 0.5)))
    z += h
PERCH_TOP = z

SIGN = TUB + Vector((-0.02, -TUB_R - 0.06, 0.26))
sign = bpy.data.objects.new("sign", None)
bpy.context.collection.objects.link(sign)
sign.location = SIGN
sign.rotation_euler = (-0.06, 0, 0)
for sx in (-0.16, 0.16):
    box("sign string", SIGN + Vector((sx, 0.02, 0.5)), (0.006, 0.006, 0.12), cord, 0)
box("sign board", (0, 0, 0.22), (0.46, 0.03, 0.40), material("sign", "#F2E7CF", 0.7), 0.012, parent=sign)
box("sign frame", (0, 0.005, 0.22), (0.50, 0.03, 0.44), BEAM, 0.012, parent=sign)
sign_ink = material("sign ink", "#231A15", 0.6)
for i, line in enumerate(("DAYS SINCE", "LAST INCIDENT")):
    t = text("sign text", line, (0, -0.02, 0.36 - i * 0.05), 0.04, sign_ink, SANS, "CENTER")
    t.parent = sign
box("sign tile", (0, -0.018, 0.14), (0.13, 0.01, 0.15), material("tile", "#FFFDF5", 0.5), 0.006, parent=sign)
t = text("sign number", "1", (0, -0.026, 0.085), 0.12, sign_ink, SANS, "CENTER")
t.parent = sign

# At the edges and soft: a plant on the right, a crate and a candle on the left.
cylinder("pot", (1.75, 0.2, 0.18), 0.17, 0.36, material("pot", "#D0683B", 0.6))
leaves(1.75, 0.2, 0.40, 26, 0.42, 0.8, 3, [material("leaf", "#3E9A5B", 0.6), material("leaf2", "#2E7D52", 0.6)], 0.2)
box("crate", (-1.55, 0.25, 0.2), (0.5, 0.4, 0.4), staves[1], 0.01)
cylinder("candle", (-1.48, 0.25, 0.47), 0.045, 0.14, material("wax", "#F4E6CC", 0.6))
FLAME = blob("flame", (-1.48, 0.25, 0.575), (0.016, 0.016, 0.035), material("flame", "#FFB347", 0.5, 0, 30))
CANDLE = point("candle light", (-1.48, 0.2, 0.6), 8, (1.0, 0.6, 0.3), 0.05)

# Light: warm from the front, cool rain light behind them as a rim.
area("key", (-0.6, -3.8, 2.6), (0, 0, 1.0), 230, 3.2, (1.0, 0.84, 0.68))
area("warm fill", (1.2, -2.5, 0.6), (0.3, 0, 0.9), 60, 2.0, (1.0, 0.62, 0.40))
area("rim left", (-1.5, 1.3, 2.1), (-0.6, 0, 1.0), 120, 1.3, (0.55, 0.72, 1.0))
area("rim right", (1.8, 1.3, 2.1), (0.45, 0, 1.0), 140, 1.3, (0.55, 0.72, 1.0))
point("tub glow", TUB + Vector((0, -0.1, WATER_Z + 0.25)), 25, (1.0, 0.8, 0.6), 0.3)


# The cast ----------------------------------------------------------------------

plush.BODY_FUR = 0.050

# Junior: a golden hamster, quick and scared.
jr = plush.build("hamster", tuple(PERCH + Vector((0.0, 0.02, PERCH_TOP))), "#F0A955", 0.30, 0.78, 0.27, 0.55, 0.10, 0.060, flare=0.18, mouth_gap=2.1)
pink = plush.glossy("ear pink", "#F79AA8", 0.7)
for s in (1, -1):
    ear = blob("ear", (s * 0.17, 0.0, 0.75), (0.078, 0.032, 0.078), plush.fabric("ear", "#E0923F"), parent=jr["root"])
    ear.rotation_euler = (0, s * 0.3, 0)
    blob("ear inside", (s * 0.17, -0.028, 0.75), (0.05, 0.011, 0.05), pink, parent=jr["root"])
blob("nose", plush.surface(jr, 0, 0.48, 0.022), (0.016, 0.011, 0.012), pink, parent=jr["root"])

# Senior: a capybara who never leaves the tub, with an orange on his head.
sr = plush.build("capybara", tuple(TUB + Vector((0.0, 0.06, 0.22))), "#A9714A", 0.44, 1.08, 0.40, 0.84, 0.165, 0.052, flare=0.10, mouth_gap=4.6, mouth_scale=1.0)
muzzle = plush.fabric("muzzle", "#93603F")
snout = blob("snout", plush.surface(sr, 0, 0.62, -0.16), (0.24, 0.24, 0.15), muzzle, parent=sr["root"], segments=40)
snout.data.materials.append(bpy.data.materials["capybara fur"])
plush.fur(snout, 0.02, 8000, children=4, clump=0.2)
slit = plush.glossy("nostril", "#2A170E", 0.4)
for s in (1, -1):
    blob("nostril", snout.location + Vector((s * 0.055, -0.215, 0.065)), (0.024, 0.008, 0.009), slit, (0, s * 0.5, 0), sr["root"])
    blob("ear", (s * 0.31, 0.05, 0.99), (0.045, 0.03, 0.04), plush.fabric("ear", "#6E4329"), parent=sr["root"])
bpy.data.objects["capybara mouth"].location = snout.location + Vector((0, -0.252, -0.02))
blob("orange", (0.02, 0.0, 1.13), (0.10, 0.10, 0.09), plush.fabric("orange", "#FF8A1F", 0.35), parent=sr["root"], segments=32)
blob("orange leaf", (0.06, 0.0, 1.23), (0.06, 0.018, 0.028), plush.fabric("orange leaf", "#3E9A5B"), (0, -0.5, 0.3), sr["root"])
bpy.context.view_layer.update()

def look_still():
    """She has just seen the push; he has not opened his eyes."""
    plush.set_face(jr, wide=0.75, brow_up=0.6, brow_tilt=0.8, open_=0.35, round_=0.8, sweat=0.15, look=(0.45, 0.0), turn=0.25)
    plush.set_arm(jr, "L", jr["root"].matrix_world @ Vector((0.16, -0.34, 0.38)))
    plush.set_arm(jr, "R", jr["root"].matrix_world @ Vector((-0.16, -0.34, 0.36)))
    plush.set_face(sr, lid=0.62, look=(-0.3, -0.05), smile=0.2, turn=-0.35)
    for side, a in (("L", -0.45), ("R", 0.55)):
        rim = TUB + Vector((TUB_R * math.sin(a), -TUB_R * math.cos(a), TUB_H + 0.04))
        plush.set_arm(sr, side, rim)


# Cameras -----------------------------------------------------------------------

cam = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
bpy.context.collection.objects.link(cam)
scene.camera = cam
cam.data.dof.use_dof = True
cam.data.sensor_fit, cam.data.sensor_height = "VERTICAL", 36
loc, at, lens, fstop = Vector((0.0, -4.7, 1.25)), Vector((0.0, 0, 1.22)), 38, 2.8
cam.location = loc
cam.rotation_euler = (at - loc).to_track_quat("-Z", "Y").to_euler()
cam.data.lens = lens
cam.data.dof.aperture_fstop = fstop
cam.data.dof.focus_distance = (Vector((0.0, -0.2, 1.0)) - loc).length

if __name__ == "__main__":
    look_still()
    os.makedirs(OUT, exist_ok=True)
    scene.render.filepath = os.path.join(OUT, "bath-attic.png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", scene.render.filepath, flush=True)
