"""VR75, every shoe in our store just went half price: Egg and Potato's kitchen counter, animated to the voice.

The set and the cast are `scripts/blender/cast/pantry.py`. What this adds:

- The tablet's picture is a texture: frame n of the `VR75-Screen` Remotion
  composition (`src/vertical/75-half-price/Screen.tsx`), rendered to
  `out/vr75/screen/element-NNNN.jpeg`, is mapped onto it at frame n here.
- The shoe boxes' price tags: every tag swings and turns orange when
  UPDATE 2250 prints, swings back to white on the restore, and only the black
  Nike boxes and the black bag turn orange again on UPDATE 360.
- The receipt printer prints a little more paper for every half-price order.

The beats are the same rules as Screen.tsx, worked out again here from the
same word times. Keep the two in step.

Rendered at 30 fps, the reel's own rate. Every move eases over at least five
frames, so nothing hops for a single frame.

Rules this file keeps:
- Text a viewer has to read is in focus, and never sits behind the caption.
- Eyes act. Nobody's eyes are shut for longer than a blink.
- Mitts stay off faces.

Usage:
    FIRST=0 LAST=2081 /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup \\
        -P scripts/blender/half-price/film.py
    FRAMES=0,60,120 renders only those frames. COVER=1 uses the cover framing.
    LIST_SHOTS=1 prints the shots and writes src/vertical/75-half-price/shots.json.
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
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
import pantry as K  # noqa: E402

ROOT = K.ROOT
EPISODE = os.path.join(ROOT, "curriculum/vertical/75-half-price")
AUDIO = os.path.join(EPISODE, "audio")
OUT = os.environ.get("OUT", os.path.join(ROOT, "out/vr75/kitchen"))
SCREEN_DIR = os.path.join(ROOT, "out/vr75/screen")
FPS = 30
RUN = json.load(open(os.path.join(EPISODE, "runs", "sale-01.json")))
assert all(RUN["checks"].values()), RUN["checks"]

scene = K.scene
scene.render.fps = FPS
scene.render.image_settings.compression = 15
egg, potato = K.egg, K.potato
TAKE = json.load(open(os.path.join(AUDIO, "take-map.json")))
WORDS = json.load(open(os.path.join(AUDIO, "captions", "take.json")))
assert len(TAKE) == 12, len(TAKE)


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
    return "".join(c for c in text.lower() if c.isalnum() or c == "'")


def W(text, after=0.0):
    """When this word starts, the first time after `after` seconds (Screen.tsx's wordAt)."""
    want = "".join(c for c in text.lower() if c.isalnum())
    for w in WORDS:
        parts = w["text"].split()
        first = "".join(c for c in (parts[0] if parts else "").lower() if c.isalnum())
        whole = "".join(c for c in w["text"].lower() if c.isalnum())
        if w["startMs"] / 1000 >= after - 0.05 and want in (whole, first):
            return w["startMs"] / 1000
    raise KeyError(text)


S = [None] + [row["startS"] for row in TAKE]
E = [None] + [row["endS"] for row in TAKE]
END = TAKE[11]["endS"] + 1.6
FRAMES = int(END * FPS)


# Voice -----------------------------------------------------------------------


def speaker_at(t):
    for row in TAKE:
        if row["startS"] <= t < row["endS"] + 0.08:
            return row["speaker"]
    return None


def load_envelopes():
    total = FRAMES + 2
    env = {"egg": [0.0] * total, "potato": [0.0] * total}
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


EGG_BLINKS = blinks(2.1, 3.2)
POTATO_BLINKS = blinks(3.0, 3.7)


# Beats: the same rules as Screen.tsx ---------------------------------------------

T_RESULT = 0.45
T_SHELF = 1.6  # the hook cuts from the two-shot to the shelf here
T_WAVE = T_SHELF + 0.25
T_CATEGORY = W("category", S[3])
T_SO4 = W("so", S[4] + 4)
T_EVERY4 = W("every", S[4] + 5)
T_MULTIPLY = W("multiply", S[4])
T_CHANGED5 = W("changed", S[5])
T_PEOPLE = W("people", S[5])
T_ILL = W("i'll", S[5])
T_DONT = W("don't", S[6])
T_ALREADY6 = W("already", S[6])
T_HALVES = W("halves", S[6])
T_3250 = W("3250", S[7])
T_PUT = W("put", S[8])
T_BACK9 = W("back", S[9])
T_CHANGED9 = W("changed", S[9])
T_360 = W("360", S[9])
T_41 = W("41", S[10])
T_KEEP = W("keep", S[11])
T_LOSING = W("losing", S[11])
T_GOOD = W("good", S[12])
T_BRACKETS12 = W("brackets", S[12])

TYPING = [
    (T_ILL + 0.07, T_ILL + 0.67),
    (T_ILL + 0.77, T_DONT - 0.06),
    (T_PUT + 0.0, T_PUT + 0.17),
    (T_PUT + 0.32, T_PUT + 0.47),
    (T_PUT + 0.62, T_PUT + 4.62),
    (T_PUT + 5.02, T_CHANGED9 - 0.43),
]
SENDS = [TYPING[0][1], TYPING[4][1], TYPING[5][1]]
RESTORE_AT = TYPING[4][1] + 0.1
SALE_AT = TYPING[5][1] + 0.1
ORDER_TIMES = [T_PEOPLE + 0.1 + 0.45 * i for i in range(len(RUN["orders"]["list"]))]


# The tablet ----------------------------------------------------------------------

SCREEN_IMG = bpy.data.images.load(os.path.join(SCREEN_DIR, "element-0000.jpeg"))
SCREEN_MAT = bpy.data.materials.new("vr75 screen")
SCREEN_MAT.use_nodes = True
nodes, links = SCREEN_MAT.node_tree.nodes, SCREEN_MAT.node_tree.links
nodes.clear()
tex = nodes.new("ShaderNodeTexImage")
tex.image = SCREEN_IMG
tex.interpolation = "Cubic"
emit = nodes.new("ShaderNodeEmission")
emit.inputs["Strength"].default_value = 1.25
out_node = nodes.new("ShaderNodeOutputMaterial")
links.new(tex.outputs["Color"], emit.inputs["Color"])
links.new(emit.outputs["Emission"], out_node.inputs["Surface"])
K.SCREEN_PLANE.data.materials.clear()
K.SCREEN_PLANE.data.materials.append(SCREEN_MAT)


def screen(frame):
    path = os.path.join(SCREEN_DIR, f"element-{min(frame, FRAMES - 1):04d}.jpeg")
    if SCREEN_IMG.filepath != path:
        SCREEN_IMG.filepath = path
        SCREEN_IMG.reload()


# The shelf -------------------------------------------------------------------------


def tag_flip_times():
    """(time, which) for every tag that changes colour, in the order they change."""
    out = []
    order = sorted(range(len(K.BOXES)), key=lambda i: (K.BOXES[i][4] + 0.5 * K.BOXES[i][5]))
    # The wave starts just after the cut to the shelf, so it is seen.
    for rank, i in enumerate(order):
        out.append((T_WAVE + 0.032 * rank, ("box", i, "on")))
    out.append((T_WAVE + 0.032 * len(order) + 0.05, ("bag", 0, "on")))
    for rank, i in enumerate(order):
        out.append((RESTORE_AT + 0.12 + 0.028 * rank, ("box", i, "off")))
    out.append((RESTORE_AT + 0.12 + 0.028 * len(order) + 0.04, ("bag", 0, "off")))
    nike = [i for i in order if K.BOXES[i][3]]
    for rank, i in enumerate(nike):
        out.append((SALE_AT + 0.18 + 0.12 * rank, ("box", i, "on")))
    out.append((SALE_AT + 0.18 + 0.12 * len(nike), ("bag", 0, "on")))
    return sorted(out)


FLIPS = tag_flip_times()
FLIP_LEN = 0.36


def shelf(t):
    states = {}
    for at, (kind, i, mode) in FLIPS:
        if t < at:
            continue
        states[(kind, i)] = (at, mode)
    for i, (rootb, tag_root, tag_mat, nike, c, layer) in enumerate(K.BOXES):
        at, mode = states.get(("box", i), (-9, "off"))
        p = ease(t, at, at + FLIP_LEN * 0.6)
        k = p if mode == "on" else 1 - p
        K.set_tag(tag_root, tag_mat, k, max(0.0, min(1.0, (t - at) / FLIP_LEN)) if t - at < FLIP_LEN else 0.0)
    for j, (broot, tag_root, tag_mat, nike) in enumerate(K.BAGS):
        at, mode = states.get(("bag", j), (-9, "off")) if nike else (-9, "off")
        p = ease(t, at, at + FLIP_LEN * 0.6)
        k = p if mode == "on" else 1 - p
        K.set_tag(tag_root, tag_mat, k, max(0.0, min(1.0, (t - at) / FLIP_LEN)) if t - at < FLIP_LEN else 0.0)
        broot.rotation_euler = (0.06 * math.sin(t * 1.3 + j), 0, 0)
    printed = sum(ease(t, o, o + 0.2) for o in ORDER_TIMES)
    K.receipt(min(0.40, 0.013 * printed))


# Egg ---------------------------------------------------------------------------

TO_POTATO = 0.42
AT_POTATO, AT_SCREEN, AT_KEYS, AT_CAM = (0.6, 0.05), (0.2, 0.8), (0.1, -0.75), (0.0, 0.0)
KB = K.KEYBOARD.location
EK_L, EK_R = (KB.x + 0.09, KB.y + 0.02, KB.z + 0.035), (KB.x - 0.09, KB.y + 0.02, KB.z + 0.035)
E_UP_L, E_UP_R = (-0.06, -0.30, 0.36), (-0.56, -0.30, 0.36)  # hands up at her sides, clear of the face
E_REST_L, E_REST_R = (-0.14, -0.32, 0.19), (-0.47, -0.32, 0.19)  # on the book
E_POINT = (-0.60, -0.22, 0.52)  # her right arm, up toward the screen, outside her face
E_SHRUG_L, E_SHRUG_R = (-0.07, -0.38, 0.24), (-0.54, -0.38, 0.24)

egg_turn = [
    (0, 0.15), (S[2], 0.18), (S[2] + 0.3, TO_POTATO), (S[3], 0.20), (S[3] + 1.4, 0.05), (S[4], TO_POTATO), (T_EVERY4, 0.12),
    (S[5], 0.05), (T_ILL, 0.0), (T_DONT, 0.05), (T_DONT + 0.3, TO_POTATO), (S[7], 0.15), (S[8], TO_POTATO), (T_PUT + 0.5, 0.0),
    (S[9] + 0.6, 0.12), (T_CHANGED9, 0.0), (S[10], TO_POTATO), (S[11], 0.25), (S[11] + 1.2, TO_POTATO), (S[12], TO_POTATO),
    (END, TO_POTATO),
]
egg_look = [
    (0, AT_SCREEN), (0.9, AT_CAM), (S[2] + 0.3, AT_POTATO), (S[3] + 1.3, AT_SCREEN), (S[4], AT_POTATO), (T_EVERY4, AT_SCREEN),
    (S[5], AT_CAM), (T_ILL, AT_KEYS), (T_DONT + 0.3, AT_POTATO), (S[7], AT_SCREEN), (S[7] + 1.4, AT_CAM), (S[8], AT_POTATO),
    (T_PUT + 0.5, AT_KEYS), (S[9] + 0.6, AT_CAM), (T_CHANGED9 - 0.4, AT_KEYS), (T_CHANGED9 + 0.3, AT_SCREEN), (S[9] + 4.2, AT_CAM),
    (S[10], AT_POTATO), (S[11], AT_CAM), (S[11] + 1.2, AT_POTATO), (END, AT_POTATO),
]
egg_wide = [
    (0, 1.0), (S[2], 0.8), (S[3], 0.45), (S[4], 0.4), (T_EVERY4, 0.85), (S[5], 1.0), (T_ILL, 0.5), (T_DONT, 1.0), (S[7], 0.9),
    (S[8], 0.5), (S[9], 0.3), (T_360, 0.5), (S[10], 0.55), (S[11], 0.2), (S[12], 0.3), (END, 0.25),
]
egg_worry = [
    (0, 1.0), (S[3], 0.0), (S[4], 0.3), (T_EVERY4, 0.9), (S[5], 1.0), (T_ILL, 0.5), (T_DONT, 0.9), (S[7], 1.0), (S[8], 0.6),
    (S[9], 0.1), (S[10], 0.55), (S[11], 0.3), (S[12], 0.0), (END, 0.0),
]
egg_smile = [
    (0, -0.7), (S[3], -0.3), (S[4], -0.4), (T_EVERY4, -0.8), (S[6], -0.6), (S[7], -0.7), (S[8], -0.3), (S[9], 0.3), (T_360, 0.6),
    (S[10], 0.0), (S[11], -0.1), (T_LOSING + 1.5, 0.35), (S[12], 0.5), (END, 0.6),
]
egg_lid = [(0, 0.0), (S[3], 0.08), (S[4], 0.12), (T_EVERY4, 0.0), (S[7], 0.2), (S[8], 0.15), (S[9], 0.1), (S[11], 0.18), (END, 0.1)]
egg_anger = [(0, 0.0), (S[3], 0.0), (S[3] + 0.3, 0.55), (S[3] + 2.0, 0.3), (S[4], 0.0), (END, 0.0)]
egg_lean = [(0, -0.05), (S[2], 0.0), (S[3], -0.06), (S[4], 0.02), (T_ILL, 0.12), (T_DONT + 0.2, -0.06), (S[7], 0.0), (T_PUT + 0.5, 0.10),
            (S[9] + 0.6, -0.02), (T_CHANGED9 - 0.4, 0.10), (T_CHANGED9 + 0.3, 0.0), (END, 0.0)]
EGG_GASPS = [-0.25, T_RESULT - 0.15, T_EVERY4 - 0.1, T_DONT + 0.05, T_HALVES]

egg_typing = [(a, b) for a, b in TYPING]


def egg_hands(t):
    """Up in panic, on the keys, pointing, resting, a shrug: each blended in over at least 0.25 s."""
    up = ease(t, 0, 0.01) * (1 - ease(t, S[2] + 0.2, S[2] + 0.7))
    up = max(up, ease(t, S[5], S[5] + 0.3) * (1 - ease(t, T_ILL - 0.25, T_ILL)))
    up = max(up, ease(t, T_DONT + 0.05, T_DONT + 0.3) * (1 - ease(t, S[7] + 0.6, S[7] + 1.1)))
    point = ease(t, S[3] + 1.2, S[3] + 1.5) * (1 - ease(t, S[4] - 0.4, S[4]))
    keys = 0.0
    for a, b in [(T_ILL - 0.2, T_DONT + 0.0), (T_PUT + 0.0, T_CHANGED9 - 0.2)]:
        keys = max(keys, ease(t, a - 0.25, a) * (1 - ease(t, b, b + 0.3)))
    shrug = ease(t, T_KEEP - 0.2, T_KEEP + 0.15) * (1 - ease(t, S[11] + 2.6, S[11] + 3.1))
    rest_l, rest_r = Vector(E_REST_L), Vector(E_REST_R)
    left = rest_l.lerp(Vector(E_UP_L), up).lerp(Vector(EK_L), keys).lerp(Vector(E_SHRUG_L), shrug)
    right = rest_r.lerp(Vector(E_UP_R), up).lerp(Vector(EK_R), keys).lerp(Vector(E_POINT), point).lerp(Vector(E_SHRUG_R), shrug)
    # A small tremble while she panics.
    shake = 0.006 * up * math.sin(t * 23)
    left += Vector((0, 0, shake))
    right += Vector((0, 0, -shake))
    # Each mitt presses its keys in turn while she types, over six frames a press.
    busy = max([ease(t, a - 0.1, a) * (1 - ease(t, b, b + 0.1)) for a, b in egg_typing] + [0])
    if busy > 0:
        press = lambda phase: math.sin(math.pi * min(1.0, ((t + phase) % 0.2) / 0.18)) ** 2  # noqa: E731
        left += Vector((0, 0, -0.008 * busy * press(0.0)))
        right += Vector((0, 0, -0.008 * busy * press(0.1)))
    return left, right


def pose_egg(t, f):
    jaw = ENV["egg"][f]
    gasp = sum(pulse(t, g, 0.5) for g in EGG_GASPS)
    worry = track(t, egg_worry)
    K.set_face(
        egg,
        turn=track(t, egg_turn),
        lean=track(t, egg_lean),
        tilt=0.07 * pulse(t, S[3], 1.2) + 0.06 * pulse(t, S[7], 1.6) - 0.05 * pulse(t, S[11] + 0.1, 1.4),
        squash=0.015 * math.sin(t * 1.9) + 0.06 * gasp,
        hop=0.012 * gasp,
        wide=track(t, egg_wide),
        lid=track(t, egg_lid),
        squint=0.45 * max(0.0, track(t, egg_smile) - 0.3),
        look=track(t, egg_look),
        pupil=1.0 - 0.3 * gasp,
        brow_up=0.35 * track(t, egg_wide) + 0.25 * worry - 0.3 * track(t, egg_anger),
        brow_tilt=0.85 * worry - 0.7 * track(t, egg_anger),
        smile=track(t, egg_smile),
        open_=max(jaw * 0.9, 0.45 * gasp),
        round_=SHAPES[f],
        blink=blink_at(t, EGG_BLINKS),
        blush=1.0 + 0.4 * worry,
    )
    left, right = egg_hands(t)
    K.set_arm(egg, "L", left)
    K.set_arm(egg, "R", right)
    sway = (track(t, egg_turn) - track(t - 0.14, egg_turn)) * 0.9
    K.BOW.rotation_euler = (math.radians(-25) + 0.05 * math.sin(t * 2.1), math.radians(-30) + max(-0.4, min(0.4, -sway)), 0)
    K.ENTER.location = K.ENTER_HOME + Vector((0, 0, -0.006 * sum(pulse(t, s - 0.05, 0.2) for s in SENDS)))


# Potato --------------------------------------------------------------------------

TO_EGG = -0.42
AT_EGG = (-0.6, 0.0)
# His left arm is on the mug's side, away from her; his right arm is toward her.
P_MUG = (0.46, -0.31, 0.27)  # left mitt by the mug
P_REST_R = (0.06, -0.33, 0.19)
P_OPEN = (-0.02, -0.42, 0.30)  # palm up toward her, below his chin from every camera here
P_STOP = (-0.06, -0.36, 0.40)  # held out toward her: stop
P_POINT = (0.56, -0.20, 0.55)  # left arm up toward the screen, outside his face

potato_turn = [
    (0, 0.0), (0.7, TO_EGG), (S[2] + 0.8, -0.12), (S[3], TO_EGG), (S[4], -0.15), (S[4] + 1.6, -0.05), (T_SO4, TO_EGG),
    (S[5], TO_EGG), (T_PEOPLE, -0.1), (S[6], TO_EGG), (S[7], TO_EGG), (S[8], -0.05), (T_PUT + 1.0, TO_EGG), (S[9], -0.1),
    (S[10], -0.15), (S[10] + 1.5, TO_EGG), (S[12], -0.12), (S[12] + 2.0, TO_EGG), (END, -0.05),
]
potato_look = [
    (0, AT_CAM), (0.7, AT_EGG), (S[2] + 0.8, AT_CAM), (S[3], AT_EGG), (S[3] + 1.4, AT_SCREEN), (S[4], AT_CAM), (S[4] + 1.6, (0.0, 0.7)),
    (T_SO4, AT_EGG), (S[5], AT_EGG), (T_PEOPLE, (0.1, 0.7)), (S[6], AT_EGG), (S[8], AT_CAM), (T_PUT + 1.0, AT_EGG),
    (S[9], (0.0, 0.7)), (S[10], AT_CAM), (S[10] + 1.5, AT_EGG), (S[12], AT_CAM), (S[12] + 2.0, AT_EGG), (END, AT_CAM),
]
potato_smile = [(0, -0.2), (S[2], -0.35), (S[4], 0.05), (S[5], -0.3), (T_PEOPLE, -0.55), (S[7], -0.6), (S[8], -0.2), (S[9], 0.2),
                (T_360, 0.45), (S[10], -0.1), (S[11], 0.0), (T_LOSING + 1.4, 0.4), (S[12], 0.55), (END, 0.6)]
potato_lid = [(0, 0.12), (S[2], 0.05), (S[4], 0.2), (S[5], 0.1), (S[6], 0.0), (S[8], 0.15), (S[10], 0.25), (S[12], 0.18), (END, 0.15)]
potato_lean = [(0, 0.03), (S[2], 0.08), (S[4], 0.04), (T_DONT - 0.1, 0.0), (T_DONT + 0.15, 0.12), (S[7], 0.06), (S[8], 0.08),
               (S[10], 0.04), (S[12], 0.08), (END, 0.03)]
potato_arm_l = [
    (0, P_MUG), (S[4] + 1.0, P_MUG), (S[4] + 1.5, P_POINT), (S[4] + 4.6, P_POINT), (S[4] + 5.1, P_MUG),
    (S[8] + 0.2, P_MUG), (S[8] + 0.6, P_POINT), (S[8] + 2.4, P_POINT), (S[8] + 2.9, P_MUG), (END, P_MUG),
]
potato_arm_r = [
    (0, P_REST_R), (S[2], P_REST_R), (S[2] + 0.4, P_OPEN), (S[3] - 0.2, P_OPEN), (S[3] + 0.2, P_REST_R), (T_DONT - 0.12, P_REST_R),
    (T_DONT + 0.08, P_STOP), (S[6] + 2.4, P_STOP), (S[6] + 2.9, P_REST_R), (S[10], P_REST_R), (S[10] + 0.4, P_OPEN),
    (E[10] - 0.2, P_OPEN), (E[10] + 0.2, P_REST_R), (S[12] + 1.2, P_REST_R), (S[12] + 1.6, P_OPEN), (END - 0.6, P_OPEN), (END, P_REST_R),
]


def pose_potato(t, f):
    jaw = ENV["potato"][f]
    alarm = ease(t, T_RESULT + 0.1, T_RESULT + 0.5) * (1 - ease(t, S[2] + 1.0, S[2] + 1.6))
    alarm = max(alarm, ease(t, T_PEOPLE, T_PEOPLE + 0.3) * (1 - ease(t, S[6], S[6] + 0.3)))
    sharp = ease(t, T_DONT - 0.1, T_DONT + 0.1) * (1 - ease(t, T_ALREADY6, T_ALREADY6 + 0.5))
    puzzled = ease(t, S[2] - 0.1, S[2] + 0.3) * (1 - ease(t, S[2] + 1.4, S[2] + 2.0))
    grave = ease(t, T_HALVES, T_HALVES + 0.4) * (1 - ease(t, S[8], S[8] + 0.6))
    K.set_face(
        potato,
        turn=track(t, potato_turn),
        lean=track(t, potato_lean),
        tilt=0.05 * math.sin(t * 0.8) + 0.10 * puzzled,
        squash=0.012 * math.sin(t * 1.4 + 1) + 0.03 * sharp,
        wide=0.7 * alarm + 0.5 * sharp,
        lid=track(t, potato_lid) * (1 - alarm) * (1 - sharp),
        squint=0.4 * max(0.0, track(t, potato_smile) - 0.3),
        look=track(t, potato_look),
        brow_up=0.15 + 0.45 * alarm + 0.2 * sharp - 0.1 * grave,
        brow_tilt=0.5 * puzzled + 0.4 * alarm - 0.5 * sharp + 0.3 * grave,
        smile=track(t, potato_smile),
        open_=jaw * 0.85,
        round_=SHAPES[f],
        blink=blink_at(t, POTATO_BLINKS),
        blush=1.0,
    )
    K.set_arm(potato, "L", Vector(track(t, potato_arm_l)))
    K.set_arm(potato, "R", Vector(track(t, potato_arm_r)))
    sway = (track(t, potato_turn) - track(t - 0.12, potato_turn)) * 0.9
    tip = (track(t, potato_lean) - track(t - 0.12, potato_lean)) * 2.6
    K.SPROUT.rotation_euler = (max(-0.6, min(0.6, tip)) + 0.04 * math.sin(t * 2.3), max(-0.6, min(0.6, -sway)) + 0.05 * math.sin(t * 1.7), 0)


# Camera ----------------------------------------------------------------------


def shot(start, end, *keys):
    return (start, end, keys)


def push(base, forward=0.0, side=0.0, up=0.0, lens=0.0, aim=(0, 0, 0)):
    loc, at, lens0, stop, focus = base
    d = (Vector(at) - Vector(loc)).normalized()
    right = d.cross(Vector((0, 0, 1))).normalized()
    new = Vector(loc) + d * forward + right * side + Vector((0, 0, up))
    return (tuple(new), tuple(Vector(at) + Vector(aim)), lens0 + lens, stop, focus)


SC = K.SCREEN_C
TOP = SC.z + K.SCREEN_H / 2
LEFT_X, RIGHT_X = SC.x - K.SCREEN_W / 2 + 746 / 1600, SC.x - K.SCREEN_W / 2 + 2198 / 1600


def pane(x, lens=40.0, dist=1.75, z_shift=0.0):
    """One pane filling the frame's width, its text below the caption band."""
    z = TOP - 0.45 + z_shift
    return ((x, SC.y - dist, z), (x, SC.y, z), lens, 9.0, (x, SC.y, TOP - 0.4))


L_PANE = pane(LEFT_X)
R_PANE = pane(RIGHT_X)
# Both panes whole, so a price column is never cut at the frame edge; the faces sit low.
TWO = ((-0.06, -2.70, 1.20), (-0.06, 0.0, 1.12), 35, 7.0, (-0.05, -0.1, 0.40))
EGG_C = ((-0.12, -1.30, 0.44), (-0.30, -0.06, 0.27), 57, 3.2, (-0.30, -0.25, 0.40))
POTATO_C = ((0.10, -1.30, 0.44), (0.27, -0.06, 0.33), 52, 3.2, (0.27, -0.25, 0.34))
# Low over the stock, both of them reacting behind it, their eyes below the caption band.
SHELF = ((0.0, -1.55, 0.60), (0.0, -0.85, 0.27), 30, 5.0, (0.0, -0.88, 0.07))
KEYS_SHOT = ((-0.48, -1.05, 0.62), (-0.30, -0.25, 0.25), 40, 5.0, (-0.28, -0.36, 0.22))

# (start, end, keys, shows the screen's measured numbers)
SHOTS = [
    shot(0.0, T_SHELF, (0.0, push(TWO, -0.05)), (T_SHELF, push(TWO, 0.08))),
    shot(T_SHELF, S[2] - 0.1, (T_SHELF, push(SHELF, -0.04)), (S[2], push(SHELF, 0.04))),
    shot(S[2] - 0.1, 5.55, (S[2], push(POTATO_C, -0.04)), (5.55, push(POTATO_C, 0.04))),
    shot(5.55, S[3] - 0.05, (5.55, push(R_PANE, -0.08)), (S[3], push(R_PANE, 0.02))),
    shot(S[3] - 0.05, T_CATEGORY - 0.1, (S[3], push(EGG_C, -0.03)), (T_CATEGORY, push(EGG_C, 0.05))),
    shot(T_CATEGORY - 0.1, S[4] - 0.05, (T_CATEGORY, push(L_PANE, -0.10)), (S[4], push(L_PANE, 0.02))),
    shot(S[4] - 0.05, S[4] + 1.35, (S[4], push(POTATO_C, -0.03)), (S[4] + 1.35, push(POTATO_C, 0.04))),
    shot(S[4] + 1.35, T_SO4 + 0.55, (S[4] + 1.35, push(R_PANE, -0.10)), (T_SO4, push(R_PANE, 0.03))),
    shot(T_SO4 + 0.55, S[5] - 0.05, (T_SO4, push(L_PANE, -0.06)), (S[5], push(L_PANE, 0.03))),
    shot(S[5] - 0.05, T_ILL - 0.15, (S[5], push(R_PANE, -0.08)), (T_ILL, push(R_PANE, 0.03))),
    shot(T_ILL - 0.15, S[6] - 0.05, (T_ILL, push(KEYS_SHOT, -0.02)), (S[6], push(KEYS_SHOT, 0.04))),
    shot(S[6] - 0.05, T_ALREADY6 - 0.1, (S[6], push(POTATO_C, 0.0)), (T_ALREADY6, push(POTATO_C, 0.06))),
    shot(T_ALREADY6 - 0.1, S[7] - 0.05, (T_ALREADY6, push(R_PANE, -0.10)), (S[7], push(R_PANE, 0.03))),
    shot(S[7] - 0.05, T_3250 - 0.5, (S[7], push(EGG_C, -0.02)), (T_3250, push(EGG_C, 0.06))),
    shot(T_3250 - 0.5, S[8] - 0.05, (T_3250 - 0.5, push(R_PANE, -0.02)), (S[8], push(R_PANE, 0.04))),
    shot(S[8] - 0.05, T_PUT + 1.4, (S[8], push(TWO, 0.0)), (T_PUT + 1.4, push(TWO, 0.10))),
    shot(T_PUT + 1.4, RESTORE_AT + 0.15, (T_PUT + 1.4, push(L_PANE, -0.08)), (RESTORE_AT, push(L_PANE, 0.03))),
    shot(RESTORE_AT + 0.15, S[9] + 0.55, (RESTORE_AT, push(SHELF, -0.03)), (S[9] + 0.55, push(SHELF, 0.05))),
    shot(S[9] + 0.55, T_CHANGED9 - 1.25, (S[9] + 0.55, push(EGG_C, -0.02)), (T_CHANGED9 - 1.25, push(EGG_C, 0.04))),
    shot(T_CHANGED9 - 1.25, SALE_AT + 0.2, (T_CHANGED9 - 1.25, push(L_PANE, -0.04)), (SALE_AT, push(L_PANE, 0.03))),
    shot(SALE_AT + 0.2, T_360 + 1.0, (SALE_AT, push(SHELF, -0.02)), (T_360 + 1.0, push(SHELF, 0.05))),
    shot(T_360 + 1.0, S[10] - 0.05, (T_360 + 1.0, push(R_PANE, -0.06)), (S[10], push(R_PANE, 0.02))),
    shot(S[10] - 0.05, T_41 + 0.55, (S[10], push(POTATO_C, -0.02)), (T_41 + 0.55, push(POTATO_C, 0.03))),
    shot(T_41 + 0.55, S[11] - 0.05, (T_41 + 0.55, push(R_PANE, -0.06)), (S[11], push(R_PANE, 0.02))),
    shot(S[11] - 0.05, T_LOSING - 0.2, (S[11], push(EGG_C, -0.02)), (T_LOSING, push(EGG_C, 0.04))),
    shot(T_LOSING - 0.2, S[11] + 3.9, (T_LOSING, push(R_PANE, -0.05)), (S[11] + 3.9, push(R_PANE, 0.03))),
    shot(S[11] + 3.9, S[12] - 0.05, (S[11] + 3.9, push(TWO, 0.05)), (S[12], push(TWO, 0.12))),
    shot(S[12] - 0.05, T_BRACKETS12 - 1.8, (S[12], push(POTATO_C, -0.02)), (T_BRACKETS12 - 1.8, push(POTATO_C, 0.05))),
    shot(T_BRACKETS12 - 1.8, E[12] - 0.4, (T_BRACKETS12 - 1.8, push(R_PANE, -0.06)), (E[12] - 0.4, push(R_PANE, 0.02))),
    shot(E[12] - 0.4, END + 1, (E[12] - 0.4, push(TWO, 0.12)), (END, push(TWO, -0.02))),
]
# Pane shots that show a number from our run; the reel puts the provenance line over these.
SCORED = [
    (a, b) for a, b, keys in SHOTS
    if keys[0][1][0][0] in (LEFT_X, RIGHT_X) or abs(keys[0][1][0][0] - LEFT_X) < 1e-6 or abs(keys[0][1][0][0] - RIGHT_X) < 1e-6
]
SCORED = [(a, b) for a, b in SCORED if a < T_BRACKETS12 - 2.0]
COVER_SHOT = ((-0.06, -2.70, 1.24), (-0.06, 0.0, 1.17), 35, 7.0, (-0.05, -0.1, 0.40))


def camera(t):
    for start, end, keys in SHOTS:
        if start <= t < end:
            loc = Vector(track(t, [(k, p[0]) for k, p in keys]))
            at = Vector(track(t, [(k, p[1]) for k, p in keys]))
            lens = track(t, [(k, p[2]) for k, p in keys])
            stop = track(t, [(k, p[3]) for k, p in keys])
            focus = Vector(track(t, [(k, tuple(p[4])) for k, p in keys]))
            loc += Vector((0.0015 * math.sin(t * 0.9), 0, 0.0012 * math.sin(t * 1.3 + 1)))
            return loc, at, lens, stop, focus
    raise ValueError(t)


def place(frame):
    t = frame / FPS
    scene.frame_set(frame)
    pose_egg(t, frame)
    pose_potato(t, frame)
    shelf(t)
    screen(frame)
    loc, at, lens, stop, focus = camera(t)
    if os.environ.get("COVER"):
        loc, at, lens, stop, focus = (Vector(v) if isinstance(v, tuple) else v for v in COVER_SHOT)
    K.aim(loc, at, lens, stop, focus)
    bpy.context.view_layer.update()


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print("END", END, "FRAMES", FRAMES, flush=True)
    if os.environ.get("LIST_SHOTS"):
        for i, (a, b, _) in enumerate(SHOTS):
            print("SHOT", i, round(a * FPS), round(b * FPS), flush=True)
        with open(os.path.join(ROOT, "src/vertical/75-half-price/shots.json"), "w") as fh:
            json.dump(
                {
                    "scored": [[round(a, 3), round(b, 3)] for a, b in SCORED],
                    "flips": [{"at": round(at, 3), "mode": mode} for at, (_, _, mode) in FLIPS],
                },
                fh,
                indent=1,
            )
        raise SystemExit
    if os.environ.get("FRAMES"):
        frames = [int(v) for v in os.environ["FRAMES"].split(",") if v]
    else:
        frames = range(int(os.environ.get("FIRST", "0")), int(os.environ.get("LAST", str(FRAMES - 1))) + 1)
    for f in frames:
        place(f)
        scene.render.filepath = os.path.join(OUT, f"f{f:04d}.png")
        bpy.ops.render.render(write_still=True)
