"""VR91, two equals signs gave away a keyboard: Pip and Mochi on the shop floor.

Pip (the ginger bear cub, eager) and Mochi (the silver bunny, dry) are rigged
by Mixamo and moved with its motion library (`cast/rigged.py`). The action,
timed to the take (`audio/edit-map.json`, `audio/captions/edit.json`):

- line 1: Pip celebrates his one-line speed-up by the laptop;
- line 2: Mochi points at the receipt printer as it prints PAYMENT SKIPPED;
- lines 3 to 6: they argue at the table while the card above explains;
- line 7: the keyboard rides the conveyor out of the door and Pip runs after it;
- line 8: Pip trudges back while Mochi explains three equals signs;
- line 9: Pip jumps for joy at the fix;
- lines 11 and 12: Pip looks at the door; at the last word he slumps.

Usage:
    FRAMES=0,300 /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P scripts/blender/double-equals/film.py
"""
import json
import math
import os
import sys

HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
os.environ.setdefault("TAA", "32")
os.environ.setdefault("RESOLUTION", "100")
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import bodega  # noqa: E402
import floor  # noqa: E402
import rigged  # noqa: E402
from floor import BELT_Y, DOOR_X, KEYBOARD_START, PRINTER  # noqa: E402
from kit import area  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
EP = os.path.join(ROOT, "curriculum/vertical/91-double-equals")
AUDIO = os.path.join(EP, "audio")
OUT = os.environ.get("OUT", os.path.join(ROOT, "out/vr91/film"))
FPS = 30

scene, cam = bodega.scene_setup()
scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.35
scene.render.fps = FPS
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 95
SET = floor.build()
PIP_HOME = Vector((-0.30, -0.12, 0.0))
MOCHI_HOME = Vector((-0.98, -0.16, 0.0))
pip = rigged.load("pip", PIP_HOME, math.radians(-35))
mochi = rigged.load("mochi", MOCHI_HOME, math.radians(35))
area("rim mochi", (-2.0, 0.7, 1.4), (-0.98, -0.16, 0.5), 170, 0.9, (0.6, 0.85, 1.0))
area("rim pip", (0.9, 0.7, 1.3), (-0.30, -0.12, 0.4), 170, 0.9, (1.0, 0.75, 0.55))
area("face key", (-0.4, -2.2, 1.3), (-0.55, -0.15, 0.45), 140, 1.8, (1.0, 0.93, 0.85))

TAKE = json.load(open(os.path.join(AUDIO, "edit-map.json")))
WORDS = json.load(open(os.path.join(AUDIO, "captions", "edit.json")))
ENV = json.load(open(os.path.join(AUDIO, "envelope.json")))
assert len(TAKE) == 12, len(TAKE)
S = [None] + [r["startS"] for r in TAKE]
E = [None] + [r["endS"] for r in TAKE]
END = E[12] + 1.4
FRAMES = int(END * FPS)


def ease(t, a, b):
    p = max(0.0, min(1.0, (t - a) / (b - a)))
    return p * p * (3 - 2 * p)


def W(text, after=0.0):
    want = "".join(c for c in text.lower() if c.isalnum())
    for w in WORDS:
        whole = "".join(c for c in w["text"].lower() if c.isalnum())
        if w["startMs"] / 1000 >= after - 0.05 and want == whole:
            return w["startMs"] / 1000
    raise KeyError(text)


# Beats -----------------------------------------------------------------------------------
T_KEYBOARD = W("keyboard", S[2])
PRINT_AT = T_KEYBOARD - 0.9
T_FREE = W("free", S[7])
RUN0, RUN1 = S[7] + 0.15, S[7] + 2.35          # Pip chases the box
BOX0, BOX1 = S[7] - 0.4, S[7] + 2.6            # the box rides the belt out
BACK0, BACK1 = S[8] + 1.2, S[8] + 6.4          # Pip walks back
RUN_X = 1.95
T_SAFE = W("safe", S[9])
T_LINE = W("line", S[1])
T_MORE = W("more", S[9])


def segments(rows):
    """[(start, move, local_start, hold)] sorted; local time runs from local_start."""
    return sorted(rows, key=lambda r: r[0])


PIP_MOVES = segments([
    (0.0, "celebrate", 0.0, False),
    (S[1] + 2.2, "talk", 0.0, False),
    (E[1] - 0.1, "idle", 0.0, False),
    (S[3] - 0.1, "talk", 0.3, False),
    (E[3] + 0.1, "idle", 0.5, False),
    (S[5] - 0.1, "talk", 1.0, False),
    (E[5] + 0.1, "idle", 1.0, False),
    (RUN0, "run", 0.0, False),
    (RUN1, "defeated", 0.4, False),
    (BACK0, "walk", 0.0, False),
    (BACK1, "idle", 0.2, False),
    (S[9] - 0.1, "talk", 0.0, False),
    (S[9] + 0.25, "jump", 0.0, True),
    (E[9] + 0.9, "idle", 0.4, False),
    (S[11] - 0.1, "talk", 0.6, False),
    (E[11] + 0.1, "idle", 0.0, False),
    (E[12] + 0.05, "defeated", 0.0, True),
])
MOCHI_MOVES = segments([
    (0.0, "idle", 0.0, False),
    (S[2] - 0.1, "point", 0.2, True),
    (E[2] + 0.1, "idle", 0.3, False),
    (S[4] - 0.1, "talk", 0.0, False),
    (E[4] + 0.1, "idle", 0.0, False),
    (S[6] - 0.1, "talk", 0.8, False),
    (E[6] + 0.1, "idle", 0.6, False),
    (S[8] - 0.1, "talk", 0.2, False),
    (E[8] + 0.1, "idle", 0.1, False),
    (S[10] - 0.1, "point", 0.0, True),
    (E[10] + 0.1, "idle", 0.5, False),
    (S[12] - 0.1, "talk", 1.4, False),
    (E[12] + 0.1, "idle", 0.9, False),
])
BLEND = 0.28
LOOPS = {"idle", "walk", "run"}


def once(table, char):
    """Gestures play once: after a non-looping move runs out, settle into idle."""
    out = []
    for i, (start, move, local0, hold) in enumerate(table):
        out.append((start, move, local0, hold))
        if move in LOOPS or hold:
            continue
        ends = start + max(0.4, rigged.length(char, move) - local0 - 0.35)
        nxt = table[i + 1][0] if i + 1 < len(table) else END + 1
        if ends < nxt:
            out.append((ends, "idle", (i * 0.7) % 2.0, False))
    return out


PIP_MOVES = once(PIP_MOVES, pip)
MOCHI_MOVES = once(MOCHI_MOVES, mochi)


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
    seg = values[lo : f + 1]
    return sum(seg) / max(1, len(seg))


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


def pip_place(t):
    yaw_home = math.radians(-35)
    if t < RUN0:
        return PIP_HOME, yaw_home
    if t < RUN1:
        k = ease(t, RUN0, RUN1)
        x = PIP_HOME.x + (RUN_X - PIP_HOME.x) * (0.15 * k + 0.85 * ((t - RUN0) / (RUN1 - RUN0)))
        yaw = yaw_home + (math.radians(90) - yaw_home) * ease(t, RUN0, RUN0 + 0.3)
        return Vector((x, PIP_HOME.y, 0)), yaw
    if t < BACK0:
        return Vector((RUN_X, PIP_HOME.y, 0)), math.radians(90) + (math.radians(20) - math.radians(90)) * ease(t, RUN1, RUN1 + 0.6)
    if t < BACK1:
        k = (t - BACK0) / (BACK1 - BACK0)
        x = RUN_X + (PIP_HOME.x - RUN_X) * k
        yaw = math.radians(20) + (math.radians(-90) - math.radians(20)) * ease(t, BACK0, BACK0 + 0.4)
        return Vector((x, PIP_HOME.y, 0)), yaw
    # Back home; at line 11 he turns to look toward the door.
    yaw = math.radians(-90) + (yaw_home - math.radians(-90)) * ease(t, BACK1, BACK1 + 0.5)
    yaw = yaw + (math.radians(55) - yaw) * ease(t, S[11] - 0.3, S[11] + 0.3) * (1 - ease(t, E[11] + 0.2, E[11] + 0.6))
    return PIP_HOME, yaw


def mochi_place(t):
    yaw = math.radians(35)
    # Mochi turns toward the printer to point at it, and toward the door during the chase.
    yaw += math.radians(-25) * ease(t, S[2] - 0.2, S[2] + 0.3) * (1 - ease(t, E[2], E[2] + 0.4))
    yaw += math.radians(-55) * ease(t, RUN0, RUN0 + 0.6) * (1 - ease(t, BACK1 - 0.6, BACK1))
    return MOCHI_HOME, yaw


def blinks(seed, gap):
    out, t = [], 1.2 + seed
    while t < END:
        out.append(t)
        t += gap + 0.8 * math.sin(t * 2.7 + seed)
    return out


PIP_BLINKS, MOCHI_BLINKS = blinks(0.3, 3.1), blinks(1.1, 3.8)


def blink(t, times):
    for b in times:
        if b <= t < b + 0.14:
            return math.sin(math.pi * (t - b) / 0.14)
    return 0.0


def place_props(t):
    SET["paper"].scale = (1, 1, max(0.001, ease(t, PRINT_AT, PRINT_AT + 1.3)))
    k = (t - BOX0) / (BOX1 - BOX0)
    k = max(0.0, min(1.0, k))
    x = KEYBOARD_START.x + (DOOR_X + 0.4 - KEYBOARD_START.x) * (k * k * 0.25 + 0.75 * k)
    SET["keyboard"].location = (x, BELT_Y, KEYBOARD_START.z)
    gone = t > BOX1
    SET["keyboard"].hide_render = gone
    for child in SET["keyboard"].children:
        child.hide_render = gone
    # The belt moves while the box rides it.
    run = max(0.0, min(t, BOX1) - BOX0) * 0.9
    for i, c in enumerate(SET["chevrons"]):
        c.location.x = floor.BELT_X0 + ((i * 0.25 + run) % (floor.BELT_X1 - floor.BELT_X0))
    tap = max(ease(t, T_LINE - 0.6, T_LINE) * (1 - ease(t, T_LINE + 0.4, T_LINE + 1.0)),
              ease(t, T_MORE - 0.3, T_MORE) * (1 - ease(t, T_MORE + 0.6, T_MORE + 1.2)))
    SET["screen"].inputs["Strength"].default_value = 1.2 + 1.4 * tap


# Cameras -----------------------------------------------------------------------------------
# (loc, at, lens, f-stop, focus, shift_y). Positive shift_y moves the picture down.
WIDE = ((-0.62, -1.95, 0.50), (-0.62, -0.10, 0.42), 30, 6.3, (-0.62, -0.15, 0.4), 0.07)
WIDE_IN = ((-0.62, -1.80, 0.49), (-0.62, -0.10, 0.42), 30, 6.3, (-0.62, -0.15, 0.4), 0.07)
PRINT_CU = ((PRINTER.x + 0.05, -0.55, 0.56), tuple(PRINTER + Vector((0, -0.02, 0.17))), 45, 6.3, tuple(PRINTER + Vector((0, -0.02, 0.17))), 0.06)
PRINT_IN = ((PRINTER.x + 0.04, -0.45, 0.55), tuple(PRINTER + Vector((0, -0.02, 0.17))), 45, 6.3, tuple(PRINTER + Vector((0, -0.02, 0.17))), 0.06)
PIP_MED = ((-0.12, -1.25, 0.42), (-0.30, -0.12, 0.36), 38, 4.5, (-0.30, -0.25, 0.45), 0.06)
PIP_IN = ((-0.14, -1.12, 0.42), (-0.30, -0.12, 0.36), 38, 4.5, (-0.30, -0.25, 0.45), 0.06)
MOCHI_MED = ((-1.16, -1.35, 0.52), (-0.98, -0.16, 0.46), 38, 4.5, (-0.98, -0.30, 0.55), 0.06)
MOCHI_IN = ((-1.14, -1.22, 0.52), (-0.98, -0.16, 0.46), 38, 4.5, (-0.98, -0.30, 0.55), 0.06)
DOOR = ((1.45, -1.70, 0.50), (2.25, 0.1, 0.42), 30, 7.0, (2.0, -0.1, 0.4), 0.06)


def track_cam(t):
    """Follows Pip along the floor during the chase and the walk back."""
    x = pip_place(t)[0].x
    return ((x - 0.10, -1.75, 0.50), (x + 0.25, 0.05, 0.38), 30, 6.3, (x, -0.1, 0.4), 0.06)


def cut(k):
    return S[k] - 0.12


SHOTS = [
    (0.0, PRINT_AT - 0.1, WIDE, WIDE_IN),
    (PRINT_AT - 0.1, cut(3), PRINT_CU, PRINT_IN),
    (cut(3), cut(4), PIP_MED, PIP_IN),
    (cut(4), cut(5), MOCHI_MED, MOCHI_IN),
    (cut(5), cut(6), PIP_MED, PIP_IN),
    (cut(6), cut(7), WIDE, WIDE_IN),
    (cut(7), RUN1 + 0.3, "track", None),
    (RUN1 + 0.3, BACK0 + 0.2, DOOR, DOOR),
    (BACK0 + 0.2, BACK1 + 0.3, "track", None),
    (BACK1 + 0.3, cut(10), WIDE, WIDE_IN),
    (cut(10), cut(11), MOCHI_MED, MOCHI_IN),
    (cut(11), cut(12), PIP_MED, PIP_IN),
    (cut(12), E[12] + 0.05, MOCHI_MED, MOCHI_IN),
    (E[12] + 0.05, END + 1, PIP_MED, PIP_IN),
]


def camera(t):
    for start, end, a, b in SHOTS:
        if start <= t < end:
            if a == "track":
                return track_cam(t)
            k = ease(t, start, end)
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
    f = min(frame, len(ENV_S["bean"]) - 1)
    rigged.speak(pip, ENV_S["bean"][f], blink(t, PIP_BLINKS))
    rigged.speak(mochi, ENV_S["moose"][f], blink(t, MOCHI_BLINKS))
    # Living motion: the speaker nods with the voice, everyone sways a little.
    for who, key, ph in ((pip, "bean", 0.0), (mochi, "moose", 1.7)):
        v = slow(ENV_S[key], f)
        rigged.layer(who, nod=0.10 * v * math.sin(t * 5.2 + ph) + 0.025 * math.sin(t * 1.3 + ph),
                     turn=0.06 * v * math.sin(t * 2.1 + ph), sway=0.025 * math.sin(t * 0.9 + ph))
    place_props(t)
    lc, at, lens, stop, focus, shift = camera(t)
    bodega.aim(cam, lc, at, lens, stop, focus)
    cam.data.shift_y = shift
    bpy.context.view_layer.update()


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print("END", END, "FRAMES", FRAMES, "PRINT_AT", round(PRINT_AT, 2), "RUN", round(RUN0, 2), round(RUN1, 2), flush=True)
    if os.environ.get("FRAMES"):
        frames = [int(v) for v in os.environ["FRAMES"].split(",") if v]
    else:
        frames = range(int(os.environ.get("FIRST", "0")), int(os.environ.get("LAST", str(FRAMES - 1))) + 1)
    for f in frames:
        place(f)
        scene.render.filepath = os.path.join(OUT, f"f{f:04d}.jpg")
        bpy.ops.render.render(write_still=True)
        print("FRAME", f, flush=True)
