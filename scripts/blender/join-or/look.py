"""VR85 look stills: Egg and Potato on the kitchen counter, lit for drama.

The creator asked for the Egg and Potato cast again, "more dramatic, more
climatic", and to see the characters and the layout before the film is built.
This script builds on `cast/pantry.py` (bodies, faces, the counter) and changes
what the story needs:

- Night lighting: a warm lamp key from the front left, the screen behind them
  as a hard cool rim, haze in the air, the rest of the kitchen falling to dark.
- The landscape tablet becomes a portrait one, so a 9:16 frame can hold both
  of them and the query without the screen running off both edges.
- The two stand closer, Potato a step forward, so a portrait two-shot holds
  them at about a third of the frame height instead of a fifth.
- The story's props: kitchen tickets on a spike (orders), a recipe box of
  cards (customers), an empty egg carton (the hash table, one cup a bucket),
  and a wall clock at 8:52 because the report is due at 9.

Usage:
    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P scripts/blender/join-or/look.py
    STILLS=egg_panic,potato_deadpan picks shots. RESOLUTION=40 TAA=8 for a quick proof.
"""
import math
import os
import random
import sys

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import pantry as P  # noqa: E402  (builds the counter, the cast and the lights)
from kit import area, box, cylinder, material, point, text  # noqa: E402
from plush import ball, glossy  # noqa: E402

OUT = os.environ.get("OUT", os.path.join(P.ROOT, "out/vr85/look"))
scene = P.scene
egg, potato = P.egg, P.potato

# Clear VR75's shop: shoe boxes, tags, bags, receipt printer, the egg carton of eggs, the landscape tablet.


def hide_tree_show(o):
    o.hide_render = False
    for c in o.children:
        hide_tree_show(c)


def hide_tree(o):
    o.hide_render = True
    for c in o.children:
        hide_tree(c)


for rootb, tag_root, *_ in P.BOXES:
    hide_tree(rootb)
hide_tree(P.BAG_STAND)
hide_tree(P.PRINTER)
P.RECEIPT.hide_render = True
for ln in P.RECEIPT_LINES:
    ln.hide_render = True
for name in ("carton", "tablet"):
    hide_tree(bpy.data.objects[name])
for o in bpy.data.objects:
    if o.name.startswith(("stand leg", "stand lip", "carton")):
        o.hide_render = True

# Night: darker world, haze, the flat fills turned down -----------------------------

world = scene.world
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.012, 0.02, 0.045, 1)
bg.inputs["Strength"].default_value = 0.12
haze = world.node_tree.nodes.new("ShaderNodeVolumeScatter")
haze.inputs["Density"].default_value = float(os.environ.get("HAZE", "0"))
haze.inputs["Anisotropy"].default_value = 0.35
if haze.inputs["Density"].default_value > 0:
    world.node_tree.links.new(haze.outputs["Volume"], world.node_tree.nodes["World Output"].inputs["Volume"])
ee = scene.eevee
for prop, value in (("volumetric_end", 6.0), ("volumetric_tile_size", "4"), ("volumetric_samples", 64),
                    ("use_volumetric_shadows", True), ("use_shadows", True)):
    if hasattr(ee, prop):
        setattr(ee, prop, value)

P.KEY.data.energy = 0
P.FILL.data.energy = 10
P.RIM.data.energy = 0
P.SCREEN_LIGHT.data.energy = 0
bpy.data.lights["under cabinet glow"].energy = 45
for o in bpy.data.objects:
    if o.type == "LIGHT" and o.name.startswith("window glow"):
        o.data.energy = 25

LAMP = area("lamp key", (-1.35, -0.95, 0.85), (-0.05, -0.15, 0.35), 120, 0.28, (1.0, 0.70, 0.42))
scene.view_settings.exposure = float(os.environ.get("EXPOSURE", "-0.6"))
LAMP.data.spread = math.radians(70) if hasattr(LAMP.data, "spread") else 0
BACK = area("screen rim", (0.25, 0.40, 0.95), (0.0, -0.3, 0.30), 300, 0.7, (0.50, 0.72, 1.0))
TAB_LIGHT = area("tablet face light", (0.0, 0.52, 0.60), (0.0, -0.2, 0.38), 0, 0.8, (0.62, 0.80, 1.0))
KICK = area("kick", (1.2, 0.2, 0.9), (0.1, -0.2, 0.3), 60, 0.4, (0.6, 0.8, 1.0))

# Cast positions: closer, Potato a step forward ---------------------------------------


def place(person, loc):
    person["base"] = Vector(loc)
    person["root"].location = person["base"]


place(egg, (-0.16, -0.02, 0))
place(potato, (0.19, -0.15, 0))
P.KEYBOARD.location = (-0.17, -0.37, P.BOOK_TOP)
bpy.context.view_layer.update()

# The portrait tablet, with the query on it ---------------------------------------------

SW, SH = 0.92, 1.28
SC = Vector((0.0, 0.62, 1.02))
TAB = bpy.data.objects.new("portrait tablet", None)
bpy.context.collection.objects.link(TAB)
TAB.location = SC
TAB.rotation_euler = (math.radians(6), 0, 0)
box("tablet body", (0, 0.022, 0), (SW + 0.07, 0.03, SH + 0.07), P.BLACK, 0.02, parent=TAB)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0.004, 0), rotation=(math.pi / 2, 0, 0))
glass = bpy.context.object
glass.scale = (SW, SH, 1)
glass.data.materials.append(material("screen glass", "#0A0F1A", 0.25, 0, 0.9))
glass.parent = TAB
box("tablet stand", (0, 0.85, 0.22), (0.36, 0.03, 0.5), P.ALU, 0.01, rot=(math.radians(-20), 0, 0))

MONO = bpy.data.fonts.load("/System/Library/Fonts/Menlo.ttc")
SYNTAX = {"plain": "#D6D6DE", "kw": "#C792EA", "field": "#82AAFF", "dim": "#6B7080", "accent": "#FF7A33", "ok": "#C3E88D"}
_mats = {}


def ink(kind):
    if kind not in _mats:
        _mats[kind] = material("ink " + kind, SYNTAX[kind], 0.4, 0, 6 if kind == "accent" else 3.2)
    return _mats[kind]


CODE_SIZE = 0.086
ADV = 0.459 * CODE_SIZE  # Menlo advance per character, measured in no-where/room.py


def code_line(row, parts, size=CODE_SIZE, x0=-0.40):
    x = x0
    for body, kind in parts:
        t = text("code", body, (0, 0, 0), size, ink(kind), MONO)
        t.parent = TAB
        t.location = (x, -0.003, 0.50 - row * 0.112)
        t.rotation_euler = (math.pi / 2, 0, 0)
        x += len(body) * ADV * size / CODE_SIZE


code_line(0, [("sales_report.sql", "dim")], 0.045)
code_line(1.2, [("SELECT", "kw"), (" c.name,", "plain")])
code_line(2.2, [("       o.total", "plain")])
code_line(3.2, [("FROM", "kw"), (" orders o", "plain")])
code_line(4.2, [("JOIN", "kw"), (" customers c", "plain")])
code_line(5.2, [("  ON", "kw"), (" o.customer_id", "plain")])
code_line(6.2, [("     = c.id", "plain")])
code_line(7.2, [("  OR", "accent"), (" o.email", "plain")])
code_line(8.2, [("     = c.email;", "plain")])
code_line(10.0, [("running  40:12", "dim")], 0.05)

# The wall clock: 8:52 -------------------------------------------------------------------

CLOCK = bpy.data.objects.new("clock", None)
bpy.context.collection.objects.link(CLOCK)
CLOCK.location = (-0.78, 0.99, 0.98)
face_mat = material("clock face", "#F2EEE6", 0.5, 0, 0.25)
cylinder("clock rim", (0, 0.0, 0), 0.25, 0.05, material("clock rim", "#1B1B20", 0.3, 0.6), (math.pi / 2, 0, 0), CLOCK, 64)
cylinder("clock face", (0, -0.027, 0), 0.225, 0.005, face_mat, (math.pi / 2, 0, 0), CLOCK, 64)
MARK = material("clock mark", "#1B1B20", 0.5)
for i in range(12):
    a = i / 12 * math.tau
    long = i % 3 == 0
    m = box("clock tick", (0.19 * math.sin(a), -0.032, 0.19 * math.cos(a)), (0.012, 0.004, 0.045 if long else 0.025), MARK, 0)
    m.rotation_euler = (0, a, 0)
    m.parent = CLOCK


def hand(name, length, width, angle_deg, mat):
    piv = bpy.data.objects.new(name + " pivot", None)
    bpy.context.collection.objects.link(piv)
    piv.parent = CLOCK
    piv.location = (0, -0.036, 0)
    piv.rotation_euler = (0, math.radians(angle_deg), 0)
    box(name, (0, 0, length / 2 - 0.02), (width, 0.004, length), mat, 0, parent=piv)
    return piv


HOUR = hand("hour hand", 0.12, 0.016, (8 + 52 / 60) / 12 * 360, MARK)
MINUTE = hand("minute hand", 0.18, 0.011, 52 / 60 * 360, MARK)
SECOND = hand("second hand", 0.20, 0.004, 0, material("second hand", "#C3352B", 0.4))
cylinder("clock pin", (0, -0.04, 0), 0.012, 0.01, MARK, (math.pi / 2, 0, 0), CLOCK, 24)

# Orders: kitchen tickets on a spike -------------------------------------------------------

PAPER = material("ticket paper", "#F7F3EA", 0.75)
TICKET_INK = material("ticket ink", "#4A4750", 0.6)
SPIKE = bpy.data.objects.new("ticket spike", None)
bpy.context.collection.objects.link(SPIKE)
SPIKE.location = (-0.52, -0.86, 0)
cylinder("spike base", (0, 0, 0.012), 0.07, 0.024, material("spike base", "#2A2A30", 0.35, 0.7), parent=SPIKE)
cylinder("spike", (0, 0, 0.16), 0.004, 0.30, P.ALU, parent=SPIKE, vertices=12)
rng = random.Random(85)
for i in range(30):
    t = box("ticket", (rng.uniform(-0.006, 0.006), rng.uniform(-0.006, 0.006), 0.03 + i * 0.0045),
            (0.11, 0.16, 0.0015), PAPER, 0)
    t.rotation_euler = (0, 0, rng.uniform(-0.5, 0.5))
    t.parent = SPIKE
# The ticket being worked on, flat on the counter, with printed lines.
TICKET = bpy.data.objects.new("current ticket", None)
bpy.context.collection.objects.link(TICKET)
TICKET.location = (-0.30, -0.80, 0.001)
box("ticket", (0, 0, 0), (0.11, 0.16, 0.0015), PAPER, 0, parent=TICKET)
for k in range(7):
    box("ticket line", (-0.01 + (0.01 if k % 3 else 0), 0.06 - k * 0.019, 0.0012), (0.07 if k % 3 else 0.05, 0.006, 0.0008),
        TICKET_INK, 0, parent=TICKET)

# Customers: a recipe box full of cards -------------------------------------------------------

WOOD = material("recipe box", "#8A5A35", 0.55)
CARD = material("card", "#FBF8F1", 0.7)
CARD_EDGE = material("card top", "#E9E2D2", 0.7)
RBOX = bpy.data.objects.new("recipe box", None)
bpy.context.collection.objects.link(RBOX)
RBOX.location = (0.02, -0.92, 0)
BW, BD, BH = 0.30, 0.34, 0.13
box("box floor", (0, 0, 0.006), (BW, BD, 0.012), WOOD, 0.004, parent=RBOX)
for s in (1, -1):
    box("box side", (s * (BW / 2 - 0.006), 0, BH / 2), (0.012, BD, BH), WOOD, 0.004, parent=RBOX)
    box("box end", (0, s * (BD / 2 - 0.006), BH / 2), (BW, 0.012, BH), WOOD, 0.004, parent=RBOX)
box("box lid", (0, BD / 2 + 0.06, BH + 0.03), (BW, 0.012, 0.14), WOOD, 0.004, rot=(math.radians(-35), 0, 0), parent=RBOX)
CARDS = []
for i in range(44):
    c = box("card", (0, -BD / 2 + 0.02 + i * 0.0068, 0.085), (BW - 0.03, 0.0022, 0.15), CARD, 0, parent=RBOX)
    c.rotation_euler = (rng.uniform(-0.06, 0.06), 0, 0)
    CARDS.append(c)
for i, k in enumerate((6, 15, 24, 33)):
    tab = box("divider tab", (-0.08 + 0.05 * i, -BD / 2 + 0.02 + k * 0.0068, 0.17), (0.05, 0.0025, 0.03),
              material(f"tab {i}", "#D9CDB3", 0.6), 0, parent=RBOX)
# Cards already flipped, fanned on the counter beside the box.
FLIPPED = []
for i in range(26):
    c = box("flipped card", (0.25 + rng.uniform(-0.04, 0.05), -0.86 + rng.uniform(-0.06, 0.06), 0.002 + i * 0.0024),
            (0.15, 0.10, 0.0018), CARD, 0)
    c.rotation_euler = (0, 0, rng.uniform(-0.6, 0.6))
    FLIPPED.append(c)

# The hash table: an empty egg carton, one cup a bucket ------------------------------------------

CARTON_MAT = material("carton pulp", "#BFB096", 0.95)
CUP_DARK = material("carton cup", "#8F8268", 0.95)
CART = bpy.data.objects.new("hash carton", None)
bpy.context.collection.objects.link(CART)
CART.location = (0.55, -0.82, 0)
box("carton base", (0, 0, 0.03), (0.40, 0.15, 0.06), CARTON_MAT, 0.012, parent=CART)
CUPS = []
for r in range(2):
    for c in range(6):
        p = (-0.165 + c * 0.066, -0.035 + r * 0.07, 0.058)
        cylinder("cup", p, 0.027, 0.012, CUP_DARK, parent=CART, vertices=28)
        CUPS.append(Vector(p))
box("carton lid", (0, 0.11, 0.09), (0.40, 0.015, 0.16), CARTON_MAT, 0.012, rot=(math.radians(-25), 0, 0), parent=CART)
CUP_CARDS = []
for i, cup in enumerate(CUPS):
    if i % 5 == 3:
        continue
    for k in range(2):
        cc = box("cup card", cup + Vector((0.006 * k, 0.004 * k, 0.04)), (0.045, 0.0018, 0.07), CARD, 0, parent=CART)
        cc.rotation_euler = (rng.uniform(-0.25, 0.25), rng.uniform(-0.2, 0.2), rng.uniform(-0.3, 0.3))
        cc.hide_render = True
        CUP_CARDS.append(cc)

# Egg's bead of sweat, Potato's card -------------------------------------------------------------

SWEAT_MAT = glossy("sweat", "#A8D8FF", 0.02, 0.35)
SWEAT = bpy.data.objects.new("sweat", None)
bpy.context.collection.objects.link(SWEAT)
SWEAT.parent = egg["root"]
SWEAT.location = P.surface(egg, -0.105, 0.475, 0.016)
SWEAT.rotation_euler = (0, math.radians(-14), 0)
ball("sweat bulb", (0, 0, 0), (0.017, 0.010, 0.019), SWEAT_MAT, SWEAT, 24)
from kit import cone  # noqa: E402
cone("sweat tip", (0, 0, 0.022), 0.0165, 0.0, 0.034, SWEAT_MAT, parent=SWEAT, vertices=24)
ball("sweat shine", (-0.006, -0.009, 0.004), (0.004, 0.002, 0.006), glossy("sweat shine", "#FFFFFF", 0.1, 4), SWEAT, 12)
hide_tree(SWEAT)
HELD = box("held card", (0, 0, 0), (0.07, 0.0025, 0.10), CARD, 0)
HELD.hide_render = True
LEAN = box("held ticket", (0, 0, 0), (0.07, 0.0025, 0.10), PAPER, 0)
LEAN.hide_render = True

bpy.context.view_layer.update()
cam = P.cam
aim = P.aim
set_face, set_arm = P.set_face, P.set_arm


def rest_arms():
    set_arm(egg, "L", Vector((-0.03, -0.36, 0.25)))
    set_arm(egg, "R", Vector((-0.31, -0.36, 0.25)))
    set_arm(potato, "L", Vector((0.45, -0.38, 0.23)))
    set_arm(potato, "R", Vector((0.05, -0.40, 0.23)))
    P.MUG.location = (0.52, -0.36, P.BOOK_TOP + 0.065)


def shot_egg_panic():
    rest_arms()
    hide_tree_show(SWEAT)
    set_face(egg, turn=-0.15, tilt=-0.05, wide=1.0, brow_up=0.85, brow_tilt=1.0, open_=0.5, round_=0.55, look=(-0.15, 0.25), pupil=0.62)
    set_arm(egg, "L", Vector((0.08, -0.22, 0.40)))
    set_arm(egg, "R", Vector((-0.40, -0.20, 0.40)))
    set_face(potato, turn=-0.4, lid=0.35, look=(-0.6, 0.0))
    aim((-0.34, -1.02, 0.40), (-0.14, 0.0, 0.31), 55, 2.4, (-0.16, -0.20, 0.40))


def shot_potato_deadpan():
    rest_arms()
    P.MUG.location = (0.33, -0.40, 0.225)
    set_arm(potato, "L", Vector((0.39, -0.40, 0.20)))
    set_arm(potato, "R", Vector((0.08, -0.38, 0.19)))
    set_face(potato, turn=0.18, lid=0.48, brow_up=-0.15, brow_tilt=-0.45, smile=-0.08, look=(0.05, 0.05))
    set_face(egg, turn=0.3, wide=0.8, brow_tilt=0.8, open_=0.4, look=(0.6, 0))
    aim((0.14, -1.15, 0.40), (0.19, 0.0, 0.21), 52, 2.4, (0.19, -0.33, 0.30))


def shot_two_shot():
    rest_arms()
    hide_tree_show(SWEAT)
    set_face(egg, turn=0.2, wide=0.9, brow_up=0.6, brow_tilt=0.9, open_=0.45, round_=0.4, look=(0.5, 0.1), pupil=0.7)
    set_arm(egg, "R", Vector((-0.37, -0.22, 0.45)))
    P.MUG.location = (0.40, -0.36, 0.225)
    set_arm(potato, "L", Vector((0.44, -0.36, 0.21)))
    set_face(potato, turn=-0.25, lid=0.45, brow_tilt=-0.35, look=(-0.7, 0.0))
    aim((0.03, -1.42, 0.78), (0.03, 0.3, 0.80), 28, 5.6, (0.0, -0.1, 0.45))


def shot_mechanism_split():
    """The split layout's stage is a band about 750 px tall, so Egg and the box sit side by side in it."""
    shot_mechanism()
    hide_tree(TAB)
    bpy.data.objects["tablet stand"].hide_render = True
    aim((0.36, -1.90, 0.34), (-0.08, -0.85, 0.27), 22, 7.0, (-0.10, -0.85, 0.24))


def shot_open():
    """Frame 0: the headline above the tablet, both faces clear of the bottom 420 px."""
    shot_two_shot()
    aim((0.03, -2.25, 0.62), (0.03, 0.3, 0.93), 28, 5.6, (0.0, -0.1, 0.45))
    bpy.data.objects["under cabinet light"].hide_render = True


def shot_stage():
    """The lower half of the split layout: the code lives in the panel above, so the tablet is dark."""
    shot_two_shot()
    hide_tree(TAB)
    bpy.data.objects["tablet stand"].hide_render = True
    set_arm(egg, "L", Vector((-0.02, -0.33, 0.20)))
    set_arm(potato, "R", Vector((0.06, -0.42, 0.19)))
    hide_tree(RBOX)
    for c in FLIPPED:
        c.hide_render = True
    aim((0.02, -1.25, 0.36), (0.02, 0.0, 0.36), 32, 7.0, (0.0, -0.12, 0.35))


def shot_mechanism():
    """Egg at the recipe box, a ticket in one hand, flipping cards with the other."""
    rest_arms()
    place(egg, (-0.22, -0.74, 0))
    hide_tree_show(SWEAT)
    LEAN.hide_render = False
    LEAN.location = (-0.40, -0.92, 0.32)
    LEAN.rotation_euler = (math.radians(-10), 0, math.radians(20))
    set_face(egg, turn=-0.45, lean=-0.12, wide=0.7, brow_tilt=0.9, open_=0.25, round_=0.3, look=(0.7, -0.6), pupil=0.75)
    set_arm(egg, "R", Vector((-0.39, -0.90, 0.28)))
    set_arm(egg, "L", Vector((-0.04, -0.93, 0.17)))
    for i, c in enumerate(CARDS[:8]):
        c.rotation_euler = (-0.35 - 0.06 * i, 0, 0)
    set_face(potato, turn=-0.2, lid=0.45, look=(-0.6, -0.3))
    for o in TAB.children_recursive:
        if o.name.startswith("code"):
            o.hide_render = True
    aim((0.30, -1.62, 0.78), (-0.08, -0.85, 0.22), 35, 7.0, (-0.08, -0.80, 0.25))
    TICKET.hide_render = True


def shot_potato_climax():
    rest_arms()
    for cc in CUP_CARDS:
        cc.hide_render = False
    HELD.hide_render = False
    CART.location = (0.42, -0.44, P.BOOK_TOP)
    CART.rotation_euler = (0, 0, math.radians(-10))
    HELD.location = (0.42, -0.42, 0.45)
    hide_tree(RBOX)
    for c in FLIPPED:
        c.hide_render = True
    HELD.rotation_euler = (math.radians(-8), 0, math.radians(-12))
    set_arm(potato, "L", Vector((0.42, -0.40, 0.38)))
    set_arm(potato, "R", Vector((0.05, -0.42, 0.22)))
    set_face(potato, turn=0.1, tilt=0.04, wide=0.35, brow_up=0.1, brow_tilt=-0.7, smile=0.35, look=(0.05, 0.2))
    set_face(egg, turn=0.35, wide=1.0, brow_up=0.9, open_=0.6, round_=0.8, look=(0.7, 0.4), pupil=1.2)
    aim((0.05, -1.00, 0.20), (0.22, -0.2, 0.36), 30, 1.8, (0.22, -0.32, 0.33))


def shot_reaction():
    """The query finishes. Reverse angle from the screen: both faces in its light."""
    rest_arms()
    TAB_LIGHT.data.energy = 9
    LAMP.data.energy = 260
    BACK.data.energy = 0
    KICK.data.energy = 0
    hide_tree(TAB)
    bpy.data.objects["tablet stand"].hide_render = True
    set_face(egg, turn=math.pi + 0.18, wide=1.0, brow_up=0.9, open_=0.55, round_=0.7, look=(0.0, 0.7), pupil=1.25)
    bpy.context.view_layer.update()
    set_arm(egg, "L", P.egg["root"].matrix_world @ Vector((-0.25, -0.09, 0.24)))
    set_arm(egg, "R", P.egg["root"].matrix_world @ Vector((0.25, -0.09, 0.24)))
    set_face(potato, turn=math.pi - 0.15, lid=0.2, brow_tilt=-0.3, smile=0.45, look=(0.1, 0.7))
    bpy.context.view_layer.update()
    P.MUG.location = (0.40, -0.36, P.BOOK_TOP + 0.065)
    set_arm(potato, "L", P.potato["root"].matrix_world @ Vector((-0.27, -0.05, 0.15)))
    set_arm(potato, "R", P.potato["root"].matrix_world @ Vector((0.27, -0.05, 0.15)))
    aim((-0.04, 0.95, 0.80), (-0.03, -0.10, 0.20), 28, 7.0, (0.02, -0.08, 0.38))


def shot_egg_confessional():
    rest_arms()
    set_face(egg, turn=0.0, lid=0.12, brow_up=0.15, brow_tilt=0.65, smile=-0.25, look=(0.0, 0.0), pupil=1.0)
    set_arm(egg, "L", Vector((0.04, -0.32, 0.22)))
    set_arm(egg, "R", Vector((-0.36, -0.32, 0.22)))
    set_face(potato, turn=-0.3, lid=0.4, look=(-0.6, 0))
    aim((-0.16, -1.20, 0.44), (-0.16, 0.0, 0.27), 70, 1.8, (-0.16, -0.20, 0.38))


SHOTS = {
    "egg_panic": shot_egg_panic,
    "potato_deadpan": shot_potato_deadpan,
    "two_shot": shot_two_shot,
    "stage": shot_stage,
    "open": shot_open,
    "mechanism_split": shot_mechanism_split,
    "mechanism": shot_mechanism,
    "potato_climax": shot_potato_climax,
    "reaction": shot_reaction,
    "egg_confessional": shot_egg_confessional,
}
SIZES = {"stage": (1080, 1240)}

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name in os.environ.get("STILLS", ",".join(SHOTS)).split(","):
        place(egg, (-0.16, -0.02, 0))
        place(potato, (0.19, -0.15, 0))
        hide_tree(SWEAT)
        for o in (HELD, LEAN, *CUP_CARDS):
            o.hide_render = True
        TICKET.hide_render = False
        TAB_LIGHT.data.energy = 0
        bpy.data.objects["under cabinet light"].hide_render = False
        for o in TAB.children_recursive:
            if o.name.startswith("code"):
                o.hide_render = False
        LAMP.data.energy = 120
        BACK.data.energy, KICK.data.energy = 300, 60
        for o in [TAB, *TAB.children_recursive, bpy.data.objects["tablet stand"]]:
            o.hide_render = False
        CART.location, CART.rotation_euler = (0.55, -0.82, 0), (0, 0, 0)
        for o in [RBOX, *RBOX.children_recursive, *FLIPPED]:
            o.hide_render = False
        for c in CARDS:
            c.rotation_euler = (0, 0, 0)
        SHOTS[name]()
        scene.render.resolution_x, scene.render.resolution_y = SIZES.get(name, (1080, 1920))
        bpy.context.view_layer.update()
        scene.render.filepath = os.path.join(OUT, f"{name}.png")
        bpy.ops.render.render(write_still=True)
        print("RENDERED", name, flush=True)
