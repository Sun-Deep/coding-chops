"""VR92, UNION threw away two ice creams: Pip and Mochi on the boardwalk.

Timed to the take (`audio/edit-map.json`, `audio/captions/edit.json`):

- line 1: Mochi at the jar, suspicious; Pip by his cart, getting nervous;
- line 2: Pip turns and points at the seagull on the rail, which flaps;
- line 3: Mochi, sarcastic, then cross; Pip walks over to the crate;
- line 4: Pip reads the query, and on "stacks" the ten slips fly off the two
  spikes into one pile on the tray, Pip's five then Mochi's five;
- line 5: Mochi explains the bouncer;
- line 6: on "Wait" Pip gasps; the two vanilla slips rise out of the pile;
- line 7: the two chocolate slips join them, then Mochi's copies blow away
  over the rail on "kept one of each" and Pip runs after them;
- line 8: Pip, at the rail, protests;
- line 9: Pip walks back; on "UNION ALL" the two slips blow back onto the pile;
- line 10: Pip jumps;
- line 11: Mochi, smug, walks back to her cart; Pip's face falls on "two"
  (his face only: VR91 already ended on a slump).

Faces act through every line, speaking and listening (`cast/face.py`): each
character has an expression track and a gaze track, blended, with blinks.

Usage:
    FRAMES=0,300 /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P scripts/blender/union-all/film.py
"""
import json
import math
import os
import random
import sys

HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
os.environ.setdefault("TAA", "32")
os.environ.setdefault("RESOLUTION", "100")
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import bodega  # noqa: E402  (first: it puts the shared modules on the path)
import boardwalk  # noqa: E402
import face  # noqa: E402
import rigged  # noqa: E402
from boardwalk import CRATE, CRATE_H, GULL, JAR, RAIL_Y, TRAY  # noqa: E402
from kit import area  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
EP = os.path.join(ROOT, "curriculum/vertical/92-union-all")
AUDIO = os.path.join(EP, "audio")
OUT = os.environ.get("OUT", os.path.join(ROOT, "out/vr92/film"))
FPS = 30

scene, cam = bodega.scene_setup()
world = scene.world.node_tree.nodes["Background"]
world.inputs["Color"].default_value = (0.20, 0.20, 0.36, 1)
world.inputs["Strength"].default_value = 0.35
scene.render.fps = FPS
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 95
SET = boardwalk.build()

PIP_START = Vector((0.66, -0.08, 0.0))
PIP_MID = Vector((0.22, -0.16, 0.0))
PIP_RAIL = Vector((0.24, 0.92, 0.0))
MOCHI_HOME = Vector((-0.62, -0.12, 0.0))
MOCHI_CART_SPOT = Vector((-0.86, 0.06, 0.0))
pip = rigged.load("pip", PIP_START, math.radians(-30))
mochi = rigged.load("mochi", MOCHI_HOME, math.radians(30))
for c in (pip, mochi):
    rigged.pose(c, "idle", 0.5)
bpy.context.view_layer.update()
for c in (pip, mochi):
    face.rig(c)
area("rim mochi", (-2.0, 0.9, 1.3), (-0.62, -0.12, 0.5), 150, 0.9, (1.0, 0.75, 0.55))
area("rim pip", (1.7, 0.9, 1.3), (0.30, -0.12, 0.4), 150, 0.9, (1.0, 0.75, 0.55))
area("face key", (-0.2, -2.2, 1.3), (-0.2, -0.15, 0.45), 140, 1.8, (1.0, 0.93, 0.85))

# Round lights, so their reflection in the glossy eyes is a round catchlight
# rather than a square window.
for light in bpy.data.lights:
    if light.type == "AREA":
        light.shape = "DISK"

TAKE = json.load(open(os.path.join(AUDIO, "edit-map.json")))
WORDS = json.load(open(os.path.join(AUDIO, "captions", "edit.json")))
ENV = json.load(open(os.path.join(AUDIO, "envelope.json")))
assert len(TAKE) == 11, len(TAKE)
S = [None] + [r["startS"] for r in TAKE]
E = [None] + [r["endS"] for r in TAKE]
END = 77.0
FRAMES = int(END * FPS)


def ease(t, a, b):
    if b <= a:
        return 1.0 if t >= b else 0.0
    p = max(0.0, min(1.0, (t - a) / (b - a)))
    return p * p * (3 - 2 * p)


def W(text, after=0.0):
    want = "".join(c for c in text.lower() if c.isalnum())
    for w in WORDS:
        whole = "".join(c for c in w["text"].lower() if c.isalnum())
        if w["startMs"] / 1000 >= after - 0.05 and want == whole:
            return w["startMs"] / 1000
    raise KeyError(text)


# Beats, from the words --------------------------------------------------------------------
T_JAR = W("jar", S[1])
T_EIGHT = W("eight", S[1])
T_GULL = W("seagull", S[2])
T_SWOOP = W("swooped", S[2])
T_POLITE = W("polite", S[3])
T_CHANGE = W("change", S[3])
T_STOP = W("stop", S[3])
T_STACKS = W("stacks", S[4])
T_BOUNCER = W("bouncer", S[5])
T_THROWS = W("throws", S[5])
T_WAIT = W("wait", S[6])
T_VANILLA = W("vanilla", S[6])
T_TWO = W("two", S[6])
T_CHOC = W("chocolate", S[7])
T_TWINS = W("twins", S[7])
T_GONE = W("gone", S[7])
T_KIDS = W("kids", S[8])
T_ALL = W("all", S[9])
T_FASTER = W("faster", S[9])
T_SALES = W("sales", S[10])
T_DEAD = W("dead", S[10])
T_BACK = W("back", S[11])
T_REG = W("regular", S[11])
T_GETS2 = W("two", S[11])

WALK0, WALK1 = T_STOP + 0.9, T_STOP + 0.9 + 1.4          # Pip to the crate
STACK0 = T_STACKS - 0.1                                    # slips fly to the tray
BLOW0, BLOW1 = T_TWINS + 0.9, T_GONE + 0.5                 # Mochi's copies blow away
RUN0, RUN1 = BLOW0 + 0.3, BLOW0 + 1.7                      # Pip runs after them
BACKWALK0, BACKWALK1 = S[9] + 0.8, S[9] + 4.4              # Pip walks back
RETURN0, RETURN1 = T_ALL + 0.1, T_ALL + 1.6                # the copies blow back
JUMP = S[10] + 0.05
LEAVE0, LEAVE1 = T_REG - 0.6, T_REG - 0.6 + 2.2            # Mochi to her cart


# Moves -------------------------------------------------------------------------------------
PIP_MOVES = [
    (0.0, "idle", 0.3, False),
    (S[2] - 0.15, "talk", 0.2, False),
    (T_GULL - 0.35, "point", 0.0, False),
    (E[2] + 0.1, "idle", 0.5, False),
    (WALK0, "walk", 0.0, False),
    (WALK1, "idle", 0.2, False),
    (S[4] - 0.1, "talk", 0.6, False),
    (E[4] + 0.1, "idle", 0.1, False),
    (S[6] - 0.1, "talk", 1.2, False),
    (T_WAIT - 0.1, "idle", 0.8, False),
    (RUN0, "run", 0.0, False),
    (RUN1, "idle", 0.4, False),
    (S[8] - 0.12, "talk", 0.0, False),
    (BACKWALK0, "walk", 0.3, False),
    (BACKWALK1, "idle", 0.0, False),
    (JUMP, "jump", 0.0, True),
    (JUMP + 1.25, "celebrate", 0.6, False),
    (T_DEAD - 0.3, "talk", 0.4, False),
    (E[10] + 0.1, "idle", 0.6, False),
]
MOCHI_MOVES = [
    (0.0, "talk", 0.5, False),
    (T_JAR - 0.45, "point", 0.25, False),
    (E[1] + 0.1, "idle", 0.2, False),
    (S[3] - 0.1, "talk", 0.0, False),
    (T_STOP - 0.2, "point", 0.1, False),
    (E[3] + 0.1, "idle", 0.9, False),
    (S[5] - 0.1, "talk", 1.0, False),
    (E[5] + 0.1, "idle", 0.4, False),
    (S[7] - 0.1, "talk", 0.3, False),
    (E[7] + 0.1, "idle", 1.3, False),
    (S[9] - 0.1, "talk", 0.7, False),
    (E[9] + 0.1, "idle", 0.0, False),
    (S[11] - 0.1, "talk", 0.9, False),
    (LEAVE0, "walk", 0.0, False),
    (LEAVE1, "idle", 0.5, False),
]
BLEND = 0.28
LOOPS = {"idle", "walk", "run"}


def once(table, char):
    """Gestures play once: after a non-looping move runs out, settle into idle."""
    table = sorted(table, key=lambda r: r[0])
    out = []
    for i, (start, move, local0, hold) in enumerate(table):
        out.append((start, move, local0, hold))
        if move in LOOPS or hold:
            continue
        ends = start + max(0.4, rigged.length(char, move) - local0 - 0.35)
        nxt = table[i + 1][0] if i + 1 < len(table) else END + 1
        if ends < nxt - 0.2:
            out.append((ends, "idle", (i * 0.7) % 2.0, False))
    return out


PIP_MOVES = once(PIP_MOVES, pip)
MOCHI_MOVES = once(MOCHI_MOVES, mochi)


def act(char, table, t):
    k = 0
    for i, row in enumerate(table):
        if t >= row[0]:
            k = i
    start, move, local0, hold = table[k]
    cur_t = local0 + (t - start)
    if k > 0 and t < start + BLEND:
        p_start, p_move, p_local, p_hold = table[k - 1]
        mix = ease(t, start, start + BLEND)
        rigged.pose(char, p_move, p_local + (t - p_start), move, cur_t, mix, hold_a=p_hold, hold_b=hold)
    else:
        rigged.pose(char, move, cur_t, hold_a=hold)


# Faces -------------------------------------------------------------------------------------
PIP_FACE = [
    (0.0, "confident"), (T_JAR, "listening"), (T_EIGHT - 0.2, "nervous"),
    (S[2] - 0.1, "defensive"), (T_SWOOP, "nervous"),
    (T_POLITE, "dismayed"), (T_STOP, "nervous"),
    (S[4] - 0.1, "confident"), (E[4] + 0.2, "listening"),
    (T_BOUNCER, "defensive"), (T_THROWS + 0.4, "nervous"),
    (S[6] - 0.1, "defensive"), (T_WAIT - 0.15, "realising"), (T_TWO, "dismayed"),
    (T_CHOC + 0.3, "dismayed"), (BLOW0, "wounded"),
    (S[8] - 0.1, "wounded"), (E[8] + 0.4, "listening"),
    (T_ALL, "realising"), (RETURN1 - 0.2, "confident"),
    (JUMP, "triumphant"), (T_DEAD - 0.2, "smug"),
    (S[11] + 0.3, "listening"), (T_REG, "realising"), (T_GETS2, "dismayed"),
]
MOCHI_FACE = [
    (0.0, "suspicious"), (T_EIGHT - 0.3, "unimpressed"),
    (S[2] + 0.4, "unimpressed"), (T_SWOOP, "deadpan"),
    (S[3] - 0.1, "sarcastic"), (T_STOP - 0.1, "cross"), (E[3] - 0.6, "patient"),
    (S[4], "listening"), (T_STACKS + 0.3, "deadpan"),
    (S[5] - 0.1, "teaching"), (T_THROWS, "patient"),
    (S[6] + 0.4, "listening"), (T_TWO, "deadpan"),
    (S[7] - 0.1, "teaching"), (T_GONE - 0.15, "deadpan"),
    (S[8], "unimpressed"),
    (S[9] - 0.1, "patient"), (T_ALL - 0.2, "teaching"), (E[9], "listening"),
    (S[10] + 0.4, "unimpressed"),
    (S[11] - 0.1, "smug"), (LEAVE0, "smug"),
]
FACE_BLEND = 0.3


def face_at(track, t):
    k = 0
    for i, (start, _) in enumerate(track):
        if t >= start:
            k = i
    cur = face.preset(track[k][1])
    if k > 0 and t < track[k][0] + FACE_BLEND:
        prev = face.preset(track[k - 1][1])
        return face.blend(prev, cur, ease(t, track[k][0], track[k][0] + FACE_BLEND))
    return cur


def blink_times(seed, track):
    """Every 2.5 to 4.5 s, plus one on most expression changes, the way people
    blink when a thought changes."""
    rng = random.Random(seed)
    out, t = [], 0.9 + rng.random()
    while t < END:
        out.append(t)
        t += rng.uniform(2.5, 4.5)
    for start, _ in track[1:]:
        if rng.random() < 0.6:
            out.append(start + 0.02)
    return sorted(out)


PIP_BLINKS = blink_times(3, PIP_FACE)
MOCHI_BLINKS = blink_times(7, MOCHI_FACE)


def blink(t, times):
    for b in times:
        if b <= t < b + 0.16:
            return math.sin(math.pi * (t - b) / 0.16)
    return 0.0


def smooth_env(values):
    """Attack fast, release slower, ignore breath noise, so the mouth never flickers."""
    out, v = [], 0.0
    for x in values:
        x = 0.0 if x < 0.18 else min(1.0, (x - 0.18) / 0.7)
        v += (x - v) * (0.55 if x > v else 0.3)
        out.append(v)
    return out


ENV_S = {k: smooth_env(v) for k, v in ENV.items()}


def slow(values, f, n=10):
    lo = max(0, f - n)
    seg = values[lo: f + 1]
    return sum(seg) / max(1, len(seg))


# Where each looks ----------------------------------------------------------------------------
def gaze_target(who, t):
    other = mochi if who is pip else pip
    eyes = face.eye_point(other)
    jar = JAR + Vector((0, 0, 0.10))
    tray = TRAY + Vector((0, 0, 0.05))
    gull = GULL + Vector((0, 0, 0.12))
    hover = CRATE + Vector((0, -0.10, CRATE_H + 0.20))
    over_rail = Vector((0.1, RAIL_Y + 0.8, 1.2))
    if who is pip:
        rows = [
            (0.0, eyes), (T_JAR, jar), (T_JAR + 0.8, eyes),
            (T_GULL - 0.3, gull), (E[2] - 0.6, eyes),
            (T_CHANGE - 0.2, jar), (T_CHANGE + 0.6, eyes),
            (WALK0, tray), (WALK1, eyes),
            (T_STACKS, tray), (T_STACKS + 1.2, eyes),
            (T_WAIT, hover), (T_TWO + 0.4, eyes),
            (T_CHOC, hover), (BLOW0, over_rail), (RUN1 + 0.3, eyes),
            (T_ALL, over_rail), (RETURN0 + 0.6, tray), (RETURN1 + 0.2, eyes),
            (JUMP, cam.location), (T_DEAD, eyes),
        ]
    else:
        rows = [
            (0.0, eyes), (T_JAR - 0.2, jar), (T_JAR + 1.2, eyes),
            (T_GULL, gull), (T_GULL + 1.6, eyes),
            (T_CHANGE - 0.3, jar), (T_CHANGE + 0.5, eyes),
            (T_STACKS, tray), (T_STACKS + 1.4, eyes),
            (T_VANILLA, hover), (T_VANILLA + 1.0, eyes),
            (T_CHOC, hover), (T_TWINS + 0.4, eyes), (BLOW0 + 0.2, over_rail), (T_GONE + 0.3, eyes),
            (RETURN0 + 0.3, tray), (RETURN1, eyes),
            (LEAVE0, Vector((-0.98, 0.45, 0.55))),
        ]
    k = 0
    for i, (start, _) in enumerate(rows):
        if t >= start:
            k = i
    target = Vector(rows[k][1])
    if k > 0 and t < rows[k][0] + 0.18:
        target = Vector(rows[k - 1][1]).lerp(target, ease(t, rows[k][0], rows[k][0] + 0.18))
    # Small saccades, so a held look is not a stare.
    jitter = Vector((0.012 * math.sin(t * 1.7 + (0 if who is pip else 2)), 0, 0.008 * math.sin(t * 2.3)))
    return target + jitter


# Where each stands -----------------------------------------------------------------------------
def lerp(a, b, k):
    return a + (b - a) * k


def pip_place(t):
    yaw_home = math.radians(-30)
    yaw = yaw_home
    # He turns toward the gull to point at it.
    yaw += math.radians(95) * ease(t, T_GULL - 0.5, T_GULL) * (1 - ease(t, E[2] - 0.8, E[2] - 0.2))
    if t < WALK0:
        return PIP_START, yaw
    if t < WALK1:
        k = (t - WALK0) / (WALK1 - WALK0)
        walking = lerp(yaw_home, math.radians(-80), ease(t, WALK0, WALK0 + 0.3))
        return lerp(PIP_START, PIP_MID, k), lerp(walking, yaw_home, ease(t, WALK1 - 0.4, WALK1))
    if t < RUN0:
        return PIP_MID, yaw_home
    if t < RUN1:
        k = (t - RUN0) / (RUN1 - RUN0)
        k = 0.2 * ease(t, RUN0, RUN1) + 0.8 * k
        return lerp(PIP_MID, PIP_RAIL, k), lerp(yaw_home, math.radians(180), ease(t, RUN0, RUN0 + 0.3))
    if t < BACKWALK0:
        # At the rail he turns round to protest.
        return PIP_RAIL, lerp(math.radians(180), math.radians(-10), ease(t, RUN1 + 0.1, RUN1 + 0.8))
    if t < BACKWALK1:
        k = (t - BACKWALK0) / (BACKWALK1 - BACKWALK0)
        return lerp(PIP_RAIL, PIP_MID, k), math.radians(-10)
    return PIP_MID, lerp(math.radians(-10), yaw_home, ease(t, BACKWALK1, BACKWALK1 + 0.6))


def mochi_place(t):
    yaw = math.radians(30)
    yaw += math.radians(-28) * ease(t, T_JAR - 0.5, T_JAR) * (1 - ease(t, T_JAR + 1.2, T_JAR + 1.7))
    if t < LEAVE0:
        return MOCHI_HOME, yaw
    k = ease(t, LEAVE0, LEAVE1) * 0.3 + 0.7 * min(1.0, (t - LEAVE0) / (LEAVE1 - LEAVE0))
    # She heads for her cart, then squares up to it.
    turn = lerp(yaw, math.radians(-127), ease(t, LEAVE0, LEAVE0 + 0.5))
    turn = lerp(turn, math.radians(-165), ease(t, LEAVE1 - 0.3, LEAVE1 + 0.4))
    return lerp(MOCHI_HOME, MOCHI_CART_SPOT, k), turn


# The slips ------------------------------------------------------------------------------------
SLIPS = SET["pip_slips"] + SET["mochi_slips"]          # Pip's 5, then Mochi's 5: the UNION order
HOME = [(s.matrix_world.translation.copy(), s.rotation_euler.copy()) for s in SLIPS]
V_P, C_P, V_M, C_M = 0, 1, 5, 7                         # vanilla and chocolate, each cart
COPIES = (V_M, C_M)                                     # the second of each pair: UNION drops these
HOVER = {
    V_P: CRATE + Vector((-0.21, -0.14, CRATE_H + 0.22)),
    V_M: CRATE + Vector((-0.07, -0.14, CRATE_H + 0.22)),
    C_P: CRATE + Vector((0.07, -0.14, CRATE_H + 0.22)),
    C_M: CRATE + Vector((0.21, -0.14, CRATE_H + 0.22)),
}
RISE = {V_P: T_VANILLA - 0.1, V_M: T_VANILLA + 0.15, C_P: T_CHOC - 0.1, C_M: T_CHOC + 0.15}


def pile(i):
    rng = random.Random(i)
    return TRAY + Vector((rng.uniform(-0.012, 0.012), rng.uniform(-0.01, 0.01), 0.018 + 0.0035 * i)), Vector((0, 0, rng.uniform(-0.35, 0.35)))


def arc(a, b, k, lift):
    p = a.lerp(b, k)
    p.z += lift * math.sin(math.pi * k)
    return p


def blown(i, k):
    """Out over the rail and up, tumbling."""
    a = HOVER[i]
    b = Vector((a.x + (0.5 if i == V_M else 0.9), RAIL_Y + 1.8, 1.6))
    p = a.lerp(b, k * k * (3 - 2 * k))
    p.z += 0.25 * math.sin(math.pi * k)
    rot = Vector((k * 5.0, k * 2.5 * (1 if i == V_M else -1), k * 3.0))
    return p, rot


def place_slips(t):
    for i, s in enumerate(SLIPS):
        home, home_rot = HOME[i]
        dest, dest_rot = pile(i)
        flat = Vector((math.radians(90), 0, 0)) + dest_rot
        t0 = STACK0 + 0.11 * i
        k = ease(t, t0, t0 + 0.65)
        loc = arc(home, dest, k, 0.25)
        rot = Vector(home_rot).lerp(flat, k)
        scale = 1.0
        if i in HOVER:
            up = ease(t, RISE[i], RISE[i] + 0.6)
            loc = loc.lerp(HOVER[i], up)
            rot = rot.lerp(Vector((0, 0, 0)), up)
            scale = 1.0 + 0.5 * up
            if i in COPIES:
                b = max(0.0, min(1.0, (t - BLOW0) / (BLOW1 - BLOW0)))
                if t >= BLOW0:
                    loc, spin = blown(i, b)
                    rot = rot + spin
                if t >= RETURN0:
                    # UNION ALL: blown back in, landing on the pile.
                    r = ease(t, RETURN0, RETURN1)
                    far, far_rot = blown(i, 1.0)
                    loc = arc(far, dest, r, 0.3)
                    rot = Vector(far_rot).lerp(flat, r)
                    scale = lerp(1.5, 1.0, r)
            # The kept ones settle back on the pile once the copies are gone.
            back = ease(t, BLOW1 + 0.2, BLOW1 + 0.8) if i not in COPIES else 0.0
            if back:
                loc = loc.lerp(dest, back)
                rot = rot.lerp(flat, back)
                scale = lerp(scale, 1.0, back)
        s.location = loc
        s.rotation_euler = tuple(rot)
        s.scale = (scale,) * 3


def place_gull(t):
    g = SET["gull"]
    flap = ease(t, T_SWOOP - 0.2, T_SWOOP) * (1 - ease(t, T_SWOOP + 0.9, T_SWOOP + 1.2))
    for k, w in enumerate(g["wings"]):
        s = 1 if w.location.y > 0 else -1
        w.rotation_euler = (s * flap * (0.6 + 0.5 * math.sin(t * 26)), 0, 0)
    g["root"].location = GULL + Vector((0, 0, 0.05 * flap * (0.5 + 0.5 * math.sin(t * 13))))
    look = 0.5 * math.sin(t * 0.9) + 0.6 * ease(t, T_GULL - 0.3, T_GULL + 0.2) * (1 - ease(t, E[3] - 1, E[3]))
    g["root"].rotation_euler = (0, 0, math.radians(-35) + look)


# Cameras -----------------------------------------------------------------------------------------
# (loc, at, lens, f-stop, focus, shift_y). Positive shift_y moves the picture down.
def V(*a):
    return tuple(a)


WIDE = (V(-0.12, -2.75, 0.95), V(-0.12, 0.3, 0.42), 28, 6.3, V(-0.12, -0.12, 0.45), 0.07)
WIDE_IN = (V(-0.12, -2.55, 0.92), V(-0.12, 0.3, 0.42), 28, 6.3, V(-0.12, -0.12, 0.45), 0.07)
HIGH = (V(-0.05, -2.3, 1.45), V(-0.05, 0.6, 0.40), 28, 6.3, V(-0.1, 0.2, 0.4), 0.07)
HIGH_IN = (V(-0.05, -2.15, 1.40), V(-0.05, 0.6, 0.40), 28, 6.3, V(-0.1, 0.2, 0.4), 0.07)


def med(at, z=0.46, dist=1.05, side=0.10, lens=40):
    at = Vector(at)
    loc = (at.x + side, at.y - dist, z + 0.02)
    tgt = (at.x, at.y, z - 0.06)
    return (loc, tgt, lens, 4.5, (at.x, at.y - 0.12, z), 0.06)


def pushed(shot, k=0.08):
    loc, at, lens, stop, focus, shift = shot
    d = (Vector(at) - Vector(loc)) * k
    return (tuple(Vector(loc) + d), at, lens, stop, focus, shift)


PIP_START_MED = med(PIP_START + Vector((0, 0, 0)), side=-0.12)
PIP_MED = med(PIP_MID, side=-0.10)
PIP_CU = med(PIP_MID, z=0.48, dist=0.78, side=-0.08, lens=50)[:5] + (0.16,)
PIP_RAIL_MED = med(PIP_RAIL, z=0.48, dist=1.05, side=-0.05, lens=45)
MOCHI_MED = med(MOCHI_HOME, z=0.50, side=0.14)
GULL_CU = (V(0.80, 0.35, 0.95), V(GULL.x, GULL.y, GULL.z + 0.10), 55, 4.0, V(GULL.x, GULL.y, GULL.z + 0.1), 0.0)
TRAY_CU = (V(CRATE.x + 0.0, CRATE.y - 1.05, CRATE_H + 0.42), V(CRATE.x, CRATE.y - 0.12, CRATE_H + 0.12), 30, 7.0,
           V(CRATE.x, CRATE.y - 0.14, CRATE_H + 0.2), 0.07)
END_TWO = (V(-0.20, -2.1, 0.80), V(-0.20, 0.2, 0.42), 30, 6.3, V(-0.2, -0.1, 0.45), 0.07)


def c(k):
    return S[k] - 0.12


SHOTS = [
    (0.0, c(2), WIDE, WIDE_IN),
    (c(2), T_GULL - 0.1, PIP_START_MED, pushed(PIP_START_MED)),
    (T_GULL - 0.1, T_GULL + 1.5, GULL_CU, pushed(GULL_CU, 0.1)),
    (T_GULL + 1.5, c(3), PIP_START_MED, pushed(PIP_START_MED)),
    (c(3), T_STOP - 0.1, MOCHI_MED, pushed(MOCHI_MED)),
    (T_STOP - 0.1, c(4), WIDE, WIDE_IN),
    (c(4), T_STACKS - 0.35, PIP_MED, pushed(PIP_MED)),
    (T_STACKS - 0.35, c(5), HIGH, HIGH_IN),
    (c(5), c(6), MOCHI_MED, pushed(MOCHI_MED, 0.12)),
    (c(6), T_WAIT - 0.1, PIP_MED, pushed(PIP_MED)),
    (T_WAIT - 0.1, T_VANILLA - 0.3, PIP_CU, pushed(PIP_CU, 0.06)),
    (T_VANILLA - 0.3, W("you", T_CHOC) - 0.1, TRAY_CU, pushed(TRAY_CU, 0.1)),
    (W("you", T_CHOC) - 0.1, T_TWINS - 0.3, MOCHI_MED, pushed(MOCHI_MED)),
    (T_TWINS - 0.3, BLOW0 - 0.05, TRAY_CU, pushed(TRAY_CU, 0.08)),
    (BLOW0 - 0.05, c(8), HIGH, HIGH_IN),
    (c(8), c(9), PIP_RAIL_MED, pushed(PIP_RAIL_MED, 0.1)),
    (c(9), T_ALL - 0.45, MOCHI_MED, pushed(MOCHI_MED)),
    (T_ALL - 0.45, RETURN1 + 0.5, HIGH, HIGH_IN),
    (RETURN1 + 0.5, c(10), PIP_MED, pushed(PIP_MED)),
    (c(10), T_DEAD - 0.4, WIDE, WIDE_IN),
    (T_DEAD - 0.4, c(11), PIP_MED, pushed(PIP_MED)),
    (c(11), LEAVE0, MOCHI_MED, pushed(MOCHI_MED)),
    (LEAVE0, END + 1, END_TWO, pushed(END_TWO, 0.05)),
]


def camera(t):
    for start, end, a, b in SHOTS:
        if start <= t < end:
            k = ease(t, start, end) * 0.4 + 0.6 * (t - start) / (end - start)
            return tuple(
                tuple(x + (y - x) * k for x, y in zip(va, vb)) if isinstance(va, tuple) else va + (vb - va) * k
                for va, vb in zip(a, b)
            )
    raise ValueError(t)


def place(frame):
    t = frame / FPS
    scene.frame_set(frame)
    loc, yaw = pip_place(t)
    rigged.place(pip, loc, yaw)
    loc, yaw = mochi_place(t)
    rigged.place(mochi, loc, yaw)
    act(pip, PIP_MOVES, t)
    act(mochi, MOCHI_MOVES, t)
    f = min(frame, len(ENV_S["pip"]) - 1)
    for who, key, ph in ((pip, "pip", 0.0), (mochi, "mochi", 1.7)):
        v = slow(ENV_S[key], f)
        # Listening gets a slow head tilt; talking nods with the voice.
        rigged.layer(who, nod=0.10 * v * math.sin(t * 5.2 + ph) + 0.025 * math.sin(t * 1.3 + ph),
                     turn=0.06 * v * math.sin(t * 2.1 + ph) + 0.04 * (1 - v) * math.sin(t * 0.6 + ph),
                     sway=0.025 * math.sin(t * 0.9 + ph))
    place_slips(t)
    place_gull(t)
    lc, at, lens, stop, focus, shift = camera(t)
    bodega.aim(cam, lc, at, lens, stop, focus)
    cam.data.shift_y = shift
    bpy.context.view_layer.update()
    for who, key, track, times in ((pip, "pip", PIP_FACE, PIP_BLINKS), (mochi, "mochi", MOCHI_FACE, MOCHI_BLINKS)):
        p = face_at(track, t)
        face.express(who, p, blink=blink(t, times))
        rigged.speak(who, max(ENV_S[key][f], p["jaw"]))
        face.look(who, gaze_target(who, t))
    bpy.context.view_layer.update()


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print("END", END, "FRAMES", FRAMES, "STACK", round(STACK0, 2), "BLOW", round(BLOW0, 2), "RETURN", round(RETURN0, 2), flush=True)
    if os.environ.get("FRAMES"):
        frames = [int(v) for v in os.environ["FRAMES"].split(",") if v]
    else:
        frames = range(int(os.environ.get("FIRST", "0")), int(os.environ.get("LAST", str(FRAMES - 1))) + 1)
    for f in frames:
        place(f)
        scene.render.filepath = os.path.join(OUT, f"f{f:04d}.jpg")
        bpy.ops.render.render(write_still=True)
        print("FRAME", f, flush=True)
