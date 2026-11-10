"""VR65, I force pushed to main: the bath attic, animated to the voice.

The set and cast come from `scripts/blender/cast/attic.py`. This file moves
them: faces and lip sync from the take, bodies, the screen, the room's small
motion (rain, steam, the duck, the candle) and a camera that cuts on the lines.

Timing truth is the voice: `curriculum/vertical/65-force-push/audio/take-map.json`
says who speaks when, `captions/take.json` gives each word's time, and
`master/take.wav` gives the loudness that opens each mouth. Every beat below is
looked up from a word, so a new take moves the picture with it.

Rules this file keeps:
- Text a viewer has to read is in focus. A shot that shows the screen is
  focused on it or stopped down so both the screen and the face are sharp.
- Eyes act. Nobody's eyes are shut for longer than a blink or a sigh.

Usage:
    FIRST=0 LAST=1476 /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup \
        -P scripts/blender/force-push/film.py
    FRAMES=0,60,120 ... renders only those frames.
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
sys.path.insert(0, os.path.join(HERE, "..", "no-where"))
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
import attic as A  # noqa: E402
import plush  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
AUDIO = os.path.join(ROOT, "curriculum/vertical/65-force-push/audio")
OUT = os.environ.get("OUT", os.path.join(ROOT, "out/vr65/attic"))
FPS = 24
END = 61.5

scene = A.scene
scene.render.fps = FPS
scene.render.image_settings.compression = 15
pip, bao = A.jr, A.sr
TAKE = json.load(open(os.path.join(AUDIO, "take-map.json")))
WORDS = json.load(open(os.path.join(AUDIO, "captions", "take.json")))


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


def wobble(t, seed):
    return math.sin(t * 7.3 + seed) * 0.5 + math.sin(t * 13.1 + seed * 2.1) * 0.3 + math.sin(t * 23.7 + seed * 0.7) * 0.2


def bare(text):
    return "".join(c for c in text.lower() if c.isalnum())


def W(text, after=0.0):
    """When this word starts, the first time after `after` seconds."""
    for w in WORDS:
        if w["startMs"] / 1000 >= after and bare(w["text"]) == bare(text):
            return w["startMs"] / 1000
    raise KeyError(text)


def W_END(text, after=0.0):
    for w in WORDS:
        if w["startMs"] / 1000 >= after and bare(w["text"]) == bare(text):
            return w["endMs"] / 1000
    raise KeyError(text)


# Voice -----------------------------------------------------------------------


def speaker_at(t):
    for row in TAKE:
        if row["startS"] <= t < row["endS"] + 0.08:
            return row["speaker"]
    return None


def load_envelopes():
    """Mouth opening per frame for each speaker, from the take's loudness."""
    total = int(END * FPS) + 2
    env = {"pip": [0.0] * total, "bao": [0.0] * total}
    w = wave.open(os.path.join(AUDIO, "master", "take.wav"))
    rate = w.getframerate()
    data = array.array("h")
    data.frombytes(w.readframes(w.getnframes()))
    step = rate // FPS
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
            rise = 0.75 if values[i] > smooth[i - 1] else 0.42
            smooth[i] = smooth[i - 1] + (values[i] - smooth[i - 1]) * rise
        env[who] = smooth
    return env


def load_shapes():
    """Round lips for o and u words, wide for the rest."""
    total = int(END * FPS) + 2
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


def stem(n):
    return TAKE[n - 1]["startS"]


# Beats. Every one comes from a word in the take.
T_FIVE = W("five")
T_NONE = W("and", 4.0)
T_SIGH = stem(2)
T_OKAY = W("okay")
T_TYPE = W("type")
T_GIT = stem(3)
T_BUT = W("but", T_GIT)
T_HASH = W("hash", T_GIT)
T_SO = W("so", T_GIT)
T_PUSHBACK = W("push", T_SO)
T_NOTICES_END = W_END("notices")
T_SAYS = stem(4)
T_RIGHT = W("right", T_SAYS)
T_BECAUSE = stem(5)
T_NAME = W("name", T_BECAUSE)
T_THEN = stem(6)
T_DONT = stem(7)
T_REBASE = W("rebase")
T_REWRITES = W("rewrites")
T_LATE = stem(8)
T_JUN = W("jun", T_LATE)
T_GONE = W("gone", T_LATE)
T_ANAS = W("anas", T_LATE)
T_TELL = stem(9)
T_NINE = W("nine")
T_READ = W("read", T_TELL)
T_CODE = stem(10)
T_CODE_END = TAKE[9]["endS"]
T_EXACTLY = stem(11)
T_THERE = W("there", T_EXACTLY)
T_MINUS = W("minus")
T_NEXT = stem(12)
T_REFUSES = W("refuses")
T_FETCHED_END = W_END("fetched")
T_WHY = stem(13)
T_NOBODY = W("nobody")
T_HEH = stem(14)
T_COLD = W("cold")
T_VOICE_END = TAKE[13]["endS"]
T_FLIP = T_NOBODY - 0.25


def blink_at(t, times, length=0.14):
    for b in times:
        if b <= t < b + length:
            return math.sin(math.pi * (t - b) / length)
    return 0.0


# Pip -------------------------------------------------------------------------

P_CHEEK_L = (0.16, -0.34, 0.38)
P_CHEEK_R = (-0.16, -0.34, 0.36)
P_RAISED = (0.30, -0.44, 0.66)
P_UP = (0.24, -0.40, 0.80)
P_TYPE_L = (0.12, -0.40, 0.20)
P_TYPE_R = (-0.12, -0.40, 0.20)
P_LAP_L = (0.18, -0.30, 0.12)
P_LAP_R = (-0.18, -0.30, 0.12)
P_SIGN = (0.32, -0.46, 0.22)

PIP_BLINKS = (T_SIGH + 0.45, T_TYPE + 0.5, T_TYPE + 0.75, T_BUT + 0.9, T_BECAUSE + 1.2, T_NAME + 0.9,
              T_DONT + 0.6, T_TELL + 0.4, T_THERE + 0.9, T_NEXT + 0.8, T_NEXT + 3.2, T_WHY + 1.0, T_COLD + 0.25)

pip_turn = [(0, 0.28), (T_GIT, 0.28), (T_GIT + 0.45, 0.42), (T_SAYS + 3.9, 0.42), (T_BECAUSE + 0.15, 0.28),
            (T_THEN, 0.28), (T_THEN + 0.3, 0.38), (T_DONT - 0.1, 0.38), (T_DONT + 0.15, 0.28),
            (T_LATE + 1.1, 0.30), (T_JUN, 0.42), (T_TELL, 0.42), (T_TELL + 0.25, 0.25), (T_READ, 0.25),
            (T_READ + 0.3, 0.42), (T_EXACTLY, 0.42), (T_EXACTLY + 0.3, 0.25), (T_WHY, 0.25), (T_WHY + 0.3, 0.18)]
pip_look = [(0, (0.55, -0.05)), (2.2, (0.55, -0.05)), (2.35, (0.15, 0.55)), (2.9, (0.15, 0.55)), (3.05, (0.6, 0.0)),
            (T_GIT, (0.6, 0.0)), (T_GIT + 0.35, (0.45, 0.75)), (T_BECAUSE - 0.1, (0.45, 0.75)),
            (T_BECAUSE + 0.15, (0.6, 0.0)), (T_THEN, (0.6, 0.0)), (T_THEN + 0.3, (0.45, 0.7)),
            (T_DONT - 0.1, (0.45, 0.7)), (T_DONT + 0.1, (0.62, 0.0)), (T_JUN - 0.1, (0.62, 0.0)),
            (T_JUN + 0.15, (0.45, 0.75)), (T_TELL, (0.45, 0.75)), (T_TELL + 0.2, (0.62, 0.05)),
            (T_READ, (0.62, 0.05)), (T_READ + 0.25, (0.45, 0.75)), (T_EXACTLY, (0.45, 0.75)),
            (T_EXACTLY + 0.3, (0.65, 0.0)), (T_WHY, (0.65, 0.0)), (T_WHY + 0.3, (0.55, -0.6)),
            (T_NOBODY + 0.2, (0.55, -0.6)), (T_NOBODY + 0.5, (0.62, 0.0))]
pip_wide = [(0, 0.8), (T_FIVE - 0.1, 0.8), (T_FIVE + 0.15, 1.0), (T_GIT, 1.0), (T_BUT + 0.3, 0.45),
            (T_SAYS - 0.3, 0.45), (T_SAYS - 0.15, 1.0), (T_BECAUSE, 0.9), (T_THEN - 0.2, 0.6), (T_THEN + 0.2, 0.7),
            (T_DONT, 0.7), (T_REWRITES, 0.85), (T_LATE, 1.0), (T_TELL, 1.0), (T_TELL + 0.3, 0.8),
            (T_CODE, 0.5), (T_CODE_END, 0.5), (T_THERE, 0.6), (T_THERE + 0.3, 0.3), (T_WHY, 0.4),
            (T_WHY + 0.4, 0.6), (T_HEH, 0.5), (T_HEH + 0.6, 0.85), (T_COLD + 0.4, 0.2)]
pip_fear = [(0, 1.0), (T_GIT + 0.4, 1.0), (T_BUT + 0.2, 0.3), (T_SAYS - 0.3, 0.3), (T_SAYS - 0.15, 0.9),
            (T_BECAUSE, 0.6), (T_THEN, 0.6), (T_THEN + 0.2, 0.1), (T_DONT, 0.1), (T_DONT + 0.4, 0.5),
            (T_REWRITES, 0.8), (T_LATE, 1.0), (T_TELL, 1.0), (T_TELL + 0.3, 0.7), (T_CODE, 0.4),
            (T_THERE, 0.4), (T_THERE + 0.3, 0.0)]
pip_anger = [(0, 0), (T_SAYS + 0.1, 0), (T_SAYS + 0.4, 0.6), (T_BECAUSE - 0.2, 0.6), (T_BECAUSE + 0.1, 0),
             (T_CODE - 0.1, 0), (T_CODE + 0.2, 0.35), (T_CODE_END, 0.35), (T_CODE_END + 0.2, 0)]
pip_squash = [(0, 0.0), (T_FIVE - 0.1, 0.0), (T_FIVE + 0.12, -0.035), (T_NONE, -0.01), (T_NONE + 0.5, 0.055),
              (T_SIGH, 0.04), (T_TYPE, 0.04), (T_TYPE + 0.15, 0.075), (T_GIT - 0.1, 0.06), (T_GIT + 0.25, -0.03),
              (T_GIT + 0.6, 0.0), (T_SAYS - 0.3, 0.0), (T_SAYS - 0.2, 0.07), (T_SAYS + 0.15, 0.0),
              (T_THEN, 0.0), (T_THEN + 0.12, -0.04), (T_THEN + 0.4, 0.0), (T_LATE, 0.05), (T_JUN, 0.05),
              (T_JUN + 0.08, 0.09), (T_JUN + 0.35, 0.05), (T_ANAS, 0.05), (T_ANAS + 0.08, 0.09),
              (T_ANAS + 0.35, 0.05), (T_TELL, 0.05), (T_TELL + 0.3, 0.0), (T_THERE, 0.0), (T_THERE + 0.2, 0.10),
              (T_THERE + 0.6, -0.03), (T_THERE + 1.0, 0.0), (T_MINUS, 0.0), (T_MINUS + 0.1, 0.04),
              (T_MINUS + 0.4, 0.0)]
pip_lean = [(0, 0.0), (T_NONE, 0.0), (T_NONE + 0.4, 0.08), (T_GIT, 0.08), (T_GIT + 0.4, -0.16),
            (T_SO, -0.16), (T_SO + 0.3, 0.05), (T_SAYS - 0.3, 0.05), (T_SAYS - 0.1, -0.12), (T_BECAUSE - 0.1, -0.12),
            (T_BECAUSE + 0.2, 0.0), (T_THEN, 0.0), (T_THEN + 0.3, -0.10), (T_DONT - 0.1, -0.10), (T_DONT + 0.2, 0.03),
            (T_JUN, 0.03), (T_JUN + 0.2, -0.12), (T_TELL, -0.12), (T_TELL + 0.2, 0.0), (T_READ, 0.0),
            (T_READ + 0.25, -0.14), (T_EXACTLY, -0.14), (T_EXACTLY + 0.3, 0.0), (T_NEXT, 0.0), (T_NEXT + 0.5, 0.06),
            (T_NEXT + 0.8, 0.0), (T_REFUSES, 0.0), (T_REFUSES + 0.3, 0.06), (T_REFUSES + 0.6, 0.0),
            (T_WHY, 0.0), (T_WHY + 0.3, 0.12), (T_NOBODY + 0.2, 0.12), (T_NOBODY + 0.5, 0.0)]
pip_smile = [(0, -0.2), (T_BUT, -0.2), (T_BUT + 0.5, 0.35), (T_SAYS - 0.3, 0.35), (T_SAYS - 0.15, -0.4),
             (T_THEN, -0.3), (T_THEN + 0.3, 0.45), (T_DONT, 0.45), (T_DONT + 0.2, -0.2), (T_LATE, -0.5),
             (T_THERE, -0.4), (T_THERE + 0.3, 0.8), (T_MINUS, 0.7), (T_MINUS + 0.2, 0.1), (T_NEXT, 0.2),
             (T_WHY, 0.3), (T_NOBODY, 0.6), (T_HEH, 0.6), (T_COLD + 0.3, -0.3)]
pip_lid = [(0, 0.0), (T_CODE - 0.1, 0.0), (T_CODE + 0.2, 0.3), (T_CODE_END, 0.3), (T_CODE_END + 0.2, 0.0),
           (T_COLD + 0.3, 0.0), (T_COLD + 0.7, 0.35)]
pip_tilt = [(0, 0.0), (T_WHY, 0.0), (T_WHY + 0.3, 0.12), (T_NOBODY + 0.2, 0.12), (T_NOBODY + 0.5, 0.0)]
pip_arm_l = [(0, P_CHEEK_L), (T_GIT + 0.1, P_CHEEK_L), (T_GIT + 0.55, P_RAISED), (T_SO, P_RAISED),
             (T_SO + 0.3, P_TYPE_L), (T_NOTICES_END + 0.1, P_TYPE_L), (T_NOTICES_END + 0.3, P_CHEEK_L),
             (T_RIGHT - 0.3, P_CHEEK_L), (T_RIGHT, P_RAISED), (T_BECAUSE - 0.1, P_RAISED),
             (T_BECAUSE + 0.2, P_CHEEK_L), (T_THEN, P_CHEEK_L), (T_THEN + 0.35, P_UP), (T_DONT - 0.1, P_UP),
             (T_DONT + 0.2, P_CHEEK_L), (T_THERE, P_CHEEK_L), (T_THERE + 0.3, P_LAP_L), (T_WHY, P_LAP_L),
             (T_WHY + 0.35, P_SIGN), (T_NOBODY + 0.2, P_SIGN), (T_NOBODY + 0.5, P_LAP_L)]
pip_arm_r = [(0, P_CHEEK_R), (T_SO, P_CHEEK_R), (T_SO + 0.3, P_TYPE_R), (T_NOTICES_END + 0.1, P_TYPE_R),
             (T_NOTICES_END + 0.3, P_CHEEK_R), (T_THERE, P_CHEEK_R), (T_THERE + 0.3, P_LAP_R)]


def typing(t, a, b, rate=11.0):
    return 0.03 * abs(math.sin(t * rate)) if a <= t < b else 0.0


def pose_pip(t, f):
    jaw = ENV["pip"][f]
    whisper = 0.6 if t < T_SIGH or T_LATE <= t < T_TELL else 1.0
    fear = track(t, pip_fear)
    anger = track(t, pip_anger)
    tremble = 0.006 * fear
    shake = (tremble * wobble(t * 2.2, 1.0), 0, tremble * 0.6 * wobble(t * 2.6, 4.0))
    sweat = (t * 0.11) % 1.0 if fear > 0.55 else -1
    plush.set_face(
        pip,
        turn=track(t, pip_turn),
        lean=track(t, pip_lean),
        tilt=track(t, pip_tilt),
        squash=track(t, pip_squash),
        shake=shake,
        wide=track(t, pip_wide),
        lid=track(t, pip_lid),
        look=track(t, pip_look),
        brow_up=0.28 * fear + 0.05 + 0.2 * max(0.0, track(t, pip_smile)),
        brow_tilt=0.9 * fear - 0.8 * anger,
        open_=jaw * 0.8 * whisper,
        round_=SHAPES[f],
        smile=track(t, pip_smile),
        sweat=sweat,
        blink=blink_at(t, PIP_BLINKS),
    )
    m = pip["root"].matrix_world
    shiver = Vector((0, 0, 0.012 * math.sin(t * 9) * fear))
    tap = Vector((0, 0, typing(t, T_SO + 0.3, T_NOTICES_END) + typing(t, T_TELL + 0.4, T_TELL + 1.2)))
    plush.set_arm(pip, "L", m @ (Vector(track(t, pip_arm_l)) + shiver + tap))
    plush.set_arm(pip, "R", m @ (Vector(track(t, pip_arm_r)) - shiver + tap))


# Bao -------------------------------------------------------------------------

bao_lid = [(0, 0.55), (T_SIGH, 0.55), (T_SIGH + 0.35, 0.8), (T_SIGH + 0.9, 0.6), (T_OKAY, 0.42), (T_GIT, 0.48),
           (T_SAYS, 0.48), (T_SAYS + 0.2, 0.28), (T_BECAUSE, 0.3), (T_THEN, 0.35), (T_DONT, 0.35),
           (T_DONT + 0.12, 0.0), (T_THERE, 0.0), (T_THERE + 0.5, 0.45), (T_NEXT, 0.4), (T_WHY, 0.45),
           (T_HEH, 0.55), (END, 0.62)]
bao_wide = [(0, 0.0), (T_DONT, 0.0), (T_DONT + 0.15, 0.55), (T_REWRITES, 0.55), (T_REWRITES + 0.2, 0.75),
            (T_LATE, 0.75), (T_JUN, 0.95), (T_TELL, 0.95), (T_TELL + 0.3, 0.4), (T_EXACTLY, 0.4),
            (T_EXACTLY + 0.3, 0.65), (T_THERE, 0.65), (T_THERE + 0.4, 0.0)]
bao_brow_up = [(0, 0.0), (T_SAYS, 0.0), (T_SAYS + 0.2, 0.45), (T_SAYS + 1.0, 0.1), (T_DONT, 0.1),
               (T_DONT + 0.15, 0.6), (T_LATE, 0.6), (T_JUN, 0.9), (T_TELL, 0.9), (T_TELL + 0.3, 0.15),
               (T_THERE, 0.2), (T_THERE + 0.4, 0.0), (T_WHY + 0.3, 0.0), (T_WHY + 0.6, 0.3), (T_HEH, 0.0)]
bao_brow_tilt = [(0, 0.0), (T_REWRITES, 0.0), (T_REWRITES + 0.2, 0.5), (T_TELL, 0.5), (T_TELL + 0.2, -0.55),
                 (T_CODE, -0.55), (T_CODE + 0.3, -0.25), (T_THERE, -0.25), (T_THERE + 0.4, 0.0)]
bao_look = [(0, (-0.25, -0.25)), (T_SIGH, (-0.25, -0.25)), (T_OKAY, (-0.5, 0.0)), (T_SAYS, (-0.5, 0.0)),
            (T_SAYS + 0.15, (-0.4, 0.45)), (T_BECAUSE, (-0.5, 0.0)), (T_NINE - 0.3, (-0.5, 0.0)),
            (T_NINE, (0.5, -0.3)), (T_READ - 0.1, (0.5, -0.3)), (T_READ + 0.1, (-0.5, 0.0)),
            (T_CODE - 0.05, (-0.5, 0.0)), (T_CODE + 0.25, (0.5, -0.3)), (T_EXACTLY, (0.5, -0.3)),
            (T_EXACTLY + 0.3, (-0.5, 0.0)), (T_WHY + 0.3, (-0.5, 0.0)), (T_WHY + 0.5, (-0.1, -0.6)),
            (T_FLIP + 0.3, (-0.1, -0.6)), (T_FLIP + 0.6, (-0.5, 0.0)), (T_HEH, (-0.35, -0.05))]
bao_turn = [(0, -0.30), (T_TYPE - 0.4, -0.30), (T_TYPE, -0.42), (T_NINE - 0.3, -0.42), (T_NINE + 0.1, 0.40),
            (T_READ - 0.1, 0.40), (T_READ + 0.15, -0.30), (T_CODE - 0.05, -0.30), (T_CODE + 0.3, 0.40),
            (T_EXACTLY, 0.40), (T_EXACTLY + 0.35, -0.35), (T_WHY + 0.3, -0.35), (T_WHY + 0.6, -0.10),
            (T_FLIP + 0.4, -0.10), (T_FLIP + 0.7, -0.35)]
bao_rise = [(0, 0.0), (T_TELL - 0.05, 0.0), (T_TELL + 0.3, 0.15), (T_THERE, 0.15), (T_THERE + 1.6, 0.0)]
# His resting mouth is a small content curve, so a closed mouth never reads as a straight stick.
bao_smile = [(0, 0.45), (T_SIGH, 0.45), (T_OKAY, 0.35), (T_BECAUSE, 0.35), (T_DONT, 0.1), (T_DONT + 0.2, -0.35),
             (T_TELL, -0.45), (T_EXACTLY, -0.1), (T_EXACTLY + 0.2, 0.6), (T_THERE + 0.5, 0.55), (T_NEXT, 0.4),
             (T_HEH, 0.35), (END, 0.35)]
bao_lean = [(0, 0.0), (T_BECAUSE, 0.0), (T_BECAUSE + 0.3, 0.05), (T_THEN, 0.0), (T_DONT, 0.0),
            (T_DONT + 0.15, 0.10), (T_TELL, 0.10), (T_TELL + 0.3, 0.0)]
B_RIM_L = A.TUB + Vector((A.TUB_R * math.sin(0.95), -A.TUB_R * math.cos(0.95), A.TUB_H + 0.05))
B_RIM_R = A.TUB + Vector((A.TUB_R * math.sin(-0.95), -A.TUB_R * math.cos(-0.95), A.TUB_H + 0.05))
B_KEYS = A.LAPTOP.location + Vector((-0.05, 0.02, 0.04))
B_SIGN = A.SIGN + Vector((0.0, -0.06, 0.42))
bao_arm_l = [(0, tuple(B_RIM_L)), (T_NINE - 0.2, tuple(B_RIM_L)), (T_NINE + 0.25, tuple(B_KEYS)),
             (T_NEXT - 0.2, tuple(B_KEYS)), (T_NEXT + 0.2, tuple(B_RIM_L))]
bao_arm_r = [(0, tuple(B_RIM_R)), (T_WHY + 0.2, tuple(B_RIM_R)), (T_WHY + 0.6, tuple(B_SIGN)),
             (T_FLIP + 0.4, tuple(B_SIGN)), (T_FLIP + 0.8, tuple(B_RIM_R))]
BAO_BLINKS = (T_TYPE + 1.0, T_RIGHT + 0.6, T_NAME + 0.7, T_THEN + 0.6, T_NEXT + 1.1, T_REFUSES + 1.2, T_COLD + 0.5)


def pose_bao(t, f):
    jaw = ENV["bao"][f]
    breath = 0.012 * math.sin(t * 1.25)
    sigh = (-0.05 * ease(t, T_SIGH, T_SIGH + 0.4) + 0.08 * ease(t, T_SIGH + 0.45, T_SIGH + 0.95)
            - 0.03 * ease(t, T_SIGH + 1.0, T_SIGH + 1.6))
    jolt = -0.04 * ease(t, T_DONT, T_DONT + 0.1) * (1 - ease(t, T_DONT + 0.15, T_DONT + 0.5))
    enter = 0.03 * ease(t, T_THERE - 0.05, T_THERE + 0.05) * (1 - ease(t, T_THERE + 0.1, T_THERE + 0.4))
    shiver = 0.008 * math.sin(t * 55) * ease(t, T_COLD + 0.2, T_COLD + 0.3) * (1 - ease(t, T_COLD + 0.8, T_COLD + 1.0))
    rise = track(t, bao_rise)
    plush.set_face(
        bao,
        turn=track(t, bao_turn),
        lean=track(t, bao_lean),
        tilt=track(t, [(0, 0.0), (T_TYPE - 0.4, 0.0), (T_TYPE, -0.07), (T_GIT + 1.0, -0.02)]),
        squash=breath + sigh + jolt + enter,
        shake=(shiver, 0, rise + 0.006 * math.sin(t * 1.1)),
        wide=track(t, bao_wide),
        lid=track(t, bao_lid),
        look=track(t, bao_look),
        brow_up=track(t, bao_brow_up),
        brow_tilt=track(t, bao_brow_tilt),
        smile=track(t, bao_smile),
        open_=jaw * 0.7,
        round_=SHAPES[f],
        blink=blink_at(t, BAO_BLINKS, 0.16),
    )
    tap = Vector((0, 0, typing(t, T_CODE + 0.2, T_THERE, 13.0) * 0.8 - 0.03 * ease(t, T_THERE - 0.08, T_THERE)
                  * (1 - ease(t, T_THERE + 0.1, T_THERE + 0.3))))
    # The shared plush mouth is sized for a round face; on his muzzle it reads too wide.
    bao["line"].scale = (0.6, 1, 1)
    plush.set_arm(bao, "L", Vector(track(t, bao_arm_l)) + tap)
    plush.set_arm(bao, "R", Vector(track(t, bao_arm_r)))


# The screen ----------------------------------------------------------------------

def mat(name, color, strength):
    return A.material(name, color, 0.4, 0, strength)


INK = mat("ink", "#F2F4F0", 3.6)
DIM = mat("dim", "#9FB0D9", 1.8)
BRIGHT = mat("bright", "#FFFFFF", 6.0)
ERR = mat("err", "#FF6F61", 3.4)
GOOD = mat("good", "#9BE7B0", 3.2)
CHAT = mat("chat", "#FFD9A8", 3.4)
HASH = mat("hash", "#FFA51F", 2.6)

PUSHED = ["> git push --force", " + 7e70522...6dfa5f9", "   main -> main (forced update)", ""]
TRY = "> git push origin 7e70522:main"
JUN = ["jun $ git pull", " + 7e70522...6dfa5f9", "Successfully rebased and", "  updated refs/heads/main."]
RESCUE = ("bao > git push --force", "      origin 7e70522:main")
LEASE = "> git push --force-with-lease"


def typed(text, a, b, t):
    n = int(len(text) * max(0.0, min(1.0, (t - a) / (b - a))))
    return text[:n]


def screen(t):
    """Four rows and their colours, plus how much of the hash is lit."""
    caret = "_" if int(t * 2) % 2 == 0 else " "
    if t < T_PUSHBACK:
        glow = BRIGHT if T_GIT <= t < T_BUT else INK
        return [(PUSHED[0], glow), (PUSHED[1], DIM), (PUSHED[2], INK), ("> " + caret, INK)], 0
    if t < T_SAYS - 0.25:
        return [(PUSHED[0], INK), (PUSHED[1], BRIGHT), (PUSHED[2], INK),
                (typed(TRY, T_PUSHBACK, T_NOTICES_END - 0.2, t) + caret, INK)], 0
    if t < T_DONT:
        return [(PUSHED[2], DIM), (TRY, INK), ("error: src refspec 7e70522", ERR), ("       does not match any", ERR)], 0
    if t < T_REWRITES:
        return [(TRY, DIM), ("error: src refspec 7e70522", ERR), ("       does not match any", ERR), ("> " + caret, INK)], 0
    if t < T_LATE:
        return [(JUN[0], CHAT), (JUN[1], DIM), (JUN[2], GOOD), (JUN[3], GOOD)], 0
    if t < T_TELL:
        rows = [("#team", DIM), ("", INK), ("", INK), ("", INK)]
        if t >= T_JUN:
            rows[1] = ("Jun: pulled. where is my week??", CHAT)
        if t >= T_ANAS:
            rows[2] = ("Ana: pulling next", CHAT)
        return rows, 0
    if t < T_READ:
        rows = [("#team", DIM), ("Jun: pulled. where is my week??", CHAT), ("Ana: pulling next", CHAT),
                ("Pip: " + typed("ANA DON'T PULL", T_TELL + 0.4, T_TELL + 1.2, t), INK)]
        return rows, 0
    if t < T_EXACTLY:
        lit = int(7 * max(0.0, min(1.0, (t - T_CODE - 0.1) / (T_CODE_END - T_CODE - 0.5))))
        return [(PUSHED[0], DIM), (PUSHED[1], DIM), (PUSHED[2], DIM), ("", INK)], lit
    if t < T_THERE:
        # His command under her line: the same seven characters, lit in both.
        mid = T_EXACTLY + 0.45 * (T_THERE - T_EXACTLY)
        return [(PUSHED[0], DIM), (PUSHED[1], DIM),
                (typed(RESCUE[0], T_EXACTLY, mid, t), BRIGHT),
                (typed(RESCUE[1], mid, T_THERE - 0.2, t), BRIGHT)], 7
    if t < T_NEXT:
        return [(RESCUE[1], DIM), (" + 6dfa5f9...7e70522", GOOD), ("   7e70522 -> main", GOOD),
                ("   (forced update)", GOOD)], 0
    rows = [("> " + typed(LEASE[2:], T_NEXT, T_NEXT + 1.3, t), INK), ("", INK), ("", INK), ("", INK)]
    if t >= T_REFUSES:
        rows[1] = (" ! [rejected]  main -> main", ERR)
        rows[2] = ("   (stale info)", ERR)
        rows[3] = ("> " + caret, INK)
    return rows, 0


HASH_TEXT = A.text("hash lit", "", A.LINE_OBJS[1].location + Vector((0, -0.003, 0)), 0.09, HASH, A.MONO)
HASH_TWO = A.text("hash lit two", "", A.LINE_OBJS[3].location + Vector((0, -0.003, 0)), 0.09, HASH, A.MONO)


def set_screen(t):
    rows, lit = screen(t)
    for obj, (body, material) in zip(A.LINE_OBJS, rows):
        obj.data.body = body
        obj.data.materials[0] = material
    HASH_TEXT.data.body = (" + " + "7e70522"[:lit]) if lit else ""
    HASH_TEXT.hide_render = lit == 0
    typed_hash = rows[3][0].startswith(RESCUE[1]) and lit == 7
    HASH_TWO.data.body = "             7e70522" if typed_hash else ""
    HASH_TWO.hide_render = not typed_hash


# The room ------------------------------------------------------------------------

RAIN_BASE = [(o.location.x, o.location.y, o.location.z) for o in A.RAIN]
STEAM_NODES = A.STEAM.data.materials[0].node_tree.nodes
STEAM_NOISE = STEAM_NODES["noise"]
STEAM_AMOUNT = next(n for n in STEAM_NODES if n.type == "MATH" and n.operation == "MULTIPLY" and n.inputs[1].default_value > 1)
STEAM_HOME = A.STEAM.location.copy()
DUCK_HOME = A.DUCK_ROOT.location.copy()
SIGN_NUMBER = bpy.data.objects["sign number"]
SIGN_TILE = bpy.data.objects["sign tile"]


def room(t):
    for o, (x, y, z) in zip(A.RAIN, RAIN_BASE):
        o.location.z = 0.8 + ((z - 0.8 - t * 5.5) % 3.2)
    STEAM_NOISE.inputs["W"].default_value = t * 0.22
    sigh = ease(t, T_SIGH + 0.45, T_SIGH + 0.9) * (1 - ease(t, T_SIGH + 1.4, T_SIGH + 3.0))
    splash = ease(t, T_TELL, T_TELL + 0.25) * (1 - ease(t, T_TELL + 0.6, T_TELL + 2.2))
    puff = max(sigh, splash)
    # The bath goes cold: the steam thins out after the rescue and is gone by the joke.
    cooling = 1 - 0.9 * ease(t, T_NEXT, T_COLD)
    STEAM_AMOUNT.inputs[1].default_value = (2.0 + 2.6 * puff) * cooling
    A.STEAM.location = STEAM_HOME + Vector((0, 0, 0.12 * puff))
    ripple = 1 + 2.5 * sigh + 5.0 * splash
    A.DUCK_ROOT.location = DUCK_HOME + Vector((0, 0, 0.006 * ripple * math.sin(t * 2.3)))
    A.DUCK_ROOT.rotation_euler = (0.07 * ripple * math.sin(t * 1.7 + 0.5), 0.05 * ripple * math.sin(t * 1.3),
                                  0.2 * math.sin(t * 0.21))
    A.FLAME.scale = (0.016, 0.016, 0.035 * (1 + 0.15 * wobble(t * 1.4, 9)))
    A.CANDLE.data.energy = 8 * (1 + 0.2 * wobble(t * 1.4, 9))
    # The counter flips to 0 as she says nobody lost anything.
    k = 1 - 0.92 * (ease(t, T_FLIP - 0.2, T_FLIP) * (1 - ease(t, T_FLIP, T_FLIP + 0.2)))
    SIGN_TILE.scale.z = k
    SIGN_NUMBER.scale.z = k
    SIGN_NUMBER.data.body = "0" if t >= T_FLIP else "1"
    set_screen(t)


# Camera ----------------------------------------------------------------------------

PIP_EYES = (-0.57, -0.33, 1.02)
BAO_EYES = (0.40, -0.34, 1.06)
BAO_UP = (0.40, -0.34, 1.21)
SCREEN = tuple(A.SCREEN)
HASH_AT = (-0.48, 1.10, 2.205)
SIGN_AT = tuple(A.SIGN + Vector((0, 0, 0.22)))
COVER_SHOT = ((0.0, -4.4, 1.35), (0.0, 0, 1.49), 30, 5.6, (0.0, -0.2, 1.1))
WIDE = ((0.0, -4.7, 1.25), (0.0, 0, 1.22), 38, 4.0, (0.0, -0.2, 1.0))
# The screen is wider than a portrait frame, so its close-ups sit back far
# enough to hold every row from its first character, centred on the text.
INSERT = ((-0.12, -1.35, 2.0), (-0.12, 1.12, 2.10), 26, 5.6, SCREEN)
INSERT_IN = ((-0.12, -1.18, 2.02), (-0.12, 1.12, 2.11), 26, 5.6, SCREEN)
PIP_LOW = ((-1.02, -1.40, 0.70), (-0.30, 0.6, 1.70), 30, 6.0, (-0.45, 0.2, 1.4))
PIP_LOW_IN = ((-0.93, -1.30, 0.86), (-0.26, 0.6, 1.86), 32, 6.0, (-0.45, 0.2, 1.45))


def shot(start, end, *keys):
    return (start, end, list(keys))


SHOTS = [
    # The hook: her eyes, so close you can see them shake. A push in on "five people".
    shot(0.0, T_NONE - 0.05,
         (0.0, ((-0.86, -1.46, 1.10), (-0.57, -0.30, 1.0), 46, 1.8, PIP_EYES)),
         (T_FIVE - 0.05, ((-0.82, -1.34, 1.13), (-0.56, -0.30, 1.0), 50, 1.8, PIP_EYES)),
         (T_FIVE + 0.3, ((-0.78, -1.30, 1.15), (-0.55, -0.30, 1.0), 58, 1.8, PIP_EYES)),
         (T_NONE, ((-0.77, -1.28, 1.16), (-0.55, -0.30, 1.0), 59, 1.8, PIP_EYES))),
    # The reveal: the whole attic, and the one person who is not worried.
    shot(T_NONE - 0.05, T_SIGH - 0.05,
         (T_NONE, ((0.10, -2.7, 1.05), (0.05, 0, 1.05), 30, 4.0, (0.2, -0.3, 0.95))),
         (T_SIGH, ((0.0, -4.2, 1.28), (0.0, 0, 1.25), 34, 4.0, (0.2, -0.3, 0.95)))),
    # Bao, from her side. He rises with the breath, eyes half open.
    shot(T_SIGH - 0.05, T_GIT - 0.08,
         (T_SIGH, ((0.02, -2.10, 1.12), (0.35, -0.25, 0.97), 48, 2.4, BAO_EYES)),
         (T_SIGH + 0.5, ((0.03, -2.07, 1.17), (0.35, -0.25, 1.02), 48, 2.4, BAO_EYES)),
         (T_OKAY, ((0.04, -2.03, 1.13), (0.35, -0.25, 0.98), 50, 2.4, BAO_EYES)),
         (T_GIT, ((0.08, -1.92, 1.12), (0.35, -0.25, 0.98), 54, 2.4, BAO_EYES))),
    # Low past her to the screen, stopped down so the command is sharp too.
    shot(T_GIT - 0.08, T_PUSHBACK - 0.1, (T_GIT, PIP_LOW), (T_PUSHBACK, PIP_LOW_IN)),
    # Her failed push, typed out, then the error.
    shot(T_PUSHBACK - 0.1, T_SAYS + 1.0, (T_PUSHBACK, INSERT), (T_SAYS + 1.0, INSERT_IN)),
    # Her, angry at the screen, pointing at it.
    shot(T_SAYS + 1.0, T_BECAUSE - 0.08,
         (T_SAYS + 1.0, ((-0.66, -1.95, 1.10), (-0.52, 0.2, 1.47), 36, 5.0, PIP_EYES)),
         (T_BECAUSE, ((-0.64, -1.75, 1.10), (-0.50, 0.2, 1.50), 38, 5.0, PIP_EYES))),
    # Bao explains: a two-shot from his side, her small and listening.
    shot(T_BECAUSE - 0.08, T_THEN - 0.08,
         (T_BECAUSE, ((0.75, -2.55, 1.20), (-0.05, 0, 1.36), 34, 3.2, BAO_EYES)),
         (T_THEN, ((0.68, -2.35, 1.18), (-0.05, 0, 1.36), 36, 3.2, BAO_EYES))),
    # Her plan, and the hope on her face.
    shot(T_THEN - 0.08, T_DONT - 0.06,
         (T_THEN, ((-0.80, -1.55, 1.26), (-0.56, -0.3, 1.02), 46, 2.4, PIP_EYES)),
         (T_DONT, ((-0.78, -1.45, 1.28), (-0.56, -0.3, 1.04), 48, 2.4, PIP_EYES))),
    # "Don't." His eyes open and the camera snaps in on him.
    shot(T_DONT - 0.06, T_REWRITES - 0.08,
         (T_DONT, ((0.06, -2.4, 1.10), (0.38, -0.25, 1.0), 40, 2.6, BAO_EYES)),
         (T_DONT + 0.3, ((0.10, -2.1, 1.10), (0.38, -0.25, 1.02), 58, 2.6, BAO_EYES)),
         (T_REWRITES, ((0.12, -2.0, 1.11), (0.38, -0.25, 1.02), 60, 2.6, BAO_EYES))),
    # What a teammate's pull would print.
    shot(T_REWRITES - 0.08, T_LATE - 0.06, (T_REWRITES, INSERT), (T_LATE, INSERT_IN)),
    # "It's too late." Back to her eyes, whispering.
    shot(T_LATE - 0.06, T_JUN - 0.1,
         (T_LATE, ((-0.82, -1.36, 0.93), (-0.55, -0.30, 1.0), 54, 2.0, PIP_EYES)),
         (T_JUN, ((-0.80, -1.30, 0.94), (-0.55, -0.30, 1.0), 58, 2.0, PIP_EYES))),
    # The chat, one ping at a time.
    shot(T_JUN - 0.1, T_TELL - 0.06, (T_JUN, INSERT), (T_TELL, INSERT_IN)),
    # He sits up out of the water. Low and wide so it feels big.
    shot(T_TELL - 0.06, T_READ - 0.06,
         (T_TELL, ((0.30, -2.75, 0.80), (0.30, 0, 1.15), 30, 4.0, BAO_UP)),
         (T_NINE, ((0.45, -2.45, 0.86), (0.55, 0, 1.12), 32, 4.0, BAO_UP)),
         (T_READ, ((0.55, -2.30, 0.90), (0.60, 0, 1.12), 33, 4.0, BAO_UP))),
    # The checkable moment: the hash, lit one character at a time as she reads it.
    shot(T_READ - 0.06, T_EXACTLY - 0.06,
         (T_READ, ((-0.40, -0.75, 2.02), HASH_AT, 36, 5.6, HASH_AT)),
         (T_EXACTLY, ((-0.43, -0.55, 2.08), HASH_AT, 40, 5.6, HASH_AT))),
    # His command, same seven characters, typed under it.
    shot(T_EXACTLY - 0.06, T_THERE - 0.06, (T_EXACTLY, INSERT), (T_THERE, INSERT_IN)),
    # It lands. Both of them, and her collapse of relief.
    shot(T_THERE - 0.06, T_NEXT - 0.06,
         (T_THERE, ((0.0, -3.4, 1.20), (0.0, 0, 1.12), 34, 4.0, (0.0, -0.2, 1.0))),
         (T_NEXT, ((0.0, -3.0, 1.15), (0.0, 0, 1.10), 34, 4.0, (0.0, -0.2, 1.0)))),
    # The lesson, on the screen, and the lease refusing.
    shot(T_NEXT - 0.06, T_REFUSES + 1.0, (T_NEXT, INSERT), (T_REFUSES + 1.0, INSERT_IN)),
    # Bao, dry, steam thinning.
    shot(T_REFUSES + 1.0, T_WHY - 0.06,
         (T_REFUSES + 1.0, ((0.04, -2.05, 1.13), (0.35, -0.25, 0.98), 50, 2.6, BAO_EYES)),
         (T_WHY, ((0.08, -1.95, 1.12), (0.35, -0.25, 0.98), 54, 2.6, BAO_EYES))),
    # The sign. He reaches down and turns it to 0.
    shot(T_WHY - 0.06, T_HEH - 0.06,
         (T_WHY, ((0.05, -2.55, 1.45), (0.2, 0, 0.56), 44, 5.0, SIGN_AT)),
         (T_HEH, ((0.12, -2.25, 1.40), (0.25, 0, 0.53), 46, 5.0, SIGN_AT))),
    # The joke, on his face, in a bath that has gone cold.
    shot(T_HEH - 0.06, T_VOICE_END + 0.35,
         (T_HEH, ((0.05, -2.0, 1.12), (0.36, -0.25, 0.98), 52, 2.6, BAO_EYES)),
         (T_VOICE_END, ((0.08, -1.85, 1.12), (0.36, -0.25, 0.98), 58, 2.6, BAO_EYES))),
    # Out: the whole attic, the sign at 0.
    shot(T_VOICE_END + 0.35, END + 1, (T_VOICE_END + 0.35, WIDE)),
]


def camera(t):
    for start, end, keys in SHOTS:
        if start <= t < end:
            loc = Vector(track(t, [(k, p[0]) for k, p in keys]))
            at = Vector(track(t, [(k, p[1]) for k, p in keys]))
            lens = track(t, [(k, p[2]) for k, p in keys])
            stop = track(t, [(k, p[3]) for k, p in keys])
            focus = Vector(track(t, [(k, tuple(p[4])) for k, p in keys]))
            # A little handheld life, never enough to read as shake.
            loc += Vector((0.004 * math.sin(t * 0.9), 0, 0.003 * math.sin(t * 1.3 + 1)))
            return loc, at, lens, stop, focus
    raise ValueError(t)


cam = A.cam


def place(frame):
    t = frame / FPS
    scene.frame_set(frame)
    pose_pip(t, frame)
    pose_bao(t, frame)
    room(t)
    loc, at, lens, stop, focus = camera(t)
    if os.environ.get("COVER"):  # Pulled back so the screen, both of them and the sign fit the 1:1 crop.
        loc, at, lens, stop, focus = (Vector(v) if isinstance(v, tuple) else v for v in COVER_SHOT)
    cam.location = loc
    cam.rotation_euler = (at - loc).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    cam.data.dof.aperture_fstop = stop
    cam.data.dof.focus_distance = (focus - loc).length
    bpy.context.view_layer.update()


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    if os.environ.get("FRAMES"):
        frames = [int(v) for v in os.environ["FRAMES"].split(",")]
    else:
        frames = range(int(os.environ.get("FIRST", "0")), int(os.environ.get("LAST", str(int(END * FPS)))) + 1)
    for f in frames:
        place(f)
        scene.render.filepath = os.path.join(OUT, f"f{f:04d}.png")
        bpy.ops.render.render(write_still=True)
        print("RENDERED", f, flush=True)
