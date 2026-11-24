"""VR73, I deleted 12 banned users' orders and it deleted all 1,000,000: the night office, animated to the voice.

Built on VR70's room and cast (`scripts/blender/leaked-password/desk.py`) and
VR72's film (`scripts/blender/hr-bot/film.py`), with the editor hidden. What is
new:

- The wall screen is a texture: frame n of the `VR73-Screen` Remotion
  composition (`src/vertical/73-banned-orders/Screen.tsx`), rendered to
  `out/vr73/screen/element-NNNN.jpeg`, is mapped onto the screen at frame n
  here. Left, Tara's psql session; right, what the line is about. Every
  Postgres result on it is from `runs/subquery-01.json`.
- On the desk, the orders table as a rack of paper order slips. They topple
  when DELETE 1000000 prints, stand back up on her ROLLBACK, and only the two
  stamped slips, the banned users' orders, fall on DELETE 240. The rack is a
  picture of the table, not a count: there is no number on it.

Rendered at 30 fps, the reel's own rate. Every move eases over at least five
frames, so nothing hops for a single frame (VR71's flicker).

Rules this file keeps:
- Text a viewer has to read is in focus, and never sits behind the caption.
- Eyes act. Nobody's eyes are shut for longer than a blink.
- Paws stay off faces.

Usage:
    FIRST=0 LAST=2302 /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup \\
        -P scripts/blender/banned-orders/film.py
    FRAMES=0,60,120 renders only those frames. COVER=1 uses the cover framing.
"""
import array
import json
import math
import os
import sys
import wave

import bpy
from mathutils import Vector

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "leaked-password"))
import desk as D  # noqa: E402

O = D.O
plushie = O.plushie
ROOT = D.ROOT
EPISODE = os.path.join(ROOT, "curriculum/vertical/73-banned-orders")
AUDIO = os.path.join(EPISODE, "audio")
OUT = os.environ.get("OUT", os.path.join(ROOT, "out/vr73/office"))
SCREEN_DIR = os.path.join(ROOT, "out/vr73/screen")
FPS = 30
RUN = json.load(open(os.path.join(EPISODE, "runs", "subquery-01.json")))
assert all(RUN["checks"].values()), RUN["checks"]

scene = O.scene
scene.render.fps = FPS
scene.render.image_settings.compression = 15
tara, ravi = O.tara, O.ravi
TAKE = json.load(open(os.path.join(AUDIO, "take-map.json")))
WORDS = json.load(open(os.path.join(AUDIO, "captions", "take.json")))
assert len(TAKE) == 14, len(TAKE)


# Timing helpers --------------------------------------------------------------


def ease(t, a, b):
    p = max(0.0, min(1.0, (t - a) / (b - a)))
    return p * p * (3 - 2 * p)


def track(t, points):
    """Ease between (time, value) keys. Values may be numbers or tuples."""
    if t <= points[0][0]:
        return points[0][1]
    for (a, va), (b, vb) in zip(points, points[1:]):
        if t < b:
            k = ease(t, a, b)
            if isinstance(va, (tuple, list, Vector)):
                return tuple(x + (y - x) * k for x, y in zip(va, vb))
            return va + (vb - va) * k
    return points[-1][1]


def pulse(t, at, length, height=1.0):
    if not at <= t < at + length:
        return 0.0
    return height * math.sin(math.pi * (t - at) / length)


def bare(text):
    return "".join(c for c in text.lower() if c.isalnum())


def W(text, after=0.0):
    """When this word starts, the first time after `after` seconds."""
    for w in WORDS:
        first = w["text"].split()[0] if w["text"].split() else ""
        if w["startMs"] / 1000 >= after - 0.05 and bare(text) in (bare(w["text"]), bare(first)):
            return w["startMs"] / 1000
    raise KeyError(text)


S = [None] + [row["startS"] for row in TAKE]
E = [None] + [row["endS"] for row in TAKE]
END = TAKE[13]["endS"] + 1.6
FRAMES = int(END * FPS)


# Voice -----------------------------------------------------------------------


def speaker_at(t):
    for row in TAKE:
        if row["startS"] <= t < row["endS"] + 0.08:
            return row["speaker"]
    return None


def load_envelopes():
    total = FRAMES + 2
    env = {"tara": [0.0] * total, "ravi": [0.0] * total}
    w = wave.open(os.path.join(AUDIO, "master", "take.wav"))
    rate, width, channels = w.getframerate(), w.getsampwidth(), w.getnchannels()
    assert width == 2, width
    data = array.array("h")
    data.frombytes(w.readframes(w.getnframes()))
    step = rate // FPS * channels
    for f in range(total):
        chunk = data[f * step : (f + 1) * step : 6]
        if not chunk:
            break
        rms = math.sqrt(sum(v * v for v in chunk) / len(chunk)) / 32768
        db = 20 * math.log10(max(rms, 1e-5))
        who = speaker_at(f / FPS)
        if who:
            env[who][f] = max(0.0, min(1.0, (db + 44) / 26))
    for who, values in env.items():
        smooth = values[:]
        for i in range(1, len(values)):
            rise = 0.7 if values[i] > smooth[i - 1] else 0.38
            smooth[i] = smooth[i - 1] + (values[i] - smooth[i - 1]) * rise
        env[who] = smooth
    return env


def load_shapes():
    total = FRAMES + 2
    shapes = [0.0] * total
    for token in WORDS:
        word = token["text"].lower()
        rounded = sum(word.count(c) for c in "ouw")
        flat = sum(word.count(c) for c in "aei")
        shape = 0.85 if rounded > flat else 0.1
        for f in range(int(token["startMs"] / 1000 * FPS), min(total, int(token["endMs"] / 1000 * FPS) + 1)):
            shapes[f] = shape
    return shapes


ENV = load_envelopes()
SHAPES = load_shapes()


def blink_at(t, times, length=0.15):
    for b in times:
        if b <= t < b + length:
            return math.sin(math.pi * (t - b) / length)
    return 0.0


def blinks(start, gap):
    out, t = [], start
    while t < END:
        out.append(round(t, 2))
        t += gap + 0.9 * math.sin(t * 3.7)
    return tuple(out)


TARA_BLINKS = blinks(2.3, 3.3)
RAVI_BLINKS = blinks(3.1, 3.6)


# Beats: the same rules as Screen.tsx -------------------------------------------

T_RESULT = 0.45
T_MILLION = W("million", 0)
T_TABLE = W("table", S[3])
T_BORROWS = W("borrows", S[4])
T_PLAN = W("plan", S[6])
T_READING = W("reading", S[6])
T_NIGHTLY = W("nightly", S[7])
T_TWO = W("two", S[7])
T_MARCH = W("march", S[8])
T_TONIGHT = W("tonight", S[9])
T_FIX = W("fix", S[10])
T_ERROR = W("error", S[11])
T_HINT = W("hint", S[11])
T_DONT = W("don't", S[12])
T_SAME = W("same", S[12])
T_WANT = W("want", S[12])
T_BID = W("b.id", S[12])
T_240 = W("240", S[13])
T_COMMITTED = W("committed", S[13])
T_RUN14 = W("run", S[14])
T_OWN = W("own", S[14])
T_FAILS = W("fails", S[14])

TYPING = [
    (S[6] + 0.05, S[6] + 0.6),
    (S[10] + 0.1, S[10] + 0.55),
    (S[10] + 0.85, S[10] + 1.1),
    (S[10] + 1.3, E[10] - 0.1),
    (T_SAME - 0.05, T_SAME + 0.35),
    (T_SAME + 0.5, T_SAME + 0.7),
    (T_BID - 0.25, T_BID + 0.1),
    (T_COMMITTED - 0.55, T_COMMITTED - 0.15),
    (T_RUN14, T_OWN + 0.1),
]
SENDS = [b for _, b in TYPING]
T_ROLLBACK = S[10] + 0.65
T_DELETE_240 = S[13] - 0.15
# The stamped slips fall once DELETE 240 has been read in the pane shot.
T_STAMP = T_DELETE_240 + 0.75
assert RUN["banned"]["result"] == "DELETE 1000000" and RUN["qualified_right"]["result"] == "DELETE 240"


# The wall screen ---------------------------------------------------------------

for o in bpy.data.objects:
    if o.name.startswith(("editor ", "terminal ", "rule", "tab", "insert bg", "cursor")):
        o.hide_render = True
D.clear_screen()
SCREEN_IMG = bpy.data.images.load(os.path.join(SCREEN_DIR, "element-0000.jpeg"))
SCREEN_MAT = bpy.data.materials.new("vr73 screen")
SCREEN_MAT.use_nodes = True
nodes, links = SCREEN_MAT.node_tree.nodes, SCREEN_MAT.node_tree.links
nodes.clear()
tex = nodes.new("ShaderNodeTexImage")
tex.image = SCREEN_IMG
tex.interpolation = "Cubic"
emit = nodes.new("ShaderNodeEmission")
emit.inputs["Strength"].default_value = 1.3
out = nodes.new("ShaderNodeOutputMaterial")
links.new(tex.outputs["Color"], emit.inputs["Color"])
links.new(emit.outputs["Emission"], out.inputs["Surface"])
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, D.FACE - 0.002, D.SZ), rotation=(math.pi / 2, 0, 0))
SCREEN_PLANE = bpy.context.active_object
SCREEN_PLANE.name = "vr73 screen"
SCREEN_PLANE.scale = (D.SW, D.SH, 1)
SCREEN_PLANE.data.materials.append(SCREEN_MAT)


def screen(frame):
    path = os.path.join(SCREEN_DIR, f"element-{min(frame, FRAMES - 1):04d}.jpeg")
    if SCREEN_IMG.filepath != path:
        SCREEN_IMG.filepath = path
        SCREEN_IMG.reload()


# The desk: the orders table as a rack of slips ----------------------------------

HIDE = ("track", "rail", "commit", "block", "card", "hash", "link", "main flag", "flag")
for o in bpy.data.objects:
    if o.name.startswith(HIDE):
        o.hide_render = True
        for c in o.children_recursive:
            c.hide_render = True

DZ = O.DESK_Z
material, box = D.material, D.box
WOOD = material("rack wood", "#6E4A32", 0.55)
PAPER = material("slip paper", "#EFE9DC", 0.7)
INK = material("slip ink", "#3A3430", 0.6)
STAMP = material("slip stamp", "#2B2F3A", 0.45)

N_SLIPS = 16
STAMPED = (4, 11)  # the banned users' orders
RACK_Y, PITCH = -1.06, 0.046
SLIP_W, SLIP_H = 0.036, 0.074
RACK_X0 = -PITCH * (N_SLIPS - 1) / 2
RACK = O.empty("rack", (0, RACK_Y, DZ))
box("rack base", (0, 0, 0.006), (PITCH * N_SLIPS + 0.05, 0.07, 0.012), WOOD, 0.004, parent=RACK)
box("rack back", (0, 0.030, 0.020), (PITCH * N_SLIPS + 0.05, 0.008, 0.028), WOOD, 0.003, parent=RACK)
SLIPS = []
for i in range(N_SLIPS):
    root = O.empty(f"slip {i}", (RACK_X0 + PITCH * i, RACK_Y - 0.012, DZ + 0.012))
    box(f"slip body {i}", (0, 0, SLIP_H / 2), (SLIP_W, 0.002, SLIP_H), PAPER, 0.001, parent=root)
    for r in range(4):
        w = SLIP_W * (0.78 if r % 2 == 0 else 0.55)
        box(f"slip line {i} {r}", (-(SLIP_W * 0.78 - w) / 2, -0.0013, SLIP_H - 0.016 - 0.012 * r), (w, 0.0005, 0.004), INK, 0, parent=root)
    if i in STAMPED:
        box(f"slip stamp {i}", (0, -0.0014, 0.022), (SLIP_W * 0.8, 0.0006, 0.018), STAMP, 0.001, parent=root)
    SLIPS.append(root)


def slip_angle(i, t):
    """How far slip i has toppled toward the camera, 0 standing, 1 flat."""
    down = ease(t, T_RESULT + 0.025 * i, T_RESULT + 0.025 * i + 0.24)
    down *= 1 - ease(t, T_ROLLBACK + 0.02 * i, T_ROLLBACK + 0.02 * i + 0.3)
    if i in STAMPED:
        j = STAMPED.index(i)
        down = max(down, ease(t, T_STAMP + 0.08 * j, T_STAMP + 0.08 * j + 0.26))
    return down


def desk(t):
    for i, root in enumerate(SLIPS):
        k = slip_angle(i, t)
        # A slip that has fallen rests on the one in front, so it never lies quite flat.
        root.rotation_euler = (1.38 * k, 0, 0.02 * math.sin(i * 1.7) * k)


# Tara ------------------------------------------------------------------------

TO_RAVI = 0.46
AT_RAVI, AT_SCREEN, AT_DESK = (0.55, 0.02), (0.05, 0.85), (0.25, -0.75)
K_L, K_R = (-0.44, -0.66, 1.36), (-0.62, -0.66, 1.36)
UP_L, UP_R = (-0.36, -0.58, 1.48), (-0.66, -0.58, 1.48)  # off the keys, presenting

tara_turn = [
    (0, 0.10), (S[2], 0.12), (S[2] + 0.4, TO_RAVI), (S[3] + 1.0, 0.18), (S[4], TO_RAVI), (S[5] + 0.3, 0.16), (S[6] + 0.8, 0.10),
    (S[7], 0.12), (S[7] + 0.9, TO_RAVI), (S[9], 0.15), (S[9] + 1.6, TO_RAVI), (S[10], 0.10), (S[11], 0.12), (T_HINT + 0.2, TO_RAVI),
    (S[12], TO_RAVI), (T_SAME, 0.10), (S[13] + 1.0, TO_RAVI), (S[14], TO_RAVI), (T_RUN14, 0.12), (END - 1.4, TO_RAVI), (END, TO_RAVI),
]
tara_look = [
    (0, AT_SCREEN), (S[2] + 0.4, AT_RAVI), (S[3] + 1.0, AT_SCREEN), (S[4], AT_RAVI), (S[5] + 0.3, AT_SCREEN), (S[7] + 0.9, AT_RAVI),
    (S[9], AT_SCREEN), (S[9] + 1.6, AT_RAVI), (S[10], AT_SCREEN), (T_HINT + 0.2, AT_RAVI), (T_SAME, AT_SCREEN), (S[13] + 1.0, AT_RAVI),
    (T_RUN14, AT_SCREEN), (END - 1.4, AT_RAVI), (END, AT_RAVI),
]
tara_lid = [(0, 0.0), (S[5], 0.12), (S[6], 0.0), (S[9], 0.12), (S[10], 0.04), (S[13], 0.10), (END, 0.08)]
tara_smile = [
    (0, -0.7), (S[3], -0.3), (S[3] + 1.0, -0.5), (S[5], -0.35), (S[7], -0.85), (S[9], -0.6), (T_TONIGHT, -0.8), (S[11], 0.2),
    (T_HINT, 0.45), (S[12], 0.1), (T_SAME, -0.4), (S[13], 0.4), (T_240 + 0.6, 0.6), (S[14], 0.4), (END, 0.5),
]
tara_wide = [
    (0, 1.0), (S[2], 0.85), (S[3], 0.45), (S[4], 0.5), (S[5], 0.4), (S[6], 0.6), (S[7], 1.0), (S[8], 0.75), (S[9], 0.5),
    (T_TONIGHT, 0.9), (S[10], 0.6), (S[11], 0.5), (T_HINT, 0.7), (S[12], 0.9), (S[13], 0.4), (END, 0.2),
]
tara_worry = [
    (0, 1.0), (S[3], 0.55), (S[3] + 1.0, 0.75), (S[5], 0.5), (S[7], 1.0), (S[9], 0.7), (T_TONIGHT, 1.0), (S[10], 0.7), (S[11], 0.2),
    (T_HINT, 0.0), (S[12], 0.5), (S[13], 0.0), (END, 0.0),
]
tara_lean = [(0, 0.10), (S[2], 0.0), (S[3], -0.04), (S[5], 0.04), (S[7], 0.10), (S[9], 0.04), (S[11], 0.06), (S[13], 0.0), (END, 0.04)]
GASPS = [T_RESULT - 0.1, S[7] - 0.1, T_DONT - 0.05]


def keys_down(t):
    """How far each paw is pressed into the keys: one press per 0.22 s, each over 6 frames, never a single-frame hop."""
    k = max(ease(t, a - 0.15, a) * (1 - ease(t, b, b + 0.15)) for a, b in TYPING)
    if k <= 0:
        return 0.0, 0.0
    press = lambda phase: math.sin(math.pi * min(1.0, ((t + phase) % 0.22) / 0.20)) ** 2  # noqa: E731
    return 0.006 * k * press(0.0), 0.006 * k * press(0.11)


# Off the keys, presenting the screen: the borrowed column, the hint.
PRESENT = [(S[3] + 0.9, S[4] - 0.2), (T_HINT - 0.3, E[11] + 0.2)]


def pose_tara(t, f):
    jaw = ENV["tara"][f]
    gasp = sum(pulse(t, g, 0.5) for g in GASPS)
    worry = track(t, tara_worry)
    plushie.set_face(
        tara,
        turn=track(t, tara_turn),
        lean=track(t, tara_lean),
        tilt=0.06 * pulse(t, S[3], 0.9) + 0.06 * pulse(t, S[5], 1.2) + 0.05 * pulse(t, S[11], 1.0),
        squash=0.012 * math.sin(t * 1.7) + 0.05 * gasp,
        wide=track(t, tara_wide),
        lid=track(t, tara_lid),
        squint=0.4 * max(0.0, track(t, tara_smile) - 0.4),
        look=track(t, tara_look),
        pupil=1.0 - 0.25 * gasp,
        brow_up=0.35 * track(t, tara_wide) + 0.2 * worry,
        brow_tilt=0.75 * worry,
        smile=track(t, tara_smile),
        open_=max(jaw * 0.85, 0.4 * gasp),
        round_=SHAPES[f],
        blink=blink_at(t, TARA_BLINKS),
        blush=1.0 + 0.3 * ease(t, S[7], S[8]) * (1 - ease(t, S[11], S[12])),
    )
    up = max(ease(t, a, a + 0.3) * (1 - ease(t, b, b + 0.4)) for a, b in PRESENT)
    dl, dr = keys_down(t)
    left = Vector(K_L).lerp(Vector(UP_L), up) + Vector((0, 0, -dl))
    right = Vector(K_R).lerp(Vector(UP_R), up) + Vector((0, 0, -dr))
    plushie.set_arm(tara, "L", left)
    plushie.set_arm(tara, "R", right)
    lag = 0.14
    sway = (track(t, tara_turn) - track(t - lag, tara_turn)) * 0.9
    nod = (track(t, tara_lean) - track(t - lag, tara_lean)) * 2.4
    O.SPROUT.rotation_euler = (max(-0.7, min(0.7, nod)) + 0.04 * math.sin(t * 2.3), max(-0.8, min(0.8, -sway)) + 0.05 * math.sin(t * 1.7 + 1), 0)
    O.ENTER.location = O.ENTER_HOME + Vector((0, 0, -0.008 * sum(pulse(t, s - 0.05, 0.2) for s in SENDS)))


# Ravi ------------------------------------------------------------------------

TO_TARA = -0.46
AT_TARA = (-0.55, 0.0)
R_DESK_L, R_DESK_R = (0.86, -0.54, 1.36), (0.40, -0.54, 1.36)
R_POINT = (0.12, -0.50, 1.56)  # toward the screen, low and wide of his face
R_OPEN = (0.28, -0.88, 1.35)  # palm up over the desk, below his chin from every camera here

ravi_turn = [
    (0, TO_TARA), (S[3] + 1.0, TO_TARA), (S[3] + 1.5, -0.12), (S[4], TO_TARA), (S[6], TO_TARA), (S[6] + 0.4, -0.15), (S[7], TO_TARA),
    (S[7] + 1.0, -0.12), (S[8], TO_TARA), (S[11] + 0.5, -0.12), (S[12], TO_TARA), (END, TO_TARA),
]
ravi_look = [
    (0, AT_TARA), (S[3] + 1.5, (0.0, 0.85)), (S[4], AT_TARA), (S[6] + 0.4, (-0.2, 0.85)), (S[7], AT_TARA), (S[7] + 1.0, (0.1, 0.85)),
    (S[8], AT_TARA), (S[11] + 0.5, (-0.1, 0.85)), (S[12], AT_TARA), (END, AT_TARA),
]
ravi_smile = [(0, -0.2), (S[2], -0.45), (S[4], -0.3), (S[8], -0.35), (S[10], -0.2), (S[12], -0.3), (S[13], 0.1), (S[14], 0.35), (END, 0.55)]
ravi_lid = [(0, 0.10), (S[4], 0.18), (S[6], 0.12), (S[10], 0.15), (S[12], 0.05), (S[13], 0.12), (END, 0.12)]
ravi_lean = [(0, 0.04), (S[2], 0.14), (S[3], 0.06), (S[4], 0.10), (S[8], 0.10), (S[10], 0.12), (S[12], 0.16), (S[13], 0.06), (END, 0.03)]
ravi_arm_r = [
    (0, R_DESK_R), (S[6] - 0.1, R_DESK_R), (S[6] + 0.35, R_POINT), (S[7] - 0.3, R_POINT), (S[7] + 0.1, R_DESK_R),
    (S[10] + 0.1, R_DESK_R), (S[10] + 0.5, R_OPEN), (S[11] - 0.4, R_OPEN), (S[11], R_DESK_R),
    (T_DONT - 0.1, R_DESK_R), (T_DONT + 0.25, R_POINT), (T_WANT - 0.2, R_POINT), (T_WANT + 0.2, R_DESK_R),
    (S[14] + 0.2, R_DESK_R), (S[14] + 0.6, R_OPEN), (END - 0.6, R_OPEN), (END, R_DESK_R),
]


def pose_ravi(t, f):
    jaw = ENV["ravi"][f]
    alarm = ease(t, T_RESULT + 0.2, T_RESULT + 0.6) * (1 - ease(t, S[3], S[3] + 0.5))
    alarm = max(alarm, ease(t, T_TWO, T_TWO + 0.3) * (1 - ease(t, S[8] + 1.0, S[8] + 1.6)))
    sharp = ease(t, T_DONT - 0.1, T_DONT + 0.15) * (1 - ease(t, T_SAME, T_SAME + 0.5))
    puzzled = ease(t, S[8], S[8] + 0.4) * (1 - ease(t, S[9] + 0.8, S[9] + 1.4))
    plushie.set_face(
        ravi,
        turn=track(t, ravi_turn),
        lean=track(t, ravi_lean),
        tilt=0.05 * math.sin(t * 0.8) + 0.08 * puzzled,
        squash=0.010 * math.sin(t * 1.3 + 1),
        wide=0.6 * alarm + 0.4 * sharp,
        lid=track(t, ravi_lid) * (1 - alarm) * (1 - sharp),
        squint=0.35 * max(0.0, track(t, ravi_smile) - 0.45),
        look=track(t, ravi_look),
        brow_up=0.15 + 0.4 * alarm + 0.3 * sharp,
        brow_tilt=0.45 * puzzled + 0.25 * ease(t, S[4], S[4] + 0.4) * (1 - ease(t, S[5], S[5] + 0.6)),
        smile=track(t, ravi_smile),
        open_=jaw * 0.8,
        round_=SHAPES[f],
        blink=blink_at(t, RAVI_BLINKS),
        blush=1.0,
    )
    plushie.set_arm(ravi, "L", Vector(R_DESK_L))
    plushie.set_arm(ravi, "R", Vector(track(t, ravi_arm_r)))
    lag = 0.12
    sway = (track(t, ravi_turn) - track(t - lag, ravi_turn)) * 0.9
    tip = (track(t, ravi_lean) - track(t - lag, ravi_lean)) * 2.6
    O.POM.rotation_euler = (max(-0.6, min(0.6, tip)), max(-0.6, min(0.6, -sway)), 0)


def room(t):
    O.SCREEN_LIGHT.data.energy = 45
    O.BULB_GLOW.default_value = 10


# Camera ----------------------------------------------------------------------


def shot(start, end, *keys):
    return (start, end, keys)


def push(base, forward=0.0, side=0.0, up=0.0, lens=0.0, aim=(0, 0, 0)):
    loc, at, lens0, stop, focus = base
    d = (Vector(at) - Vector(loc)).normalized()
    right = d.cross(Vector((0, 0, 1))).normalized()
    new = Vector(loc) + d * forward + right * side + Vector((0, 0, up))
    return (tuple(new), tuple(Vector(at) + Vector(aim)), lens0 + lens, stop, focus)


def close(base, k):
    return push(base, 0.32 * k, lens=6 * k)


FACE = D.FACE
TOP = D.SZ + D.SH / 2
TARA_EYES = (-0.48, -0.30, 1.67)
LEFT_X, RIGHT_X = -0.483, 0.483  # the two panes' centres
SCREEN_AT = (-0.05, FACE, 2.50)


def pane(x, z, lens):
    """A pane filling the frame's width, its lines at z. The frame's centre sits
    below the text so the caption band above it stays clear."""
    return ((x, -2.15, z - 0.06), (x, FACE, z - 0.06), lens, 8.0, (x, FACE, z))


# The left pane's top lines after a clear, and its scrolled bottom; the right pane's top.
L_TOP = pane(LEFT_X, TOP - 0.30, 62)
L_LOW = pane(LEFT_X, TOP - 0.47, 60)  # the whole window between the caption and y 1500
R_TOP = pane(RIGHT_X, TOP - 0.36, 62)
WIDE = ((-0.05, -2.45, 2.36), (-0.05, FACE, 2.34), 29, 6.3, SCREEN_AT)
# Frame 0: the left pane over both of them and the rack.
TWO = ((-0.20, -2.75, 2.02), (-0.20, FACE, 2.12), 30, 6.3, (-0.3, -0.4, 1.8))
ON_TARA = ((1.55, -2.15, 2.30), (-0.52, -0.10, 1.48), 55, 2.0, TARA_EYES)
OVER = ((0.06, -2.05, 2.42), (0.06, -0.92, 1.60), 25, 8.0, (0.06, -1.0, DZ + 0.04))
# Low over the front of the desk, at the rack.
RACK_SHOT = ((0.0, -2.10, 1.62), (0.0, RACK_Y, DZ + 0.06), 30, 5.6, (0.0, RACK_Y, DZ + 0.05))

SHOTS = [
    shot(0.0, S[2] + 0.3, (0.0, push(TWO, -0.05)), (S[2], push(TWO, 0.12))),
    shot(S[2] + 0.3, S[3] - 0.05, (S[2], push(WIDE, 0.05)), (S[3], push(WIDE, 0.12))),
    shot(S[3] - 0.05, T_TABLE - 0.25, (S[3], close(ON_TARA, 0.3)), (T_TABLE, close(ON_TARA, 0.45))),
    shot(T_TABLE - 0.25, S[4] - 0.05, (T_TABLE, push(R_TOP, -0.12)), (S[4], push(R_TOP, 0.0))),
    shot(S[4] - 0.05, S[5] - 0.05, (S[4], push(L_TOP, -0.10)), (S[5], push(L_TOP, 0.02))),
    shot(S[5] - 0.05, S[6] - 0.05, (S[5], push(R_TOP, -0.10)), (S[6], push(R_TOP, 0.02))),
    shot(S[6] - 0.05, T_PLAN - 0.1, (S[6], push(OVER, 0.0)), (T_PLAN, push(OVER, 0.04))),
    shot(T_PLAN - 0.1, S[7] - 0.05, (T_PLAN, push(L_TOP, -0.12)), (S[7], push(L_TOP, 0.04))),
    shot(S[7] - 0.05, T_NIGHTLY + 0.3, (S[7], close(ON_TARA, 0.35)), (T_NIGHTLY + 0.3, close(ON_TARA, 0.5))),
    shot(T_NIGHTLY + 0.3, S[8] - 0.05, (T_NIGHTLY, push(R_TOP, -0.10)), (S[8], push(R_TOP, 0.04))),
    shot(S[8] - 0.05, T_MARCH + 0.5, (S[8], push(OVER, 0.0)), (T_MARCH, push(OVER, 0.05))),
    shot(T_MARCH + 0.5, T_TONIGHT - 0.1, (T_MARCH, push(R_TOP, -0.06, up=-0.1)), (T_TONIGHT, push(R_TOP, 0.04, up=-0.1))),
    shot(T_TONIGHT - 0.1, S[10] - 0.05, (T_TONIGHT, close(ON_TARA, 0.35)), (S[10], close(ON_TARA, 0.5))),
    shot(S[10] - 0.05, T_ROLLBACK + 1.2, (S[10], push(RACK_SHOT, -0.03)), (T_ROLLBACK + 1.2, push(RACK_SHOT, 0.04))),
    shot(T_ROLLBACK + 1.2, S[11] - 0.05, (T_ROLLBACK, push(L_LOW, -0.08)), (S[11], push(L_LOW, 0.02))),
    shot(S[11] - 0.05, S[12] - 0.05, (S[11], push(L_LOW, 0.0)), (S[12], push(L_LOW, 0.06))),
    shot(S[12] - 0.05, T_SAME - 0.1, (S[12], push(OVER, 0.02)), (T_SAME, push(OVER, 0.06))),
    shot(T_SAME - 0.1, T_WANT - 0.1, (T_SAME, push(R_TOP, -0.08)), (T_WANT, push(R_TOP, 0.02))),
    shot(T_WANT - 0.1, T_DELETE_240 + 0.6, (T_WANT, push(L_LOW, -0.04)), (T_DELETE_240 + 0.6, push(L_LOW, 0.04))),
    shot(T_DELETE_240 + 0.6, T_COMMITTED - 0.6, (T_DELETE_240 + 0.6, push(RACK_SHOT, -0.02)), (T_COMMITTED, push(RACK_SHOT, 0.04))),
    shot(T_COMMITTED - 0.6, S[14] - 0.05, (T_COMMITTED, push(WIDE, 0.04)), (S[14], push(WIDE, 0.12))),
    shot(S[14] - 0.05, T_FAILS - 0.4, (S[14], push(OVER, 0.02)), (T_FAILS, push(OVER, 0.06))),
    shot(T_FAILS - 0.4, END - 1.2, (T_FAILS, push(L_LOW, -0.04)), (END - 1.2, push(L_LOW, 0.04))),
    shot(END - 1.2, END + 1, (END - 1.2, push(WIDE, 0.10)), (END, push(WIDE, 0.02))),
]
# The cover: the same two-shot, aimed higher so DELETE 1000000 clears the title band.
COVER_SHOT = ((-0.20, -2.75, 2.20), (-0.20, FACE, 2.55), 30, 6.3, (-0.3, -0.4, 1.8))


def camera(t):
    for start, end, keys in SHOTS:
        if start <= t < end:
            loc = Vector(track(t, [(k, p[0]) for k, p in keys]))
            at = Vector(track(t, [(k, p[1]) for k, p in keys]))
            lens = track(t, [(k, p[2]) for k, p in keys])
            stop = track(t, [(k, p[3]) for k, p in keys])
            focus = Vector(track(t, [(k, tuple(p[4])) for k, p in keys]))
            loc += Vector((0.002 * math.sin(t * 0.9), 0, 0.0015 * math.sin(t * 1.3 + 1)))
            return loc, at, lens, stop, focus
    raise ValueError(t)


def place(frame):
    t = frame / FPS
    scene.frame_set(frame)
    pose_tara(t, frame)
    pose_ravi(t, frame)
    desk(t)
    screen(frame)
    room(t)
    loc, at, lens, stop, focus = camera(t)
    if os.environ.get("COVER"):
        loc, at, lens, stop, focus = (Vector(v) if isinstance(v, tuple) else v for v in COVER_SHOT)
    O.aim(loc, at, lens, stop, focus)
    bpy.context.view_layer.update()


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print("END", END, "FRAMES", FRAMES, flush=True)
    if os.environ.get("LIST_SHOTS"):
        for i, (a, b, _) in enumerate(SHOTS):
            print("SHOT", i, round(a * FPS), round(b * FPS), flush=True)
        print("STAMP", round(T_STAMP * FPS), "COMMITTED", round(T_COMMITTED * FPS), flush=True)
        raise SystemExit
    if os.environ.get("FRAMES"):
        frames = [int(v) for v in os.environ["FRAMES"].split(",") if v]
    else:
        frames = range(int(os.environ.get("FIRST", "0")), int(os.environ.get("LAST", str(FRAMES - 1))) + 1)
    for f in frames:
        place(f)
        scene.render.filepath = os.path.join(OUT, f"f{f:04d}.png")
        bpy.ops.render.render(write_still=True)
