"""VR89, one space in an rm command: Moose and Bean in the storeroom.

The wall is the disk (`storeroom.py`): 812 boxes of data, 812 name labels.

- lines 1 to 3: every label peels off and rains down behind them; the orange
  space bar is the key that did it;
- line 8: the delete again, close, one label at a time: the box stays, then the
  whole wall lights, all 812 still there;
- lines 9 to 12: the cat video lands. Orange boxes take pigeonholes 0 to 274 in
  the order and at the KB the run measured (`runs/exfat-01.json`), until Moose
  swipes the USB drive out of the hub;
- line 13 on: the 537 left.

Timed from the take (`audio/edit-map.json`, `audio/captions/edit.json`).

Usage:
    FRAMES=0,300 /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P scripts/blender/one-space/film.py
"""
import array
import json
import math
import os
import random
import sys
import wave

HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
os.environ.setdefault("TAA", "32")
os.environ.setdefault("RESOLUTION", "100")
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import bodega  # noqa: E402
import pets  # noqa: E402
import storeroom  # noqa: E402
from storeroom import HUB, KEYS, slot_at  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
EP = os.path.join(ROOT, "curriculum/vertical/89-one-space")
AUDIO = os.path.join(EP, "audio")
OUT = os.environ.get("OUT", os.path.join(ROOT, "out/vr89/film"))
FPS = 30

scene, cam = bodega.scene_setup()
scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.22
SET = storeroom.build()
scene.render.fps = FPS
# JPEG at 95: the disk is nearly full, and the film is encoded once more anyway.
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 95
moose = pets.moose((-0.36, 0.14, 0), 1.0)
bean = pets.bean((0.38, -0.10, 0), 0.92)
CAST = [o for o in bpy.data.objects if o.name.startswith(("Moose", "Bean"))]

TAKE = json.load(open(os.path.join(AUDIO, "edit-map.json")))
WORDS = json.load(open(os.path.join(AUDIO, "captions", "edit.json")))
RUN = json.load(open(os.path.join(EP, "runs", "exfat-01.json")))
assert len(TAKE) == 19, len(TAKE)
S = [None] + [row["startS"] for row in TAKE]
E = [None] + [row["endS"] for row in TAKE]
END = TAKE[-1]["endS"] + 1.4
FRAMES = int(END * FPS)
N = RUN["files"]
assert N == storeroom.COLS * storeroom.ROWS == 812
LOST = RUN["overwritten"]
assert [o["slot"] for o in LOST] == list(range(275))


def ease(t, a, b):
    p = max(0.0, min(1.0, (t - a) / (b - a)))
    return p * p * (3 - 2 * p)


def track(t, points):
    if t <= points[0][0]:
        return points[0][1]
    for (a, va), (b, vb) in zip(points, points[1:]):
        if t < b:
            k = ease(t, a, b)
            if isinstance(va, (tuple, list, Vector)):
                return tuple(x + (y - x) * k for x, y in zip(va, vb))
            return va + (vb - va) * k
    return points[-1][1]


def W(text, after=0.0):
    want = "".join(c for c in text.lower() if c.isalnum())
    for w in WORDS:
        whole = "".join(c for c in w["text"].lower() if c.isalnum())
        if w["startMs"] / 1000 >= after - 0.05 and want == whole:
            return w["startMs"] / 1000
    raise KeyError(text)


def line_at(t):
    k = 1
    for i, row in enumerate(TAKE, 1):
        if t >= row["startS"] - 0.25:
            k = i
    return k


# Voice ---------------------------------------------------------------------------------------


def speaker_at(t):
    for row in TAKE:
        if row["startS"] <= t < row["endS"] + 0.08:
            return row["speaker"]
    return None


def load_envelopes():
    total = FRAMES + 2
    env = {"moose": [0.0] * total, "bean": [0.0] * total}
    w = wave.open(os.path.join(AUDIO, "master", "edit.wav"))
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
        sm = values[:]
        for i in range(1, len(values)):
            rise = 0.7 if values[i] > sm[i - 1] else 0.38
            sm[i] = sm[i - 1] + (values[i] - sm[i - 1]) * rise
        env[who] = sm
    return env


def load_shapes():
    shapes = [0.0] * (FRAMES + 2)
    for token in WORDS:
        word = token["text"].lower()
        rounded = sum(word.count(c) for c in "ouw")
        flat = sum(word.count(c) for c in "aei")
        for f in range(int(token["startMs"] / 1000 * FPS), min(len(shapes), int(token["endMs"] / 1000 * FPS) + 1)):
            shapes[f] = 0.85 if rounded > flat else 0.1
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


# Beats ------------------------------------------------------------------------------------

T_SPACE = W("space", S[2])
T_NAMES = W("names", S[8])
T_LABEL = W("label", S[8])
T_DATA = W("data", S[8])
T_DL = W("downloading", S[9])
T_275 = W("275", S[12])
T_STOP = W("stop", S[12])
T_OUT = W("out", S[12])
MOOSE_BLINKS = blinks(1.9, 3.4)
BEAN_BLINKS = blinks(2.6, 2.9)

rng = random.Random(812)
# The labels come off in a wave from the top left, already falling at frame 0.
PEEL = []
for i in range(N):
    col, row = i % storeroom.COLS, i // storeroom.COLS
    PEEL.append(-2.1 + 4.9 * (col / storeroom.COLS * 0.35 + row / storeroom.ROWS * 0.65) + rng.uniform(0, 1.0))
DRIFT = [(rng.uniform(-0.16, 0.16), rng.choice((rng.uniform(0.25, 0.9), rng.uniform(0.9, 2.3))), rng.uniform(5, 11), rng.uniform(0, 6.28)) for _ in range(N)]
# Line 8's replay: the pigeonholes the close camera sees, labels back on, coming off one by one.
CLOSE = [(r, c) for r in range(4, 19) for c in range(9, 20)]
CLOSE_T = {}
_near = sorted(CLOSE, key=lambda rc: (abs(rc[0] - 11) + abs(rc[1] - 14), rc))
for k, (r, c) in enumerate(_near):
    CLOSE_T[r * storeroom.COLS + c] = T_LABEL + 0.15 + (0.0 if k == 0 else 0.45 + 2.4 * (k / 164) ** 0.8)


def video_kb(t):
    """How much of the 4 MB file is saved: it creeps while nobody has noticed, then runs."""
    return track(t, [(T_DL, 0.0), (S[10], 420.0), (S[11] - 0.1, 2600.0), (T_275 + 0.5, 4096.0)])


def landed(i, t):
    """Seconds since pigeonhole i was taken, or None."""
    if t < T_DL or video_kb(t) < LOST[i]["atKB"] + 1e-6:
        return None
    return LAND_AGE(i, t)


# The time each pigeonhole is taken, by search, once.
TAKEN = []
for o in LOST:
    lo, hi = T_DL, T_275 + 0.5
    for _ in range(30):
        mid = (lo + hi) / 2
        if video_kb(mid) >= o["atKB"] + 8:
            hi = mid
        else:
            lo = mid
    TAKEN.append(hi)


def place_wall(t):
    files, labels, new = SET["files"], SET["labels"], SET["new"]
    replay = S[8] - 0.12 <= t < T_DATA - 0.1
    glow_t = T_DATA + 0.05
    for i in range(N):
        home = slot_at(i)
        # Labels.
        lab = labels[i]
        start = CLOSE_T.get(i) if replay else PEEL[i]
        if replay and start is None:
            lab.hide_render = True
        elif not replay and t > S[8] - 0.12:
            lab.hide_render = True
        else:
            age = t - start
            if age <= 0:
                lab.location = home + Vector((0, -0.003, 0))
                lab.rotation_euler = (0, 0, 0)
                lab.hide_render = False
            else:
                dx, out, spin, ph = DRIFT[i]
                if replay:
                    out, dx = min(out, 0.9) * 0.18, dx * 0.5
                z = home.z - (0.35 * age + (0.55 if replay else 0.38) * age * age) + 0.02 * math.sin(age * 9 + ph)
                lab.hide_render = z < -0.6 or age > 3.4
                lab.location = (home.x + dx * age + 0.05 * math.sin(age * 5 + ph), home.y - 0.003 - out * (1 - math.exp(-2.2 * age)), z)
                lab.rotation_euler = (min(1.5, 3 * age) * math.sin(spin * age * 0.5 + ph), 0.7 * math.sin(age * 4 + ph), 0.6 * math.sin(age * 3 + ph))
        # Boxes: a wave of light runs through all 812 when the data is still there.
        g = 0.0
        if glow_t <= t < S[9] + 2.0:
            d = (home.x + storeroom.WALL_W / 2 + (storeroom.WALL_H - home.z)) * 0.22
            g = ease(t, glow_t + d, glow_t + d + 0.35) * (1 - 0.6 * ease(t, S[9] - 0.1, S[9] + 1.2))
        elif t >= S[12] + 4.0:
            g = 0.30 * ease(t, S[13] - 0.2, S[13] + 0.4) * (1 - 0.5 * ease(t, S[15], S[15] + 1))
        files[i].color = (1, 1, 1, g)
        files[i].hide_render = False
    for i, ts in enumerate(TAKEN):
        o, home = new[i], slot_at(i)
        age = t - (ts - 0.22)
        if age < 0:
            o.hide_render = True
            continue
        o.hide_render = False
        k = min(1.0, age / 0.22)
        # It comes in from the room and is pushed home, over the file that was there.
        o.location = home + Vector((0, 0.072 - 0.62 * (1 - k * k), -0.004 + 0.05 * math.sin(math.pi * k)))
        o.rotation_euler = (0.5 * (1 - k), 0, 0)
        o.color = (1, 1, 1, 0.35 + 0.9 * max(0.0, 1 - max(0.0, age - 0.22) / 0.5))
        files[i].hide_render = k > 0.85
    # The space bar goes down under Moose's paw; the USB light blinks while it writes.
    press = ease(t, T_SPACE - 0.10, T_SPACE) * (1 - ease(t, T_SPACE + 0.35, T_SPACE + 0.5))
    SET["space"].location = KEYS + Vector((0, -0.084, 0.051 - 0.014 * press))
    SET["space"].color = (1, 1, 1, 0.5 + 0.9 * press)
    writing = T_DL <= t < T_OUT + 0.05
    SET["led"].color = (1, 1, 1, (1.0 if int(t * 12) % 2 == 0 else 0.15) if writing else 0.0)
    # The swipe: the drive leaves the hub and goes off the bench to the left.
    age = t - T_OUT
    stick = SET["stick"]
    base = HUB + Vector((0, 0, 0.145))
    if age <= 0:
        stick.location, stick.rotation_euler, stick.hide_render = base, (0, 0, 0), False
    else:
        stick.location = base + Vector((-2.1 * age, -0.25 * age, 1.5 * age - 4.9 * age * age))
        stick.rotation_euler = (2 * age, -9 * age, 3 * age)
        stick.hide_render = age > 1.2
    for child in stick.children:
        child.hide_render = stick.hide_render


# Faces --------------------------------------------------------------------------------------

MOOSE_FACE = {
    1: dict(look=(0.55, -0.15), lid=0.1, smile=-0.15, ears=-0.2),
    2: dict(lid=0.15, look=(0.35, -0.75), smile=-0.1),
    3: dict(lid=0.25, look=(0.65, -0.1), smile=-0.2, brow_tilt=-0.3),
    4: dict(lid=0.05, look=(0.45, 0.0), smile=-0.05),
    5: dict(lid=0.2, look=(0.65, -0.1), smile=-0.1),
    6: dict(lid=0.30, look=(0.45, 0.0), smile=-0.25, brow_tilt=-0.4, ears=-0.3),
    7: dict(lid=0.1, look=(0.65, -0.1)),
    8: dict(lid=0.0, look=(0.4, 0.1), smile=0.1),
    9: dict(lid=0.1, look=(0.5, 0.0), smile=0.15),
    10: dict(wide=1.0, brow_up=0.9, look=(0.65, -0.05), ears=-0.9, pupil=1.4),
    11: dict(wide=0.8, look=(0.2, 0.4), ears=-0.7, pupil=1.3),
    12: dict(lid=0.1, look=(-0.15, -0.6), smile=-0.3, brow_tilt=-0.7, ears=-0.6),
    13: dict(lid=0.05, look=(0.6, -0.1), smile=0.0),
    14: dict(lid=0.05, look=(0.35, 0.0), smile=0.0),
    15: dict(lid=0.05, look=(0.6, -0.1), smile=0.05),
    16: dict(lid=0.05, look=(0.4, -0.1), smile=0.2, ears=0.2),
    17: dict(lid=0.2, look=(0.6, -0.1), smile=0.1),
    18: dict(lid=0.30, look=(0.65, -0.1), smile=-0.1, brow_tilt=-0.5),
    19: dict(lid=0.42, look=(0.6, -0.1), smile=-0.4, brow_tilt=-0.5, ears=-0.9),
}
BEAN_FACE = {
    1: dict(wide=1.0, brow_up=1.0, brow_tilt=0.9, look=(-0.4, 0.1), ears=-0.4, pupil=0.75),
    2: dict(wide=0.6, brow_tilt=0.7, look=(-0.5, -0.5), ears=-0.2, smile=-0.2),
    3: dict(wide=0.4, brow_tilt=-0.3, look=(-0.6, 0.1), smile=-0.3, ears=0.2),
    4: dict(wide=0.5, brow_tilt=0.6, look=(-0.5, 0.15), smile=-0.2, ears=-0.2),
    5: dict(wide=0.6, brow_tilt=0.9, look=(-0.6, 0.15), smile=-0.4, ears=-0.2),
    6: dict(wide=0.5, brow_tilt=0.8, look=(-0.5, 0.15), smile=-0.3, ears=-0.4),
    7: dict(wide=0.7, brow_up=0.4, brow_tilt=1.0, look=(-0.35, 0.1), smile=-0.6, ears=-0.8, pupil=1.25),
    8: dict(wide=0.6, brow_up=0.5, look=(-0.5, 0.3), ears=0.3),
    9: dict(wide=0.2, smile=1.0, look=(-0.45, 0.1), ears=0.9, pupil=1.1),
    10: dict(wide=0.9, brow_up=0.8, smile=-0.1, look=(-0.6, 0.15), ears=0.2, pupil=0.8),
    11: dict(wide=0.5, brow_tilt=0.5, smile=0.3, look=(-0.55, 0.1), ears=-0.1),
    12: dict(wide=1.0, brow_tilt=1.0, smile=-0.5, look=(-0.6, -0.2), ears=-0.7, pupil=0.75),
    13: dict(wide=0.7, brow_up=0.6, brow_tilt=0.7, look=(-0.55, 0.15), ears=0.3, pupil=1.2),
    14: dict(wide=0.5, brow_up=0.4, look=(-0.55, 0.15), ears=0.4),
    15: dict(wide=0.5, brow_up=0.5, brow_tilt=0.6, look=(-0.5, 0.1), ears=0.2),
    16: dict(wide=0.4, brow_up=0.4, look=(-0.55, 0.15), ears=0.5, smile=0.2),
    17: dict(lid=0.35, brow_tilt=0.2, smile=-0.5, look=(-0.2, -0.3), ears=-0.5),
    18: dict(wide=0.9, brow_up=0.9, smile=0.0, look=(0.1, 0.0), ears=-0.2, pupil=0.75),
    19: dict(wide=0.5, brow_up=0.6, brow_tilt=0.8, smile=0.35, look=(0.55, 0.15), ears=-0.5, pupil=0.85),
}


def face_for(table, t):
    k = line_at(t)
    cur, prev = table[k], table.get(k - 1, table[k])
    mix = ease(t, S[k] - 0.25, S[k] + 0.05)
    out = {}
    for key in set(cur) | set(prev):
        dflt = (0.0, 0.0) if key == "look" else (1.0 if key == "pupil" else 0.0)
        a, b = prev.get(key, dflt), cur.get(key, dflt)
        out[key] = tuple(x + (y - x) * mix for x, y in zip(a, b)) if isinstance(a, tuple) else a + (b - a) * mix
    return out


def speech(who, frame):
    o = ENV[who][frame] if frame < len(ENV[who]) else 0.0
    return dict(open_=0.62 * o, round_=SHAPES[frame] if frame < len(SHAPES) else 0.0)


def blend(table, t, default):
    k = line_at(t)
    a, b = table.get(k - 1, default), table.get(k, default)
    return a + (b - a) * ease(t, S[k] - 0.25, S[k] + 0.15)


def nod(who, frame):
    """The head moves with the voice, so a speaker is never still."""
    lo = max(0, frame - 6)
    vals = ENV[who][lo : frame + 1]
    return sum(vals) / max(1, len(vals))


def pose_moose(t, frame):
    f = face_for(MOOSE_FACE, t)
    f.update(speech("moose", frame))
    f["blink"] = blink_at(t, MOOSE_BLINKS)
    turn = blend({2: 0.15, 8: -0.05, 10: 0.35, 11: 0.2, 12: -0.12, 14: 0.05, 16: 0.1}, t, 0.18)
    lean = blend({2: 0.14, 10: 0.10, 12: 0.12}, t, 0.0) + 0.05 * nod("moose", frame)
    pets.set_face(moose, turn=turn, lean=lean, tilt=0.03 * math.sin(t * 0.9), tail=0.6 * math.sin(t * (4.0 if 10 <= line_at(t) <= 12 else 1.1)), **f)
    bpy.context.view_layer.update()
    world = moose["root"].matrix_world
    rest_l, rest_r = world @ Vector(moose["rest"]["L"]), world @ Vector(moose["rest"]["R"])
    # Line 2: the near paw comes down on the space bar.
    over, down = KEYS + Vector((-0.135, -0.05, 0.17)), KEYS + Vector((-0.135, -0.05, 0.088))
    paw = rest_l.lerp(over, ease(t, S[2] + 0.1, T_SPACE - 0.2))
    paw = paw.lerp(down, ease(t, T_SPACE - 0.14, T_SPACE) * (1 - 0.6 * ease(t, T_SPACE + 0.4, T_SPACE + 0.7)))
    for word in ("star", "dot"):
        tw = W(word, S[2])
        paw = paw.lerp(down, math.sin(math.pi * max(0.0, min(1.0, (t - tw + 0.1) / 0.28))) * (1 if t < E[2] else 0))
    paw = paw.lerp(rest_l, ease(t, E[2] - 0.1, E[2] + 0.35))
    if t > S[3] + 0.5:
        paw = rest_l
    pets.set_arm(moose, "L", paw)
    # Line 12: the far paw swipes the drive out of the hub, the way a cat clears a shelf.
    before, after = HUB + Vector((0.13, -0.01, 0.20)), HUB + Vector((-0.24, -0.06, 0.22))
    paw = rest_r.lerp(before, ease(t, T_OUT - 0.75, T_OUT - 0.18))
    paw = paw.lerp(after, ease(t, T_OUT - 0.10, T_OUT + 0.13))
    paw = paw.lerp(rest_r, ease(t, T_OUT + 0.45, T_OUT + 0.95))
    pets.set_arm(moose, "R", paw)


def pose_bean(t, frame):
    f = face_for(BEAN_FACE, t)
    f.update(speech("bean", frame))
    f["blink"] = blink_at(t, BEAN_BLINKS)
    k = line_at(t)
    turn = blend({1: -0.22, 3: -0.4, 7: -0.18, 9: -0.22, 17: -0.15, 19: 0.22, 18: -0.1}, t, -0.42)
    lean = blend({3: 0.12, 5: 0.08, 7: 0.10, 12: -0.06, 17: 0.14}, t, 0.02) + 0.07 * nod("bean", frame)
    hop = 0.018 * abs(math.sin(t * 8)) if k in (1, 9) and S[k] < t < E[k] else 0.0
    shaking = k in (1, 12) or (k == 10 and t > S[10] + 1)
    shake = (0.0028 * math.sin(t * 47), 0, 0) if shaking else (0, 0, 0)
    pets.set_face(bean, turn=turn, lean=lean, tilt=0.04 * math.sin(t * 1.3 + 1), hop=hop, shake=shake, **f)


# Cameras -----------------------------------------------------------------------------------
# (loc, at, lens, f-stop, focus, shift_y). Positive shift_y moves the picture down the frame.

OPEN = ((0.05, -2.20, 0.66), (0.02, 0.0, 0.50), 27, 9.0, (0.0, -0.2, 0.55), 0.030)
OPEN_IN = ((0.05, -2.08, 0.66), (0.02, 0.0, 0.50), 27, 9.0, (0.0, -0.2, 0.55), 0.030)
WIDE = ((0.04, -2.00, 0.66), (0.01, 0.0, 0.52), 28, 9.0, (0.0, -0.2, 0.5), -0.015)
WIDE_IN = ((0.04, -1.88, 0.64), (0.01, 0.0, 0.52), 28, 9.0, (0.0, -0.2, 0.5), -0.015)
SPACE = ((0.10, -1.62, 0.66), (-0.06, -0.24, 0.34), 22, 8.0, (0.05, -0.40, 0.2), -0.028)
SPACE_IN = ((0.10, -1.50, 0.62), (-0.05, -0.26, 0.32), 22, 8.0, (0.05, -0.40, 0.2), -0.028)
MOOSE_CU = ((-0.18, -1.42, 0.82), (-0.34, 0.05, 0.66), 32, 6.3, (-0.36, -0.10, 0.74), 0.06)
MOOSE_IN = ((-0.20, -1.28, 0.80), (-0.34, 0.05, 0.67), 33, 6.3, (-0.36, -0.10, 0.74), 0.06)
BEAN_CU = ((0.46, -1.34, 0.54), (0.37, -0.10, 0.44), 32, 6.3, (0.38, -0.24, 0.46), 0.09)
BEAN_IN = ((0.45, -1.22, 0.53), (0.37, -0.10, 0.44), 33, 6.3, (0.38, -0.24, 0.46), 0.09)
_mid = slot_at(11 * storeroom.COLS + 14)
CLOSEUP = ((_mid.x + 0.06, WALL_Y_ := storeroom.WALL_Y - 0.62, _mid.z + 0.03), tuple(_mid), 30, 9.0, tuple(_mid), 0.03)
CLOSEUP_IN = ((_mid.x + 0.03, WALL_Y_ + 0.08, _mid.z + 0.02), tuple(_mid), 30, 9.0, tuple(_mid), 0.03)
WALL = ((0.0, -2.05, 1.16), (0.0, storeroom.WALL_Y, 1.12), 23, 11.0, (0, storeroom.WALL_Y, 1.1), 0.012)
WALL_IN = ((0.0, -1.95, 1.17), (0.0, storeroom.WALL_Y, 1.12), 23, 11.0, (0, storeroom.WALL_Y, 1.1), 0.012)
HUB_CAM = ((-0.34, -1.75, 0.60), (-0.34, -0.10, 0.42), 24, 8.0, (-0.42, -0.36, 0.3), 0.012)


def shots():
    cut = lambda k: S[k] - 0.12  # noqa: E731
    return [
        (0.0, cut(2), [(0.0, OPEN), (cut(2), OPEN_IN)]),
        (cut(2), cut(3), [(cut(2), SPACE), (cut(3), SPACE_IN)]),
        (cut(3), cut(4), [(cut(3), BEAN_CU)]),
        (cut(4), cut(5), [(cut(4), MOOSE_CU), (cut(5), MOOSE_IN)]),
        (cut(5), cut(6), [(cut(5), BEAN_CU), (cut(6), BEAN_IN)]),
        (cut(6), cut(7), [(cut(6), MOOSE_CU), (cut(7), MOOSE_IN)]),
        (cut(7), cut(8), [(cut(7), BEAN_CU), (cut(8), BEAN_IN)]),
        (cut(8), T_DATA - 0.1, [(cut(8), CLOSEUP), (T_DATA - 0.1, CLOSEUP_IN)]),
        (T_DATA - 0.1, cut(9), [(T_DATA - 0.1, WALL), (cut(9), WALL_IN)]),
        (cut(9), cut(10), [(cut(9), BEAN_CU), (cut(10), BEAN_IN)]),
        (cut(10), W("it's", S[10] + 0.5) - 0.1, [(cut(10), MOOSE_IN)]),
        (W("it's", S[10] + 0.5) - 0.1, cut(11), [(cut(10), WALL), (cut(11), WALL_IN)]),
        (cut(11), cut(12), [(cut(11), BEAN_CU)]),
        (cut(12), T_STOP - 0.1, [(cut(12), WALL_IN), (T_STOP, WALL)]),
        (T_STOP - 0.1, cut(13), [(T_STOP, HUB_CAM)]),
        (cut(13), cut(14), [(cut(13), BEAN_CU)]),
        (cut(14), W("but", S[14]) - 0.1, [(cut(14), WIDE), (W("but", S[14]), WIDE_IN)]),
        (W("but", S[14]) - 0.1, cut(15), [(W("but", S[14]), MOOSE_CU), (cut(15), MOOSE_IN)]),
        (cut(15), cut(16), [(cut(15), BEAN_CU)]),
        (cut(16), cut(17), [(cut(16), WIDE), (cut(17), WIDE_IN)]),
        (cut(17), cut(18), [(cut(17), BEAN_CU)]),
        (cut(18), cut(19), [(cut(18), MOOSE_CU), (cut(19), MOOSE_IN)]),
        (cut(19), END + 1, [(cut(19), BEAN_CU), (END, BEAN_IN)]),
    ]


SHOTS = shots()


def camera(t):
    for start, end, keys in SHOTS:
        if start <= t < end:
            vals = [track(t, [(k, c[i]) for k, c in keys]) if len(keys) > 1 else keys[0][1][i] for i in range(6)]
            loc = Vector(vals[0]) + Vector((0.0015 * math.sin(t * 0.9), 0, 0.0012 * math.sin(t * 1.3 + 1)))
            return loc, Vector(vals[1]), vals[2], vals[3], Vector(vals[4]), vals[5], keys[0][1]
    raise ValueError(t)


CAST_SHOWN = {o.name: o.hide_render for o in CAST}


def place(frame):
    t = frame / FPS
    scene.frame_set(frame)
    loc, at, lens, stop, focus, shift, key = camera(t)
    pose_moose(t, frame)
    pose_bean(t, frame)
    place_wall(t)
    # The wall's own shots are from where the cast sit, so they are out of them.
    away = key in (WALL, WALL_IN, CLOSEUP)
    for who in (moose, bean):
        if away:
            who["root"].location = Vector((0, 0, -30))
            for part in (who.get("arms") or {}), (who.get("paws") or {}):
                for o in part.values():
                    o.location = Vector((0, 0, -30))
    bodega.aim(cam, loc, at, lens, stop, focus)
    cam.data.shift_y = shift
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
