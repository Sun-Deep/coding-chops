"""VR94, one list with two names: Pip and Mochi in the slice shop.

Timed to the take (`curriculum/vertical/94-list-copy/audio/edit-map.json`,
`captions/edit.json`). storyboard.md has the shots. The picture renders at
1080 x 1920; the reel lays the code card over the top and the scene shows in
the band below it, so every camera is shifted to put the action low.

Usage:
    FRAMES=0,200,690 /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P scripts/blender/list-copy/film.py
"""
import json
import math
import os
import random
import sys

HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
sys.path.insert(0, os.path.join(HERE, "..", "knight-capital"))
os.environ.setdefault("TAA", "32")
os.environ.setdefault("RESOLUTION", "100")
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import bodega  # noqa: E402  (first: it puts the shared modules on the path)
import crowd  # noqa: E402
import face  # noqa: E402
import look  # noqa: E402
import pizzeria  # noqa: E402
import rigged  # noqa: E402
from kit import area  # noqa: E402
from pizzeria import BOARD, OVEN, PRINTER, SHEET, SHEET_H, WALL_Y  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
AUDIO = os.path.join(ROOT, "curriculum/vertical/94-list-copy/audio")
OUT = os.environ.get("OUT", os.path.join(ROOT, "out/vr94/film"))
FPS = 30

scene, cam = bodega.scene_setup()
scene.render.resolution_x, scene.render.resolution_y = 1080, 1920
scene.render.fps = FPS
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 95
world = scene.world.node_tree.nodes["Background"]
world.inputs["Color"].default_value = (0.05, 0.06, 0.10, 1)
world.inputs["Strength"].default_value = 0.4
look.engine(scene)
# No colour fringing: the lens dispersion softened every edge, the faces too.
GRADE = look.compositor(scene, bloom=0.3, vignette=0.40, dispersion=0.0)
scene.eevee.use_volumetric_shadows = False
cam.data.clip_end = 200.0
SET = pizzeria.build()

PIP_SPOT = Vector((0.30, 0.16, 0.0))
MOCHI_SPOT = Vector((-0.36, 0.16, 0.0))
pip = rigged.load("pip", PIP_SPOT, math.radians(110))
mochi = rigged.load("mochi", MOCHI_SPOT, math.radians(-150))
for c in (pip, mochi):
    rigged.pose(c, "idle", 0.5)
bpy.context.view_layer.update()
for c in (pip, mochi):
    face.rig(c)
# The two riders outside: still copies of the cast, in rain coats, eyes on
# their phones.
for c in (pip, mochi):
    face.express(c, face.preset("numb"))
    face.look(c, face.eye_point(c) + Vector((0.0, -0.4, -0.35)))
bpy.context.view_layer.update()
crowd.build(pip, mochi, [])
RIDERS = []
for k, (loc, yaw) in enumerate(SET["rider_spots"]):
    who = ("pip", "mochi")[k]
    o = bpy.data.objects.new(f"rider {k}", None)
    o.instance_type = "COLLECTION"
    o.instance_collection = crowd.KITS[who][2 + k % 2]
    o.location, o.rotation_euler = loc, (0, 0, yaw)
    o.scale = (0.96, 0.96, 0.96)
    bpy.context.collection.objects.link(o)
    RIDERS.append((o, yaw, k * 2.1, 0.8 + 0.3 * k))

# Key, fill and rims for the cast; round, so the eyes catch a round light.
area("face key", (-0.3, -1.9, 1.25), (0.0, 0.14, 0.48), 55, 1.4, (1.0, 0.86, 0.72))
area("rim oven side", (1.2, 0.9, 0.9), (0.40, 0.14, 0.45), 60, 0.5, (1.0, 0.55, 0.25))
area("rim window side", (-1.3, 1.0, 1.0), (-0.46, 0.14, 0.45), 45, 0.6, (0.55, 0.7, 1.0))
area("room fill", (0.0, -1.2, 1.85), (0.0, 0.6, 0.2), 28, 2.5, (1.0, 0.85, 0.7))
for light in bpy.data.lights:
    if light.type == "AREA":
        light.shape = "DISK"
# No haze and no light shafts: the creator found they softened the characters
# (17 Dec 2026), the same note VR85 got. Nothing in the set is a volume.
for light in bpy.data.lights:
    light.volume_factor = 0.0

MAP = json.load(open(os.path.join(AUDIO, "edit-map.json")))
WORDS = json.load(open(os.path.join(AUDIO, "captions", "edit.json")))
ENV = json.load(open(os.path.join(AUDIO, "envelope.json")))
assert len(MAP) == 11, len(MAP)
S = [None] + [r["startS"] for r in MAP]
E = [None] + [r["endS"] for r in MAP]
END = 50.5
FRAMES = int(END * FPS)


def ease(t, a, b):
    if b <= a:
        return 1.0 if t >= b else 0.0
    p = max(0.0, min(1.0, (t - a) / (b - a)))
    return p * p * (3 - 2 * p)


def lin(t, a, b):
    return max(0.0, min(1.0, (t - a) / (b - a))) if b > a else float(t >= b)


def W(text, after=0.0):
    want = "".join(c for c in text.lower() if c.isalnum())
    for w in WORDS:
        whole = "".join(c for c in w["text"].lower() if c.isalnum())
        if w["startMs"] / 1000 >= after - 0.05 and want == whole:
            return w["startMs"] / 1000
    raise KeyError(text)


def smooth_env(values):
    out, v = [], 0.0
    for x in values:
        x = 0.0 if x < 0.18 else min(1.0, (x - 0.18) / 0.7)
        v += (x - v) * (0.55 if x > v else 0.3)
        out.append(v)
    return out


ENV_S = {k: smooth_env(v) for k, v in ENV.items()}


def env(key, t, avg=0):
    vals = ENV_S[key]
    f = max(0, min(int(t * FPS), len(vals) - 1))
    if not avg:
        return vals[f]
    seg = vals[max(0, f - avg): f + 1]
    return sum(seg) / len(seg)


# Beats, from the words --------------------------------------------------------------------
T_RIDERS = W("riders", S[1])
T_BOARD = W("board", S[1])
T_BLANK = W("blank", S[1])
T_GOING = W("going", S[1])
T_FAULT = W("fault", S[2])
T_COPY2 = W("copy", S[2])
T_CROSSED = W("crossed", S[2])
T_OVEN = W("oven", S[2])
T_TODO = W("todo", S[3])
T_ORDERS3 = W("orders", S[3])
T_EXACTLY = W("exactly", S[4])
T_CLIPS = W("clips", S[5])
T_TAG = W("tag", S[5])
T_SAME = W("same", S[5])
T_EVERY = W("every", S[5])
T_MINE = W("mine", S[5])
T_FINE = W("fine", S[6])
T_BACK = W("back", S[6])
T_BOTH = W("both", S[7])
T_EMPTY = W("empty", S[7])
T_ADDR = W("addresses", S[8])
T_NEXT = W("next", S[9])
T_DOTCOPY = W("orderscopy", S[9])
T_REAL = W("real", S[9])
T_SECOND = W("second", S[9])
T_ALONE = W("alone", S[9])
T_TWELVE = W("12", S[10])
T_KNOCK = W("knocking", S[11])
T_PEP = W("pepperoni", S[11])

PRINT0, PRINT1 = T_DOTCOPY - 0.2, T_DOTCOPY + 1.6     # the copy feeds out of the printer
JUMP0, JUMP1 = T_REAL - 0.1, T_REAL + 0.9               # the todo tag jumps onto it
LIFT0, LIFT1 = T_BACK - 0.5, T_BACK + 0.1               # Pip lifts his tag: same sheet
DROP0, DROP1 = T_BOTH - 0.2, T_BOTH + 0.3               # and lets it fall back


# Faces --------------------------------------------------------------------------------------
PIP_FACE = [
    (0.0, "proud"), (T_RIDERS + 0.3, "listening"), (T_BLANK, "doubt"),
    (S[2] - 0.1, "defensive"), (T_COPY2, "confident"),
    (S[3] + 0.2, "listening"), (T_TODO, "confident"),
    (S[4] - 0.1, "proud"),
    (S[5] + 0.6, "listening"), (T_TAG, "doubt"), (T_EVERY, "realising"), (T_MINE, "dismayed"),
    (S[6] - 0.1, "forced"), (T_BACK + 0.3, "doubt"),
    (T_BOTH - 0.2, "realising"), (T_EMPTY, "panic"),
    (S[8] - 0.1, "panic"),
    (S[9] + 0.3, "numb"), (T_REAL, "listening"),
    (S[10] - 0.1, "wounded"),
    (T_KNOCK, "dismayed"), (T_PEP, "numb"),
]
MOCHI_FACE = [
    (0.0, "alarm"), (T_BLANK, "alarm"), (T_GOING, "cross"),
    (S[2] + 0.4, "suspicious"), (T_COPY2, "unimpressed"),
    (S[3] - 0.1, "deadpan"), (T_TODO - 0.2, "investigating"),
    (S[4] + 0.2, "unimpressed"),
    (S[5] - 0.1, "teaching"), (T_EVERY, "patient"), (T_MINE - 0.1, "frustrated"),
    (S[6] + 0.3, "unimpressed"),
    (S[7] - 0.1, "deadpan"),
    (S[8] + 0.4, "patient"),
    (S[9] - 0.1, "deadpan"), (T_NEXT, "teaching"), (T_ALONE, "patient"),
    (S[10] + 0.3, "deadpan"),
    (S[11] - 0.1, "smug"),
]


def track(rows, t, blend=0.35):
    k = 0
    for i, (start, _) in enumerate(rows):
        if t >= start:
            k = i
    cur = face.preset(rows[k][1])
    if k > 0 and t < rows[k][0] + blend:
        return face.blend(face.preset(rows[k - 1][1]), cur, ease(t, rows[k][0], rows[k][0] + blend))
    return cur


def blink_times(seed, rows):
    rng = random.Random(seed)
    out, t = [], 0.9 + rng.random()
    while t < END:
        out.append(t)
        t += rng.uniform(2.6, 4.4)
    for start, _ in rows[1:]:
        if rng.random() < 0.55:
            out.append(start + 0.02)
    return sorted(out)


BLINKS = {"pip": blink_times(3, PIP_FACE), "mochi": blink_times(7, MOCHI_FACE)}


def blink(key, t):
    for b in BLINKS[key]:
        if b <= t < b + 0.15:
            return math.sin(math.pi * (t - b) / 0.15)
    return 0.0


def gesture(key, t, calm=1.0):
    v = env(key, t, avg=8)
    if v < 0.05:
        return (0.0, 0.0), (0.0, 0.0)
    a = 0.5 + 0.5 * math.sin(t * 2.1)
    b = 0.5 + 0.5 * math.sin(t * 1.7 + 2.0)
    lift = (min(1.0, v * 1.3) * (0.35 + 0.65 * a) * calm, min(1.0, v * 1.3) * (0.35 + 0.65 * b) * calm)
    out = (lift[0] * 0.35 * (0.5 + 0.5 * math.sin(t * 3.1)), lift[1] * 0.35 * (0.5 + 0.5 * math.sin(t * 2.7 + 1)))
    return lift, out


# Where each stands, and which way they face ---------------------------------------------------
def pip_where(t):
    # He starts turned to the oven, watching the last pizza come out, and
    # turns to Mochi when she says his name; in the panic he looks to the
    # window, and at the end he turns toward the door.
    yaw = math.radians(110) + (math.radians(-25) - math.radians(110)) * ease(t, 0.25, 0.85)
    yaw += math.radians(-60) * ease(t, S[8] - 0.2, S[8] + 0.3) * (1 - ease(t, E[8], E[8] + 0.5))
    yaw += math.radians(-70) * ease(t, T_KNOCK, T_KNOCK + 0.8)
    return PIP_SPOT, yaw


def mochi_where(t):
    # She is at the window watching the riders, and turns on "Pip".
    yaw = math.radians(-150) + (math.radians(28) - math.radians(-150)) * ease(t, 0.1, 0.6)
    # She turns to the board on "board", and back.
    yaw += math.radians(-25) * ease(t, T_BOARD - 0.2, T_BOARD + 0.2) * (1 - ease(t, T_GOING, T_GOING + 0.4))
    return MOCHI_SPOT, yaw


# The order sheet, the tags and the copy ---------------------------------------------------------
TAGS = SET["tags"]
for t_ in TAGS.values():
    mw = t_.matrix_world.copy()
    t_.parent = None
    t_.matrix_world = mw
TAG_HOME = {k: v.location.copy() for k, v in TAGS.items()}
COPY_TOP = SET["copy_top"]


def place_sheet(t):
    # Every line is already struck: the last pizza went in before frame 0.
    for s in SET["strikes"]:
        s.scale = (1, 1, 1)
    # The board's last line blinks off in the first second.
    lines = SET["board_lines"]
    for k, o in enumerate(lines):
        if k < len(lines) - 1:
            o.hide_render = True
        else:
            on = t < 0.55 or (0.7 < t < 0.85)
            o.hide_render = not on
            SET["board_slots"][k].hide_render = on
    SET["board_glow"].data.energy = 6.0 if t < 0.85 else 0.8
    # Pip lifts his tag to look under it: the same struck sheet.
    tg = TAGS["todo"]
    lift = ease(t, LIFT0, LIFT1) * (1 - ease(t, DROP0, DROP1))
    tg.location = TAG_HOME["todo"] + Vector((0.0, -0.012 * lift, 0.004 * lift))
    tg.rotation_euler = (-0.9 * lift, 0, 0.12 * lift)
    # The copy feeds out, and the todo tag jumps onto it.
    k = ease(t, PRINT0, PRINT1)
    SET["copy"].scale = (1, 1, max(0.001, k))
    j = ease(t, JUMP0, JUMP1)
    if t >= JUMP0:
        a = TAG_HOME["todo"]
        b = COPY_TOP + Vector((0.0, -0.006, 0.006))
        p = a.lerp(b, j)
        p.z += 0.07 * math.sin(math.pi * j)
        tg.location = p
        tg.rotation_euler = (0, 0, 3.0 * math.sin(math.pi * j) * 0.4)


def place_pizza(t):
    a, b = SET["belt_in"], SET["belt_exit"]
    k = lin(t, -1.0, 2.2)
    SET["last_pizza"].location = a.lerp(b, k)


# Cameras -------------------------------------------------------------------------------------
def V(*a):
    return Vector(a)


def aim(loc, at, lens, fstop, focus, shift=0.0):
    bodega.aim(cam, tuple(loc), tuple(at), lens, fstop, tuple(focus))
    cam.data.shift_y = shift


def push(a, b, t, t0, t1):
    k = ease(t, t0, t1) * 0.4 + 0.6 * lin(t, t0, t1)
    return a.lerp(b, k)


def handheld(t, amt):
    if not amt:
        return
    d = math.radians(0.35) * amt
    rx = d * (0.6 * math.sin(t * 1.3) + 0.3 * math.sin(t * 3.7 + 1.1) + 0.1 * math.sin(t * 9.1 + 0.4))
    rz = d * (0.6 * math.sin(t * 1.1 + 2.0) + 0.3 * math.sin(t * 4.3 + 0.7) + 0.1 * math.sin(t * 8.3 + 1.9))
    cam.rotation_euler.rotate_axis("X", rx)
    cam.rotation_euler.rotate_axis("Y", rz)


MID = V(-0.03, 0.30, 0.50)


def wide(t, t0, t1, near=False):
    a = V(0.02, -1.30, 0.52) if not near else V(0.0, -1.15, 0.52)
    b = a + V(0.0, 0.12, 0.0)
    aim(push(a, b, t, t0, t1), V(-0.03, 0.70, 0.60), 24, 8.0, V(0.0, 0.16, 0.48), 0.0)


def mcu(who, t, t0, t1, tight=False):
    spot = PIP_SPOT if who == "pip" else MOCHI_SPOT
    side = -0.18 if who == "pip" else 0.18
    d = 1.05 if not tight else 0.92
    a = V(spot.x + side, spot.y - d, 0.56)
    b = V(spot.x + side * 0.9, spot.y - d + 0.07, 0.555)
    aim(push(a, b, t, t0, t1), V(spot.x, spot.y + 0.4, 0.56), 35 if not tight else 40, 6.3,
        V(spot.x, spot.y, 0.50), 0.08)


def sheet_insert(t, t0, t1, tight=False):
    at = SHEET + V(0.0, 0.0, 0.05 if tight else 0.0)
    a = V(SHEET.x + 0.06, SHEET.y - (0.80 if tight else 0.95), SHEET.z - 0.02)
    b = V(SHEET.x + 0.04, SHEET.y - (0.68 if tight else 0.84), SHEET.z - 0.02)
    aim(push(a, b, t, t0, t1), at, 50, 6.3, at, 0.0)


def board_shot(t, t0, t1):
    at = BOARD
    a = V(BOARD.x - 0.35, BOARD.y - 1.6, 0.86)
    b = V(BOARD.x - 0.30, BOARD.y - 1.4, 0.88)
    aim(push(a, b, t, t0, t1), at + V(0, 0, -0.15), 35, 6.3, at, 0.05)


def window_shot(t, t0, t1):
    """Pip in the foreground, panicking; the riders through the glass."""
    a = V(0.85, -0.65, 0.58)
    b = V(0.80, -0.55, 0.57)
    aim(push(a, b, t, t0, t1), V(-1.2, WALL_Y + 0.4, 0.45), 32, 6.3, V(0.30, 0.16, 0.5), 0.06)


def printer_insert(t, t0, t1):
    at = V(0.10, 0.68, 0.71)
    a = V(-0.03, -0.30, 0.71)
    b = V(-0.02, -0.20, 0.71)
    aim(push(a, b, t, t0, t1), at, 30, 7.0, at, 0.0)


def oven_open(t, t0, t1):
    """Frame 0: the last pizza rolls out of the oven past Pip, and the wide
    opens up as Mochi turns."""
    wide(t, t0, t1)


SHOTS = [
    (0.0, S[2] - 0.1, lambda t: oven_open(t, 0.0, S[2]), 0.5),
    (S[2] - 0.1, S[3] - 0.1, lambda t: mcu("pip", t, S[2] - 0.1, S[3]), 0.0),
    (S[3] - 0.1, T_TODO - 0.25, lambda t: mcu("mochi", t, S[3] - 0.1, T_TODO), 0.0),
    (T_TODO - 0.25, S[4] - 0.1, lambda t: sheet_insert(t, T_TODO - 0.25, S[4]), 0.0),
    (S[4] - 0.1, S[5] - 0.1, lambda t: mcu("pip", t, S[4] - 0.1, S[5], tight=True), 0.0),
    (S[5] - 0.1, T_CLIPS + 0.2, lambda t: mcu("mochi", t, S[5] - 0.1, T_CLIPS), 0.0),
    (T_CLIPS + 0.2, T_EVERY - 0.1, lambda t: sheet_insert(t, T_CLIPS + 0.2, T_EVERY, tight=True), 0.0),
    (T_EVERY - 0.1, S[6] - 0.1, lambda t: board_shot(t, T_EVERY - 0.1, S[6]), 0.0),
    (S[6] - 0.1, LIFT0 - 0.2, lambda t: mcu("pip", t, S[6] - 0.1, LIFT0), 0.0),
    (LIFT0 - 0.2, S[7] + 0.9, lambda t: sheet_insert(t, LIFT0 - 0.2, S[7] + 1.0, tight=True), 0.0),
    (S[7] + 0.9, S[8] - 0.1, lambda t: mcu("mochi", t, S[7] + 0.9, S[8], tight=True), 0.0),
    (S[8] - 0.1, S[9] - 0.1, lambda t: window_shot(t, S[8] - 0.1, S[9]), 1.0),
    (S[9] - 0.1, PRINT0 - 0.3, lambda t: mcu("mochi", t, S[9] - 0.1, PRINT0), 0.0),
    (PRINT0 - 0.3, JUMP1 + 0.4, lambda t: printer_insert(t, PRINT0 - 0.3, JUMP1 + 0.4), 0.0),
    (JUMP1 + 0.4, S[10] - 0.1, lambda t: wide(t, JUMP1 + 0.4, S[10], near=True), 0.0),
    (S[10] - 0.1, S[11] - 0.1, lambda t: mcu("pip", t, S[10] - 0.1, S[11], tight=True), 0.3),
    (S[11] - 0.1, END + 1, lambda t: wide(t, S[11] - 0.1, END), 0.0),
]


def place(frame):
    t = frame / FPS
    scene.frame_set(frame)
    pizzeria.animate(SET, t)
    crowd.sway(RIDERS, t, calm=0.6)
    loc, yaw = pip_where(t)
    rigged.place(pip, loc, yaw)
    mloc, myaw = mochi_where(t)
    rigged.place(mochi, mloc, myaw)
    rigged.pose(pip, "idle", 0.4 + t)
    rigged.pose(mochi, "idle", 1.3 + t)
    rigged.steady(pip, keep=0.06)
    rigged.steady(mochi, keep=0.06)
    for who, key, ph in ((pip, "pip", 0.0), (mochi, "mochi", 1.7)):
        beat = max(0.0, env(key, t, avg=3) - env(key, t, avg=24))
        rigged.layer(who, nod=0.12 * min(beat, 0.5), sway=0.006 * math.sin(t * 0.9 + ph))
    bpy.context.view_layer.update()
    for who, key in ((pip, "pip"), (mochi, "mochi")):
        lift, out = gesture(key, t)
        if who is pip and S[8] - 0.1 < t < E[8] + 0.2:
            lift, out = (0.9, 0.9), (0.6, 0.6)     # hands up: the addresses
        rigged.arms(who, spread=0.85, forward=0.35, lift=lift, out=out)
    place_sheet(t)
    place_pizza(t)
    for start, end, fn, shake in SHOTS:
        if start <= t < end:
            fn(t)
            handheld(t, shake)
            break
    bpy.context.view_layer.update()
    for who, key, rows in ((pip, "pip", PIP_FACE), (mochi, "mochi", MOCHI_FACE)):
        p = track(rows, t)
        face.express(who, p, blink=blink(key, t))
        rigged.speak(who, max(env(key, t), p["jaw"]))
    pe, me = face.eye_point(pip), face.eye_point(mochi)
    # Eyes: on each other in the talk, on the thing when there is a thing.
    face.look(pip, me)
    face.look(mochi, pe)
    if t < 0.4:
        face.look(pip, SET["last_pizza"].location)
        face.look(mochi, V(-1.2, WALL_Y + 0.5, 0.4))
    if T_BOARD - 0.1 < t < T_GOING:
        face.look(mochi, BOARD)
    if LIFT0 - 0.3 < t < DROP1 or T_TODO - 0.2 < t < T_TODO + 1.2:
        face.look(pip, SHEET)
    if S[8] - 0.1 < t < E[8] + 0.2:
        face.look(pip, V(-1.2, WALL_Y + 0.5, 0.45))
    if PRINT0 < t < JUMP1 + 0.3:
        face.look(pip, PRINTER + V(0, 0, 0.2))
        face.look(mochi, PRINTER + V(0, 0, 0.2))
    if t > T_KNOCK + 0.4:
        face.look(pip, V(-1.4, WALL_Y + 0.5, 0.5))
    bpy.context.view_layer.update()


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print("END", END, "FRAMES", FRAMES, flush=True)
    if os.environ.get("FRAMES"):
        frames = [int(v) for v in os.environ["FRAMES"].split(",") if v]
    else:
        frames = range(int(os.environ.get("FIRST", "0")), int(os.environ.get("LAST", str(FRAMES - 1))) + 1)
    for f in frames:
        place(f)
        scene.render.filepath = os.path.join(OUT, f"f{f:04d}.jpg")
        bpy.ops.render.render(write_still=True)
        print("FRAME", f, flush=True)
