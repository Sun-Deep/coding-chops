"""VR86's counter: VR85's desk with the story's new props.

Builds on `join-or/look.py` (cast, counter, recipe box of customer cards,
ticket spike of orders) and adds:

- the AI agent, a toy robot on the cookbook desk with a screen face whose
  eyes change (open, pleased, sorry), an antenna light and two arms;
- a pedal bin left of the desk, where the robot sweeps every card and ticket;
- a "days since last incident" sign on the wall in place of the clock, its
  number plate flipping from 41 to 0;
- a glass lid for the recipe box: the read-only role, which the robot can
  see through and can't open.

Import it from film.py, or run it for look stills:
    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P scripts/blender/agent-wipe/set.py
    STILLS=wide,box,sign RESOLUTION=40 TAA=12 for proofs.
"""
import math
import os
import sys

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "join-or"))
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
os.environ.setdefault("TAA", "32")
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import look as L  # noqa: E402
from kit import box, cylinder, material, text  # noqa: E402
from plush import ball, glossy  # noqa: E402

P = L.P
scene = P.scene
egg, potato = P.egg, P.potato
BOOK = P.BOOK_TOP
OUT = os.environ.get("OUT", os.path.join(P.ROOT, "out/vr86/look"))

# The desk, as in VR85, without the tablet, the hash carton or the loose props.
L.hide_tree(L.TAB)
bpy.data.objects["tablet stand"].hide_render = True
L.hide_tree(L.TICKET)
L.hide_tree(L.CART)
L.hide_tree(L.CLOCK)
for c in L.FLIPPED:
    c.hide_render = True
L.place(egg, (-0.16, -0.02, 0))
L.place(potato, (0.19, -0.15, 0))
P.KEYBOARD.location = (-0.14, -0.38, BOOK)
P.MUG.location = (0.52, -0.30, BOOK + 0.065)
L.RBOX.location = (-0.56, -0.40, BOOK)
L.RBOX.scale = (0.8, 0.8, 0.8)
L.RBOX.rotation_euler = (0, 0, math.radians(14))
L.SPIKE.location = (-0.86, -0.64, 0)
TICKETS = sorted([o for o in L.SPIKE.children if o.name.startswith("ticket")], key=lambda o: o.location.z)
CARDS = L.CARDS

# The agent: a toy robot ----------------------------------------------------------------------

WHITE = glossy("robot shell", "#ECEAE4", 0.28)
DARK = material("robot dark", "#323846", 0.45)
SCREEN = material("robot screen", "#0A0E16", 0.15)
EYE = material("robot eye", "#DDF3FF", 0.3, 0, 7)
LIGHT = material("robot light", "#E5484D", 0.3, 0, 5)

ROBOT = bpy.data.objects.new("robot", None)
bpy.context.collection.objects.link(ROBOT)
ROBOT.location = (-0.36, -0.56, BOOK)
ROBOT.rotation_euler = (0, 0, math.radians(18))
for s in (1, -1):
    box("robot tread", (s * 0.055, 0, 0.022), (0.028, 0.105, 0.044), DARK, 0.012, parent=ROBOT)
box("robot body", (0, 0, 0.075), (0.10, 0.08, 0.075), WHITE, 0.022, parent=ROBOT)
HEAD = bpy.data.objects.new("robot head pivot", None)
bpy.context.collection.objects.link(HEAD)
HEAD.parent = ROBOT
HEAD.location = (0, 0, 0.115)
box("robot head", (0, 0, 0.045), (0.12, 0.09, 0.08), WHITE, 0.026, parent=HEAD)
box("robot face", (0, -0.044, 0.045), (0.094, 0.006, 0.056), SCREEN, 0.012, parent=HEAD)
EYES = [ball(f"robot eye {s}", (s * 0.022, -0.048, 0.048), (0.011, 0.004, 0.013), EYE, HEAD, 16) for s in (-1, 1)]
cylinder("robot antenna", (0, 0, 0.11), 0.003, 0.05, DARK, parent=HEAD, vertices=10)
BULB = ball("robot bulb", (0, 0, 0.14), (0.010, 0.010, 0.010), LIGHT, HEAD, 14)
ARMS = {}
for side, s in (("L", 1), ("R", -1)):
    pivot = bpy.data.objects.new(f"robot arm {side}", None)
    bpy.context.collection.objects.link(pivot)
    pivot.parent = ROBOT
    pivot.location = (s * 0.062, 0, 0.09)
    box("robot upper arm", (s * 0.012, 0, -0.035), (0.016, 0.016, 0.07), DARK, 0.006, parent=pivot)
    ball("robot claw", (s * 0.012, 0, -0.075), (0.014, 0.014, 0.012), WHITE, pivot, 14)
    ARMS[side] = pivot


for o in ROBOT.children_recursive:
    if o.type == "MESH":
        for poly in o.data.polygons:
            poly.use_smooth = True


def robot_face(mood, blink=0.0):
    """open: round eyes. pleased: ^ ^ arcs. sorry: thin eyes sloping down at the outer ends."""
    for i, eye in enumerate(EYES):
        s = -1 if i == 0 else 1
        if mood == "pleased":
            eye.scale = (0.015, 0.004, 0.0075)
            eye.rotation_euler = (0, s * 0.35, 0)
            eye.location.z = 0.054
        elif mood == "sorry":
            eye.scale = (0.012, 0.004, 0.004)
            eye.rotation_euler = (0, s * 0.45, 0)  # outer ends down: sad, not angry
            eye.location.z = 0.044
        else:
            eye.scale = (0.011, 0.004, 0.013 * (1 - 0.85 * blink))
            eye.rotation_euler = (0, 0, 0)
            eye.location.z = 0.048


def robot_arm(side, swing=0.0, lift=0.0):
    """swing turns the arm forward (radians about x); lift raises it sideways."""
    s = 1 if side == "L" else -1
    ARMS[side].rotation_euler = (-swing, s * lift, 0)


robot_face("open")

# The bin -----------------------------------------------------------------------------------------

BIN_AT = Vector((-0.98, -0.28, 0))
BIN_MAT = material("bin", "#3A4150", 0.35, 0.6)
BIN = bpy.data.objects.new("bin", None)
bpy.context.collection.objects.link(BIN)
BIN.location = BIN_AT
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.12, depth=0.30, location=(0, 0, 0.15))
shell = bpy.context.object
shell.name = "bin shell"
shell.data.materials.append(BIN_MAT)
solid = shell.modifiers.new("wall", "SOLIDIFY")
solid.thickness = 0.006
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="DESELECT")
bpy.ops.object.mode_set(mode="OBJECT")
for poly in shell.data.polygons:
    poly.select = poly.normal.z > 0.9
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.delete(type="FACE")
bpy.ops.object.mode_set(mode="OBJECT")
for p in shell.data.polygons:
    p.use_smooth = True
shell.parent = BIN
LID_PIVOT = bpy.data.objects.new("bin lid pivot", None)
bpy.context.collection.objects.link(LID_PIVOT)
LID_PIVOT.parent = BIN
LID_PIVOT.location = (0, 0.12, 0.30)
cylinder("bin lid", (0, -0.12, 0.006), 0.125, 0.012, BIN_MAT, parent=LID_PIVOT, vertices=48)
LID_PIVOT.rotation_euler = (math.radians(-125), 0, math.radians(25))
L.hide_tree(LID_PIVOT)  # an open bin reads better than a lid seen edge-on
BIN_TOP = BIN_AT + Vector((0, 0, 0.30))

# The sign ----------------------------------------------------------------------------------------

SANS = bpy.data.fonts.load("/System/Library/Fonts/Supplemental/Arial Black.ttf")
SIGN = bpy.data.objects.new("incident sign", None)
bpy.context.collection.objects.link(SIGN)
SIGN.location = (-0.80, 0.985, 0.98)
box("sign board", (0, 0, 0), (0.50, 0.016, 0.36), material("sign board", "#F3EFE6", 0.6), 0.01, parent=SIGN)
SIGN_RED = material("sign red", "#B3261E", 0.5)
box("sign band", (0, -0.009, 0.125), (0.47, 0.004, 0.085), SIGN_RED, 0, parent=SIGN)
for k, line in enumerate(("DAYS SINCE", "LAST INCIDENT")):
    t = text("sign text", line, (0, -0.012, 0.14 - k * 0.036), 0.03, material("sign ink white", "#FFFFFF", 0.5), SANS, "CENTER")
    t.parent = SIGN
    t.location = (0, -0.012, 0.137 - k * 0.034)
PLATE = bpy.data.objects.new("sign plate pivot", None)
bpy.context.collection.objects.link(PLATE)
PLATE.parent = SIGN
PLATE.location = (0, -0.012, -0.045)
box("sign plate", (0, 0, 0), (0.22, 0.008, 0.17), material("sign plate", "#16181D", 0.4), 0.01, parent=PLATE)
DIGIT_INK = material("sign digits", "#FFFFFF", 0.4, 0, 0.6)
NUM_OLD = text("sign 41", "41", (0, 0, 0), 0.15, DIGIT_INK, SANS, "CENTER")
NUM_NEW = text("sign 0", "0", (0, 0, 0), 0.15, DIGIT_INK, SANS, "CENTER")
for t in (NUM_OLD, NUM_NEW):
    t.parent = PLATE
    t.location = (0, -0.006, -0.055)
NUM_NEW.hide_render = True


def sign(flip):
    """flip 0..1: the plate turns over once and comes back showing 0."""
    PLATE.rotation_euler = (math.pi * 2 * max(0.0, min(1.0, flip)), 0, 0)
    NUM_OLD.hide_render = flip >= 0.25
    NUM_NEW.hide_render = flip < 0.25


# The glass lid: read-only ------------------------------------------------------------------------

GLASS = bpy.data.materials.new("lid glass")
GLASS.use_nodes = True
gp = GLASS.node_tree.nodes["Principled BSDF"]
gp.inputs["Base Color"].default_value = (0.85, 0.95, 1.0, 1)
gp.inputs["Roughness"].default_value = 0.05
gp.inputs["Alpha"].default_value = 0.38
gp.inputs["Emission Color"].default_value = (0.75, 0.9, 1.0, 1)
gp.inputs["Emission Strength"].default_value = 0.15
if hasattr(GLASS, "surface_render_method"):
    GLASS.surface_render_method = "BLENDED"
LID = bpy.data.objects.new("glass lid", None)
bpy.context.collection.objects.link(LID)
LID.parent = L.RBOX
box("glass lid top", (0, 0, 0.0), (0.33, 0.37, 0.008), GLASS, 0.004, parent=LID)
box("glass lid rim", (0, -0.183, -0.02), (0.33, 0.006, 0.04), GLASS, 0.002, parent=LID)
EDGE = material("lid edge", "#DDEFFF", 0.2, 0, 1.2)
for sx in (1, -1):
    box("lid edge", (sx * 0.163, 0, 0.0), (0.004, 0.37, 0.010), EDGE, 0, parent=LID)
for sy in (1, -1):
    box("lid edge", (0, sy * 0.183, 0.0), (0.33, 0.004, 0.010), EDGE, 0, parent=LID)
LID_DOWN = Vector((0, 0, 0.185))
LID.location = LID_DOWN


def lid(k):
    """k 0..1: the lid lowers from above the box onto it."""
    LID.location = LID_DOWN + Vector((0, 0, 0.35 * (1 - k)))
    L.hide_tree(LID) if k <= 0.0 else L.hide_tree_show(LID)


lid(0)

# The sweep: every card and ticket into the bin --------------------------------------------------

CARD_HOME = [(c.location.copy(), c.rotation_euler.copy()) for c in CARDS]
TICKET_HOME = [(t.location.copy(), t.rotation_euler.copy()) for t in TICKETS]


def fly(obj, home, parent, start, land, k, spin):
    """Move obj along an arc from home (parent space) to the bin, k 0..1. Returns True once landed."""
    loc, rot = home
    if k <= 0:
        obj.location, obj.rotation_euler = loc, rot
        obj.hide_render = False
        return False
    if k >= 1:
        obj.hide_render = True
        return True
    a = parent.matrix_world @ loc
    b = land
    p = a.lerp(b, k) + Vector((0, 0, 0.12 * math.sin(math.pi * k)))  # low, so the cards stay under the code card
    obj.location = parent.matrix_world.inverted() @ p
    obj.rotation_euler = (rot.x + spin * k, rot.y + 1.3 * spin * k, rot.z + 2 * spin * k)
    obj.hide_render = False
    return False


def sweep(t, t0, length=0.9, keep_tickets=None):
    """The wipe, starting at t0 and over `length` seconds. Before t0 everything is home; after, gone.
    keep_tickets, when set, is how many tickets are back on the spike (the restore)."""
    n = len(CARDS) + len(TICKETS)
    landed = 0
    for i, c in enumerate(CARDS):
        s = t0 + length * 0.7 * i / n
        k = (t - s) / 0.35
        landed += fly(c, CARD_HOME[i], L.RBOX, s, BIN_TOP + Vector((0.02 * math.sin(i), 0.02 * math.cos(i), 0)), k, 2.0 + 0.1 * (i % 5))
    for i, tk in enumerate(TICKETS):
        s = t0 + length * 0.7 * (len(CARDS) + i) / n
        k = (t - s) / 0.35
        landed += fly(tk, TICKET_HOME[i], L.SPIKE, s, BIN_TOP + Vector((0.02 * math.cos(i), 0.02 * math.sin(i), 0)), k, 3.0)
    return landed


def restore(keep_tickets):
    """Last night's backup: every card back, the tickets from before 2 AM back, today's missing."""
    for i, c in enumerate(CARDS):
        c.location, c.rotation_euler = CARD_HOME[i]
        c.hide_render = False
    for i, tk in enumerate(TICKETS):
        tk.location, tk.rotation_euler = TICKET_HOME[i]
        tk.hide_render = i >= keep_tickets


bpy.context.view_layer.update()

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    # set_face sizes the eyelids; without it they sit at their 2 m rest size and fill the frame.
    P.set_face(egg, turn=0.2, wide=0.6, look=(0.4, 0.1))
    P.set_face(potato, turn=-0.25, lid=0.45, look=(-0.6, 0.0))
    L.rest_arms()
    stills = {
        "wide": ((-0.10, -1.30, 0.38), (-0.12, 0.0, 0.36), 19, 7.0, (-0.1, -0.2, 0.3), 0.115),
        "box": ((-0.62, -1.30, 0.52), (-0.66, -0.25, 0.22), 20, 7.0, (-0.6, -0.45, 0.22), 0.03),
        "sweep": ((-0.62, -1.30, 0.52), (-0.66, -0.25, 0.22), 20, 7.0, (-0.6, -0.45, 0.22), 0.03),
        "sign": ((-0.55, -0.55, 0.62), (-0.80, 0.98, 0.98), 30, 7.0, (-0.80, 0.98, 0.98), 0.0),
        "robot": ((-0.20, -1.00, 0.30), (-0.36, -0.56, 0.26), 34, 5.6, (-0.36, -0.56, 0.26), 0.05),
    }
    for name in os.environ.get("STILLS", ",".join(stills)).split(","):
        loc, at, lens, stop, focus, shift = stills[name]
        if name == "box":
            sweep(10.0, 0.0)  # after the wipe: empty box and spike
        elif name == "sweep":
            sweep(0.45, 0.0)  # halfway through
            robot_arm("R", swing=1.1, lift=0.4)
        else:
            restore(len(TICKETS))
        if name == "robot":
            robot_face("pleased")
            robot_arm("R", swing=0.9)
        P.aim(Vector(loc), Vector(at), lens, stop, Vector(focus))
        P.cam.data.shift_y = shift
        scene.render.resolution_x, scene.render.resolution_y = 1080, 1920
        bpy.context.view_layer.update()
        scene.render.filepath = os.path.join(OUT, f"{name}.png")
        bpy.ops.render.render(write_still=True)
        print("RENDERED", name, flush=True)
