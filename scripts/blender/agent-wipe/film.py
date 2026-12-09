"""VR86, the AI agent that wiped production: Egg, Potato and a toy robot, animated to the voice.

The set is `set.py` (VR85's desk plus the robot, the bin, the days sign and
the glass lid). Everything here is timed from the take's line and word times
(`audio/edit-map.json`, `audio/captions/edit.json`), the same files the reel
uses, so the card and the picture move together:

- frame 0: the robot sweeps every customer card and every order ticket into
  the bin, then looks pleased with itself;
- "Zero.": the days sign flips from 41 to 0;
- line 9: last night's backup is back, every card, and the spike short of
  today's tickets;
- "only read": the glass lid comes down on the recipe box; "permission
  denied": the robot reaches for the cards, bonks the glass, its light
  flashes;
- the apology: the robot's eyes turn sorry.

Every frame is 1080 x 1920, framed for the band between the reel's code card
and its subtitle with lens shift, as VR85.

Usage:
    FIRST=0 LAST=99 /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P scripts/blender/agent-wipe/film.py
    FRAMES=0,60,120 renders only those frames.
"""
import array
import json
import math
import os
import sys
import wave

HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
os.environ.setdefault("TAA", "32")
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import set as K  # noqa: E402  (VR86's set: builds everything on import)

L, P = K.L, K.P
ROOT = P.ROOT
AUDIO = os.path.join(ROOT, "curriculum/vertical/86-agent-wipe/audio")
OUT = os.environ.get("OUT", os.path.join(ROOT, "out/vr86/film"))
FPS = 30
scene = P.scene
scene.render.fps = FPS
scene.render.resolution_x, scene.render.resolution_y = 1080, 1920
scene.render.image_settings.compression = 15
egg, potato = P.egg, P.potato
TAKE = json.load(open(os.path.join(AUDIO, "edit-map.json")))
WORDS = json.load(open(os.path.join(AUDIO, "captions", "edit.json")))
assert len(TAKE) == 12, len(TAKE)
S = [None] + [row["startS"] for row in TAKE]
E = [None] + [row["endS"] for row in TAKE]
END = TAKE[-1]["endS"] + 1.4
FRAMES = int(END * FPS)
BOOK = P.BOOK_TOP


# Timing -----------------------------------------------------------------------------------------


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


# Voice ------------------------------------------------------------------------------------------


def speaker_at(t):
    for row in TAKE:
        if row["startS"] <= t < row["endS"] + 0.08:
            return row["speaker"]
    return None


def load_envelopes():
    total = FRAMES + 2
    env = {"egg": [0.0] * total, "potato": [0.0] * total}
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
        smooth = values[:]
        for i in range(1, len(values)):
            rise = 0.7 if values[i] > smooth[i - 1] else 0.38
            smooth[i] = smooth[i - 1] + (values[i] - smooth[i - 1]) * rise
        env[who] = smooth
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


def clear_of(times, a, b):
    return tuple(b if a <= x < b else x for x in times)


# Beats ------------------------------------------------------------------------------------------

T_SWEEP = 0.15  # the robot's TRUNCATE: everything into the bin in 0.9 s
T_ZERO = W("zero", S[8])
T_RESTORE = S[9] - 0.12  # the cut to line 9: last night's backup is back
T_LID = (W("only", S[10]) - 0.2, W("read", S[10]) + 0.2)
T_REACH = W("command", S[10])
T_BONK = W("denied", S[10])
T_SORRY = W("says", S[11])
KEEP_TICKETS = 26  # of the spike's 30: today's orders are not in the backup

# Egg's eyes are open on her two big reactions.
EGG_BLINKS = clear_of(clear_of(blinks(1.9, 3.1), S[5] - 0.3, S[5] + 0.9), S[7] - 0.3, S[7] + 0.9)
POTATO_BLINKS = clear_of(blinks(2.7, 3.6), T_ZERO - 0.4, T_ZERO + 0.5)

# A pile in the bin once the sweep has landed, so the bin reads as full.
PILE = []
for i in range(16):
    c = K.box("bin pile", (0, 0, 0), (0.12, 0.002, 0.16) if i % 3 else (0.10, 0.002, 0.14), K.L.CARD if i % 2 else K.L.PAPER, 0)
    c.location = K.BIN_TOP + Vector((0.05 * math.sin(i * 2.3), 0.05 * math.cos(i * 1.7), -0.02 - 0.006 * i))
    c.rotation_euler = (1.2 + 0.3 * math.sin(i), 0.4 * math.cos(i), i * 0.9)
    c.hide_render = True
    PILE.append(c)


def props(t):
    if t < T_RESTORE - 0.01:
        landed = K.sweep(t, T_SWEEP)
        for i, c in enumerate(PILE):
            c.hide_render = landed < 4 * (i + 1)
    else:
        K.restore(KEEP_TICKETS)
        for c in PILE:
            c.hide_render = False
    K.sign(ease(t, T_ZERO - 0.05, T_ZERO + 0.25))
    K.lid(ease(t, *T_LID))


# Faces -----------------------------------------------------------------------------------------

EGG_FACE = {
    1: dict(wide=0.5, smile=0.9, brow_up=0.6, look=(0.45, 0.1), pupil=1.15),
    2: dict(wide=0.4, smile=0.6, brow_up=0.4, look=(0.55, 0.05)),
    3: dict(wide=0.5, smile=0.8, brow_up=0.5, look=(-0.55, -0.35)),
    4: dict(wide=0.3, smile=0.3, look=(0.55, 0.05)),
    5: dict(wide=1.0, brow_up=0.8, brow_tilt=1.0, smile=-0.2, look=(0.0, 0.05), pupil=0.65),
    6: dict(wide=1.0, brow_up=0.9, brow_tilt=1.0, look=(0.5, 0.0), pupil=0.6),
    7: dict(wide=1.0, brow_up=1.0, brow_tilt=1.0, look=(0.1, 0.2), pupil=0.55),
    8: dict(lid=0.3, brow_tilt=1.0, smile=-0.45, look=(-0.2, 0.35)),
    9: dict(wide=0.6, brow_tilt=0.8, smile=-0.2, look=(0.55, 0.0)),
    10: dict(wide=0.6, brow_up=0.4, look=(-0.6, -0.3)),
    11: dict(wide=0.6, smile=0.7, brow_up=0.6, look=(-0.5, -0.45)),
    12: dict(wide=0.8, brow_tilt=0.8, smile=-0.3, look=(0.55, 0.0)),
}
POTATO_FACE = {
    1: dict(lid=0.4, look=(-0.6, 0.0)),
    2: dict(lid=0.35, brow_up=0.35, brow_tilt=-0.5, look=(-0.1, 0.05)),
    3: dict(lid=0.45, brow_tilt=-0.4, look=(-0.6, -0.1)),
    4: dict(lid=0.3, brow_tilt=-0.2, look=(-0.1, 0.05)),
    5: dict(lid=0.4, look=(-0.6, 0.0)),
    6: dict(lid=0.3, brow_tilt=-0.5, look=(-0.6, -0.2)),
    7: dict(lid=0.5, look=(-0.6, 0.0)),
    8: dict(lid=0.6, brow_tilt=-0.3, look=(-0.4, 0.5)),
    9: dict(lid=0.45, look=(-0.6, 0.0)),
    10: dict(lid=0.25, brow_tilt=-0.5, look=(-0.6, -0.3)),
    11: dict(lid=0.5, brow_up=0.3, brow_tilt=-0.4, look=(-0.6, -0.2)),
    12: dict(lid=0.55, brow_up=-0.1, brow_tilt=-0.4, smile=0.05, look=(-0.1, 0.05)),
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


def pose_egg(t, frame):
    f = face_for(EGG_FACE, t)
    f.update(speech("egg", frame))
    f["blink"] = blink_at(t, EGG_BLINKS)
    k = line_at(t)
    turn = {1: 0.1, 3: -0.35, 10: -0.35, 11: -0.3}.get(k, 0.25)
    shake = (0.0028 * math.sin(t * 41), 0, 0) if k in (6, 7) else (0, 0, 0)
    hop = 0.014 * abs(math.sin(t * 8)) if k == 1 and 1.2 < t < 3.2 else 0.0
    (L.hide_tree_show if k in (5, 6, 7, 8, 9) else L.hide_tree)(L.SWEAT)
    P.set_face(egg, turn=turn, shake=shake, hop=hop, **f)
    bpy.context.view_layer.update()
    if k == 1 and t > 1.1:  # cheering, both mitts up
        up = ease(t, 1.1, 1.5)
        P.set_arm(egg, "R", Vector((-0.38, -0.20, 0.26 + 0.22 * up)))
        P.set_arm(egg, "L", Vector((0.06, -0.20, 0.26 + 0.22 * up)))
    elif k in (6, 7):  # hands to her face, beside it, not on it
        P.set_arm(egg, "R", Vector((-0.40, -0.20, 0.40)))
        P.set_arm(egg, "L", Vector((0.08, -0.20, 0.40)))
    else:
        P.set_arm(egg, "L", Vector((-0.02, -0.34, 0.21)))
        P.set_arm(egg, "R", Vector((-0.30, -0.35, 0.21)))


def pose_potato(t, frame):
    f = face_for(POTATO_FACE, t)
    f.update(speech("potato", frame))
    f["blink"] = blink_at(t, POTATO_BLINKS)
    k = line_at(t)
    turn = {2: 0.1, 4: 0.1, 8: 0.05, 12: 0.12}.get(k, -0.3)
    P.set_face(potato, turn=turn, **f)
    bpy.context.view_layer.update()
    home = Vector((0.52, -0.30, BOOK + 0.065))
    if k == 12:
        sip = ease(t, S[12] + 0.6, S[12] + 1.0) - ease(t, S[12] + 3.4, S[12] + 3.8)
        P.MUG.location = home.lerp(Vector((0.36, -0.40, 0.235)), sip)
    else:
        P.MUG.location = home
    P.set_arm(potato, "L", P.MUG.location + Vector((0.04, 0.0, -0.01)) if k == 12 else Vector((0.44, -0.36, 0.21)))
    P.set_arm(potato, "R", Vector((0.06, -0.40, 0.20)))


def pose_robot(t):
    sweep = ease(t, T_SWEEP, T_SWEEP + 0.25) - ease(t, T_SWEEP + 0.9, T_SWEEP + 1.2)
    bonk = math.exp(-max(0.0, t - T_BONK) * 6) if t >= T_BONK else 0.0
    K.robot_arm("R", swing=1.15 * sweep, lift=0.4 * sweep)
    K.robot_arm("L", swing=0.15 * math.sin(t * 2.0))
    # Line 10: it shuffles to the box, looks at it, reaches sideways onto the glass and bounces off.
    near = ease(t, T_REACH - 0.6, T_REACH - 0.2) - ease(t, S[11] - 0.4, S[11] - 0.1)
    K.ROBOT.location = Vector((-0.36, -0.56, BOOK)).lerp(Vector((-0.40, -0.53, BOOK)), near) + Vector((0.016 * bonk, 0, 0))
    wobble = 0.25 * math.sin(math.pi * min(1.0, max(0.0, (t - T_SWEEP) / 0.9))) * (t < T_SWEEP + 0.9)
    K.ROBOT.rotation_euler = (0, 0, math.radians(18) + wobble - 0.25 * near)
    if T_REACH - 0.6 <= t < S[11] - 0.1:
        raise_ = ease(t, T_REACH, T_BONK - 0.05)
        down = ease(t, T_BONK + 0.5, T_BONK + 0.9)
        K.robot_arm("R", swing=0.2 * raise_, lift=-2.45 * raise_ * (1 - 0.3 * bonk) * (1 - down))
    if t >= T_SORRY - 0.1:
        K.robot_face("sorry")
        K.HEAD.rotation_euler = (math.radians(14) * ease(t, T_SORRY - 0.1, T_SORRY + 0.3), 0, 0)
    elif T_SWEEP + 0.9 <= t < S[5]:
        K.robot_face("pleased")
        K.HEAD.rotation_euler = (0, 0.12 * math.sin(t * 3.0), 0)
    else:
        K.robot_face("open", blink_at(t, blinks(2.2, 2.7)))
        look = ease(t, T_REACH - 0.6, T_REACH - 0.2) - ease(t, S[11] - 0.4, S[11] - 0.1)
        K.HEAD.rotation_euler = (0, 0, 0.55 * look)
    flash = bonk if t >= T_BONK else 0.0
    K.LIGHT.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 5 + 40 * flash


# Cameras ----------------------------------------------------------------------------------------
# (loc, at, lens, f-stop, focus, shift_y). shift_y moves the picture by the frame height per unit.

OPEN = ((-0.30, -1.45, 0.46), (-0.34, 0.0, 0.32), 17, 7.0, (-0.3, -0.35, 0.25), 0.10)
OPEN_IN = ((-0.28, -1.32, 0.44), (-0.32, 0.0, 0.32), 17.5, 7.0, (-0.3, -0.35, 0.25), 0.10)
WIDE = ((-0.10, -1.30, 0.38), (-0.12, 0.0, 0.36), 19, 7.0, (-0.1, -0.2, 0.3), 0.115)
WIDE_IN = ((-0.10, -1.18, 0.38), (-0.12, 0.0, 0.36), 20, 7.0, (-0.1, -0.2, 0.3), 0.115)
EGG_CU = ((-0.30, -1.02, 0.42), (-0.14, 0.0, 0.40), 24, 5.6, (-0.16, -0.20, 0.40), 0.06)
POTATO_CU = ((0.12, -1.10, 0.38), (0.19, 0.0, 0.30), 24, 5.6, (0.19, -0.33, 0.30), 0.06)
BOX = ((-0.62, -1.30, 0.52), (-0.66, -0.25, 0.22), 20, 7.0, (-0.6, -0.45, 0.22), 0.03)
BOX_IN = ((-0.60, -1.12, 0.50), (-0.64, -0.25, 0.22), 20, 7.0, (-0.6, -0.45, 0.22), 0.03)
LIDCAM = ((-0.30, -0.98, 0.44), (-0.46, -0.45, 0.27), 24, 7.0, (-0.44, -0.48, 0.27), 0.04)
ROBOT = ((-0.20, -1.00, 0.32), (-0.36, -0.56, 0.24), 30, 5.6, (-0.36, -0.56, 0.26), 0.15)
SIGN = ((-0.55, -0.55, 0.62), (-0.80, 0.98, 0.98), 30, 7.0, (-0.80, 0.98, 0.98), 0.0)
SIGN_IN = ((-0.60, -0.30, 0.72), (-0.80, 0.98, 0.98), 30, 7.0, (-0.80, 0.98, 0.98), 0.0)


def shots():
    cut = lambda k: S[k] - 0.12  # noqa: E731
    return [
        (0.0, cut(2), [(0.0, OPEN), (cut(2), OPEN_IN)]),
        (cut(2), cut(3), [(cut(2), POTATO_CU)]),
        (cut(3), cut(4), [(cut(3), ROBOT)]),
        (cut(4), cut(5), [(cut(4), POTATO_CU)]),
        (cut(5), cut(6), [(cut(5), EGG_CU)]),
        (cut(6), cut(7), [(cut(6), BOX), (cut(7), BOX_IN)]),
        (cut(7), cut(8), [(cut(7), EGG_CU)]),
        (cut(8), cut(9), [(cut(8), SIGN), (cut(9), SIGN_IN)]),
        (cut(9), cut(10), [(cut(9), WIDE)]),
        (cut(10), cut(11), [(cut(10), BOX), (T_REACH - 0.7, BOX_IN), (T_REACH - 0.5, LIDCAM), (cut(11), LIDCAM)]),
        (cut(11), cut(12), [(cut(11), ROBOT)]),
        (cut(12), END + 1, [(cut(12), POTATO_CU)]),
    ]


SHOTS = shots()


def camera(t):
    for start, end, keys in SHOTS:
        if start <= t < end:
            vals = [track(t, [(k, cam[i]) for k, cam in keys]) if len(keys) > 1 else keys[0][1][i] for i in range(6)]
            loc = Vector(vals[0]) + Vector((0.0015 * math.sin(t * 0.9), 0, 0.0012 * math.sin(t * 1.3 + 1)))
            return loc, Vector(vals[1]), vals[2], vals[3], Vector(vals[4]), vals[5]
    raise ValueError(t)


def place(frame):
    t = frame / FPS
    scene.frame_set(frame)
    pose_egg(t, frame)
    pose_potato(t, frame)
    pose_robot(t)
    props(t)
    loc, at, lens, stop, focus, shift = camera(t)
    P.aim(loc, at, lens, stop, focus)
    P.cam.data.shift_y = shift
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
        scene.render.filepath = os.path.join(OUT, f"f{f:04d}.png")
        bpy.ops.render.render(write_still=True)
