"""VR93, Forty-Five Minutes: the Knight Capital film, every shot.

Timed to the edit (`curriculum/vertical/93-knight-capital/audio/edit-map.json`,
`captions/edit.json`), which reorders the take so the backstory plays as
flashbacks cut into the crisis. storyboard.md has the shot list, the
emotional journeys and the hands.

The picture renders at 1080 x 1120 and fills the reel's cinema frame from
y 400. The cost beat and the end card are black here: Remotion draws them.

Usage:
    FRAMES=0,75,149 /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P scripts/blender/knight-capital/film.py
"""
import json
import math
import os
import shutil
import sys

HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
os.environ.setdefault("TAA", "32")
os.environ.setdefault("RESOLUTION", "100")
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import bodega  # noqa: E402  (first: it puts the shared modules on the path)
import crowd  # noqa: E402
import face  # noqa: E402
import look  # noqa: E402
import rigged  # noqa: E402
import servers  # noqa: E402
import street  # noqa: E402
import trading  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
AUDIO = os.path.join(ROOT, "curriculum/vertical/93-knight-capital/audio")
OUT = os.environ.get("OUT", os.path.join(ROOT, "out/vr93/film"))
FPS = 30

scene, cam = bodega.scene_setup()
scene.render.resolution_x, scene.render.resolution_y = 1080, 1120
scene.render.fps = FPS
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 95
look.engine(scene)
GRADE = look.compositor(scene)
cam.data.clip_end = 3000.0
import time  # noqa: E402
_T0 = time.time()
SET = trading.build()
print("SETUP trading", round(time.time() - _T0, 1), flush=True)
SR = servers.build()
print("SETUP servers", round(time.time() - _T0, 1), flush=True)
ST = street.build()
print("SETUP street", round(time.time() - _T0, 1), flush=True)
FLOOR_SUN = bpy.data.objects["sun"]

pip = rigged.load("pip", trading.PIP_SPOT, 0.0)
mochi = rigged.load("mochi", trading.MOCHI_SPOT, math.radians(-10))
for c in (pip, mochi):
    rigged.pose(c, "idle", 0.5)
bpy.context.view_layer.update()
for c in (pip, mochi):
    face.rig(c)
# The other traders: still copies of the cast, posed once, eyes on their screens.
bpy.context.view_layer.update()
for c in (pip, mochi):
    face.express(c, face.preset("doubt"))
    face.look(c, face.eye_point(c) + Vector((0.0, -0.45, -0.25)))
bpy.context.view_layer.update()
PEOPLE = crowd.build(pip, mochi, SET["rows"])
PASSERS = street.populate(crowd.KITS)
print("SETUP cast and crowd", round(time.time() - _T0, 1), flush=True)
for light in bpy.data.lights:
    if light.type == "AREA" and not light.name.startswith("monitor glow"):
        light.shape = "DISK"

MAP = json.load(open(os.path.join(AUDIO, "edit-map.json")))
WORDS = json.load(open(os.path.join(AUDIO, "captions", "edit.json")))
ENV = json.load(open(os.path.join(AUDIO, "envelope.json")))
S = {r["stem"]: r["startS"] for r in MAP}
E = {r["stem"]: r["endS"] for r in MAP}
END = E[21] + 5.0
FRAMES = int(math.ceil(END * FPS))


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
    f = int(t * FPS)
    vals = ENV_S.get(key)
    if not vals:
        return 0.0
    f = max(0, min(f, len(vals) - 1))
    if not avg:
        return vals[f]
    seg = vals[max(0, f - avg): f + 1]
    return sum(seg) / len(seg)


# Beats from the words --------------------------------------------------------------------
T_PIP2 = W("pip", S[2])                 # Mochi turns to Pip
T_NINE = W("nine", S[4])                # "...for nine years": into the server room
T_KNIGHT = W("knight", S[4])
T_STOPPED03 = W("stopped", S[5])
T_DELETED03 = W("deleted", S[5])
T_WAITING = W("waiting", S[5])
T_THINK = W("think", S[7])
T_MOVED = W("moved", S[8])
T_TESTED = W("tested", S[8])
T_REUSED = W("reused", S[9])
T_WROTE = W("wrote", S[9])
T_EIGHTSRV = W("eight", S[11])
T_SEVEN11 = W("seven", S[11])
T_EIGHTH11 = W("eighth", S[11])
T_NINETY7 = W("ninety-seven", S[12])
T_ACTED = W("acted", S[12])
T_YES13 = W("yes", S[13])
T_SEVEN13 = W("seven", S[13])
T_EIGHTH13 = W("eighth", S[13])
T_FIRING = W("firing", S[13])
T_TOOK = W("took", S[16])
T_STILL = W("still", S[16])
T_ALL16 = W("all", S[16] + 3)
T_WHAT17 = W("what", S[17])
T_DELETED21 = W("deleted", S[21])
BELL = E[12] + 0.35


# Who stands where ------------------------------------------------------------------------
PIP_DESK, MOCHI_DESK = trading.PIP_SPOT, trading.MOCHI_SPOT
AISLE_Y = servers.RACK_Y - servers.RACK_D / 2 - 0.42


def rack_x(i):
    return servers.RACK_X[i]


# The deploy walk: Pip enters at rack 4 and walks to rack 7.
WALK0, WALK1 = S[10] - 1.2, S[10] + 3.6


def pip_where(t):
    """(location, yaw, move, local time) for Pip."""
    if S[10] - 1.6 <= t < E[11] + 0.05:
        if t < WALK1:
            x = rack_x(3) - 0.3 + (rack_x(6) - rack_x(3) + 0.3) * lin(t, WALK0, WALK1)
            return Vector((x, AISLE_Y, 0)), math.radians(90), "walk", t - WALK0
        yaw = math.radians(90) + (math.radians(-15) - math.radians(90)) * ease(t, WALK1, WALK1 + 0.6)
        return Vector((rack_x(6), AISLE_Y, 0)), yaw, "idle", t
    yaw = math.radians(4)
    # Toward Mochi when they talk.
    toward = ease(t, S[6] + 0.3, S[6] + 0.9) * (1 - ease(t, T_THINK - 0.2, T_THINK + 0.4))
    toward = max(toward, ease(t, S[15] - 0.4, S[15]) * (1 - ease(t, E[15] + 0.3, E[15] + 0.8)))
    toward = max(toward, ease(t, S[17], S[17] + 0.5) * (1 - ease(t, E[17] + 0.5, E[17] + 1.2)))
    toward = max(toward, ease(t, S[20], S[20] + 0.6))
    yaw += math.radians(36) * toward
    return PIP_DESK, yaw, "idle", t


def mochi_where(t):
    yaw = math.radians(-12)
    toward = ease(t, T_PIP2 - 0.2, T_PIP2 + 0.3) * (1 - ease(t, T_PIP2 + 1.6, T_PIP2 + 2.2))
    toward = max(toward, ease(t, S[6] - 0.4, S[6]) * (1 - ease(t, E[7] + 0.2, E[7] + 0.8)))
    toward = max(toward, ease(t, E[8], E[8] + 0.4) * (1 - ease(t, S[9], S[9] + 0.5)))
    toward = max(toward, ease(t, S[14], S[14] + 0.4) * (1 - ease(t, E[15], E[15] + 0.5)))
    toward = max(toward, ease(t, S[17] - 0.3, S[17]) * (1 - ease(t, E[18], E[18] + 0.5)))
    toward = max(toward, ease(t, S[19], S[19] + 0.6))
    yaw += math.radians(-40) * toward
    return MOCHI_DESK, yaw


# Faces: each from the beat it plays in (storyboard, emotional journeys) ------------------
def track(rows, t, blend=0.35):
    k = 0
    for i, (start, _) in enumerate(rows):
        if t >= start:
            k = i
    cur = face.preset(rows[k][1])
    if k > 0 and t < rows[k][0] + blend:
        return face.blend(face.preset(rows[k - 1][1]), cur, ease(t, rows[k][0], rows[k][0] + blend))
    return cur


PIP_FACE = [
    (0.0, "panic"), (S[3] - 0.15, "forced"), (E[3] + 0.3, "panic"),
    (S[6], "listening"), (S[7], "doubt"), (T_THINK - 0.1, "doubt"),
    (S[10] - 1.6, "proud"), (E[11] + 0.1, "doubt"),
    (E[12], "nervous"), (BELL + 0.3, "alarm"), (T_FIRING, "panic"),
    (S[14], "panic"), (S[15], "panic"), (E[15] + 0.2, "doubt"),
    (S[17], "alarm"), (T_WHAT17, "realising"), (E[17] + 0.6, "numb"),
    (S[19] - 0.3, "numb"),
]
MOCHI_FACE = [
    (0.0, "alarm"), (E[2] + 0.2, "alarm"),
    (S[6] - 0.3, "investigating"), (E[7] + 0.2, "doubt"),
    (E[8], "frustrated"), (S[9], "frustrated"),
    (S[12], "neutral"), (BELL + 0.3, "alarm"),
    (S[14] - 0.1, "frustrated"), (S[15], "frustrated"), (E[15] + 0.1, "doubt"),
    (S[17] - 0.1, "alarm"), (E[17] + 0.4, "disbelief"),
    (S[19] - 0.3, "disbelief"), (S[20] - 0.1, "numb"),
]


def blink_at(t, seed):
    period = 3.1 + seed
    ph = (t + seed * 1.7) % period
    return math.sin(math.pi * ph / 0.15) if ph < 0.15 else 0.0


# Gestures: the hands move when someone speaks -------------------------------------------
def gesture(key, t, calm=1.0):
    v = env(key, t, avg=8)
    if v < 0.05:
        return (0.0, 0.0), (0.0, 0.0)
    a = 0.5 + 0.5 * math.sin(t * 2.1)
    b = 0.5 + 0.5 * math.sin(t * 1.7 + 2.0)
    lift = (min(1.0, v * 1.3) * (0.35 + 0.65 * a) * calm, min(1.0, v * 1.3) * (0.35 + 0.65 * b) * calm)
    out = (lift[0] * 0.35 * (0.5 + 0.5 * math.sin(t * 3.1)), lift[1] * 0.35 * (0.5 + 0.5 * math.sin(t * 2.7 + 1)))
    return lift, out


# Cameras ----------------------------------------------------------------------------------
def V(*a):
    return Vector(a)


def aim(loc, at, lens, fstop, focus, roll=0.0, shift=0.0):
    bodega.aim(cam, tuple(loc), tuple(at), lens, fstop, tuple(focus))
    cam.rotation_euler.rotate_axis("Z", math.radians(roll))
    cam.data.shift_y = shift


def push(a, b, t, t0, t1):
    k = ease(t, t0, t1) * 0.4 + 0.6 * lin(t, t0, t1)
    return a.lerp(b, k)


def tilt(t):
    """The floor tilts a degree further at each turn, then comes back level."""
    r = 0.0
    r += 1.0 * ease(t, S[6] - 0.2, S[6] + 0.3)
    r += 0.5 * ease(t, E[8], E[8] + 0.3)
    r += 0.5 * ease(t, E[11], E[11] + 0.3)
    r += 1.0 * ease(t, S[14] - 0.2, S[14] + 0.3)
    r += 1.0 * ease(t, S[17] - 0.2, S[17] + 0.3)
    return r * (1 - ease(t, E[18], E[18] + 0.9))


def pip_cu(t, t0, t1, roll):
    loc = push(V(0.20, -0.95, 0.60), V(0.15, -0.74, 0.58), t, t0, t1)
    aim(loc, V(0.0, 0.3, 0.52), 32, 5.6, V(0.0, -0.06, 0.48), roll, 0.06)


def facing_shot(char, t, t0, t1, roll, dist, lens, side=0.35, z=0.56, shift=0.04):
    """A medium close-up from in front of where the character is facing,
    swung a little to one side, so the face is always toward the camera
    (and Mochi's ears never cross it)."""
    head = face.eye_point(char)
    yaw = char["root"].rotation_euler.z + side
    fwd = Vector((math.sin(yaw), -math.cos(yaw), 0))
    a = head + fwd * (dist + 0.12) + Vector((0, 0, z - head.z))
    b = head + fwd * dist + Vector((0, 0, z - head.z - 0.01))
    loc = push(a, b, t, t0, t1)
    aim(loc, head + Vector((0, 0, -0.05)), lens, 4.0, head, roll, shift)


def pip_mcu(t, t0, t1, roll):
    facing_shot(pip, t, t0, t1, roll, 0.70, 38, side=-0.30)


def mochi_mcu(t, t0, t1, roll, tight=False):
    facing_shot(mochi, t, t0, t1, roll, 0.52 if tight else 0.72, 42 if tight else 36, side=0.30)


def two_shot(t, t0, t1, roll):
    loc = push(V(0.48, -1.25, 0.62), V(0.48, -1.05, 0.60), t, t0, t1)
    aim(loc, V(0.48, 0.3, 0.45), 32, 5.6, V(0.48, 0.0, 0.48), roll, 0.05)


def floor_wide(t, t0, t1, roll, grey=False):
    loc = push(V(1.0, -2.5, 0.85), V(0.7, -1.9, 0.78), t, t0, t1)
    aim(loc, V(0.3, 1.8, 0.78), 24, 7.0, V(0.45, 0.0, 0.5), roll, 0.0)


def exterior(t, t0, t1):
    """Wall Street from the near sidewalk: the sign close, the hall across
    the street, tilting up to the flag as the camera creeps in."""
    O = street.ORIGIN
    loc = push(O + V(0.3, 21.5, 1.5), O + V(0.2, 19.8, 1.6), t, t0, t1)
    at = push(O + V(0.0, 0.0, 10.5), O + V(0.0, 0.0, 15.5), t, t0, t1)
    aim(loc, at, 22, 11.0, O + V(0, 0, 9), 0.0, 0.0)


O = servers.ORIGIN


def rack_row(t, t0, t1, x0, x1, roll=0.0, z=0.55, look=None):
    x = x0 + (x1 - x0) * (ease(t, t0, t1) * 0.4 + 0.6 * lin(t, t0, t1))
    loc = V(x - 0.35, O.y - 1.05, z)
    at = V(x + 0.45, servers.RACK_Y, 0.42) if look is None else look
    aim(loc, at, 28, 5.6, V(x + 0.2, servers.RACK_Y - 0.2, 0.42), roll, 0.0)


def rack8(t, t0, t1, roll=0.0):
    x8 = rack_x(7)
    loc = push(V(x8 - 0.55, O.y - 0.95, 0.52), V(x8 - 0.35, O.y - 0.70, 0.48), t, t0, t1)
    aim(loc, V(x8, servers.RACK_Y, 0.32), 32, 5.6, V(x8, servers.RACK_Y - 0.3, 0.3), roll, 0.02)


def terminal_cu(t, t0, t1):
    x8 = rack_x(7) + 0.38
    loc = push(V(x8 - 0.05, servers.RACK_Y - 0.62, 0.58), V(x8 - 0.02, servers.RACK_Y - 0.48, 0.56), t, t0, t1)
    aim(loc, V(x8, servers.RACK_Y - 0.17, 0.545), 45, 4.0, V(x8, servers.RACK_Y - 0.17, 0.545), 0.0, 0.0)


def panel_shot(t, t0, t1):
    px = O.x - 2.55
    loc = push(V(px + 1.15, O.y + 0.05, 0.75), V(px + 0.95, O.y + 0.12, 0.72), t, t0, t1)
    aim(loc, V(px, O.y + 0.2, 0.72), 30, 6.0, V(px, O.y + 0.2, 0.72), 0.0, 0.0)


def room_wide(t, t0, t1, roll=0.0):
    """Low and diagonal down the row, rack 1 close and rack 8 far, so every
    rack's light reads and the dominoes run away from the camera."""
    loc = push(V(O.x - 2.45, servers.RACK_Y - 1.05, 0.42), V(O.x - 2.25, servers.RACK_Y - 0.92, 0.40), t, t0, t1)
    aim(loc, V(O.x + 1.1, servers.RACK_Y - 0.05, 0.42), 26, 6.0, V(O.x - 0.6, servers.RACK_Y - 0.2, 0.42), roll, 0.02)


def deploy_track(t):
    """Ahead of Pip, looking back at him and the racks turning green behind."""
    x = pip_where(t)[0].x
    aim(V(x + 0.85, AISLE_Y - 0.70, 0.50), V(x - 0.15, servers.RACK_Y - 0.1, 0.40), 30, 5.0, V(x, AISLE_Y, 0.42), 0.0, 0.03)


def handheld(era, t):
    """Once the market breaks, the camera is held by hand: a slow drift and
    a small tremor, never enough to blur a face. Calm eras stay locked off."""
    amt = {"bell": 0.6, "floor-red": 1.0, "crash-room": 0.8, "rollback": 0.9}.get(era, 0.0)
    if not amt:
        return
    d = math.radians(0.35) * amt
    rx = d * (0.6 * math.sin(t * 1.3) + 0.3 * math.sin(t * 3.7 + 1.1) + 0.1 * math.sin(t * 9.1 + 0.4))
    rz = d * (0.6 * math.sin(t * 1.1 + 2.0) + 0.3 * math.sin(t * 4.3 + 0.7) + 0.1 * math.sin(t * 8.3 + 1.9))
    cam.rotation_euler.rotate_axis("X", rx)
    cam.rotation_euler.rotate_axis("Y", rz)


# Shot list -----------------------------------------------------------------------------------
# Each shot: (start, end, place-in-the-world, camera function).
BLACK = []


def shots(t):
    r = tilt(t)
    if t < S[2] - 0.1:
        return "floor", lambda: pip_cu(t, 0.0, S[2], r)
    if t < S[3] - 0.1:
        return "floor", lambda: mochi_mcu(t, S[2] - 0.1, S[3], r)
    if t < S[4] - 0.1:
        return "floor", lambda: pip_mcu(t, S[3] - 0.1, S[4], r)
    if t < S[4] + 5.0:
        return "street", lambda: exterior(t, S[4] - 0.1, S[4] + 5.0)
    if t < T_NINE - 0.6:
        return "floor", lambda: floor_wide(t, S[4] + 5.0, T_NINE, r)
    if t < S[5] - 0.1:
        return "now-room", lambda: rack_row(t, T_NINE - 0.6, S[5], rack_x(0), rack_x(6))
    if t < S[6] - 0.1:
        return "2003", lambda: rack8(t, S[5] - 0.1, S[6])
    if t < S[8] - 0.1:
        return "floor", lambda: two_shot(t, S[6] - 0.1, S[8], r)
    if t < T_TESTED - 0.4:
        return "2005", lambda: rack8(t, S[8] - 0.1, T_TESTED)
    if t < E[8] + 0.05:
        return "2005", lambda: terminal_cu(t, T_TESTED - 0.4, E[8] + 0.3)
    if t < S[9] - 0.1:
        return "floor", lambda: mochi_mcu(t, E[8], S[9], r, tight=True)
    if t < S[10] - 1.6:
        return "july", lambda: panel_shot(t, S[9] - 0.1, S[10])
    if t < E[10] + 0.1:
        return "july", lambda: deploy_track(t)
    if t < E[11] + 0.05:
        return "july", lambda: rack_row(t, E[10] + 0.1, E[11], rack_x(1), rack_x(6), look=V(rack_x(7), servers.RACK_Y, 0.45))
    if t < S[12] - 0.1:
        return "floor", lambda: pip_mcu(t, E[11], S[12], r)
    if t < E[12] + 0.1:
        return "0801", lambda: inbox_shot(t, S[12] - 0.1, E[12])
    if t < S[13] - 0.1:
        return "bell", lambda: floor_wide(t, E[12], S[13] + 2, r)
    if t < T_EIGHTH13 - 0.3:
        return "crash-room", lambda: room_wide(t, S[13] - 0.1, T_EIGHTH13, r)
    if t < T_FIRING - 0.2:
        # The cause gets the biggest frame: rack 8 and the Power Peg box.
        return "crash-room", lambda: rack8(t, T_EIGHTH13 - 0.3, T_FIRING, r)
    if t < S[14] - 0.1:
        return "floor-red", lambda: floor_wide(t, T_FIRING - 0.2, S[14], r)
    if t < S[15] - 0.1:
        return "floor-red", lambda: mochi_mcu(t, S[14] - 0.1, S[15], r)
    if t < S[16] - 0.1:
        return "floor-red", lambda: pip_mcu(t, S[15] - 0.1, S[16], r)
    if t < S[17] - 0.1:
        return "rollback", lambda: room_wide(t, S[16] - 0.1, S[17], r)
    if t < T_WHAT17 - 0.1:
        return "floor-red", lambda: mochi_mcu(t, S[17] - 0.1, T_WHAT17, r, tight=True)
    if t < S[18] - 0.1:
        return "floor-red", lambda: pip_mcu(t, T_WHAT17 - 0.1, S[18], r)
    if t < E[18] + 0.9:
        return "black", None
    if t < E[20] + 1.4:
        return "after", lambda: two_shot(t, E[18] + 0.9, E[20] + 1.4, 0.0) if t < E[19] + 0.2 else mochi_mcu(t, E[19], E[20] + 1.4, 0.0, tight=True)
    if t < E[21] + 0.15:
        return "empty-room", lambda: rack8(t, E[20] + 1.4, E[21] + 0.15)
    return "black", None


def inbox_shot(t, t0, t1):
    """Over Mochi's shoulder at her centre monitor, the emails stacking up."""
    m = MOCHI_DESK
    loc = push(V(m.x + 0.20, m.y + 0.02, 0.30), V(m.x + 0.15, m.y - 0.03, 0.29), t, t0, t1)
    aim(loc, V(m.x - 0.01, m.y - 0.26, 0.24), 34, 3.5, V(m.x, m.y - 0.26, 0.24), 0.0, 0.0)


# The world per era ---------------------------------------------------------------------------
def world_state(era, t):
    on = era == "street"
    ST["dome"].hide_render = not on
    ST["sun"].data.energy = 3.2 if on else 0.0
    FLOOR_SUN.data.energy = 0.0 if on else 2.2
    ST["haze"].hide_render = not on
    if on:
        street.set_flag(ST, t)
        crowd.sway(PASSERS, t, calm=0.6)
    racks_new = ["new"] * 7 + ["old"]
    if era in ("floor", "now-room", "floor-red"):
        trading.set_market(SET, t, red=1.0)
        servers.set_state(SR, t, ["new"] * 7 + ["peg"], [1] * 8, lever=1, peg="peg", pulses=1.0, mood="crisis")
    elif era == "2003":
        trading.set_market(SET, t, red=0.0, falling=False)
        k = ease(t, S[5], S[5] + 1.6)
        SR_peg_slide(1 - k)
        servers.set_state(SR, t, ["dim"] * 8, [0] * 8, lever=1 - ease(t, T_STOPPED03 - 0.2, T_STOPPED03 + 0.3),
                          peg="old" if t < T_DELETED03 else "off", mood="dust")
    elif era == "2005":
        SR_peg_slide(0)
        servers.set_state(SR, t, ["dim"] * 8, [0] * 8, lever=0, peg="off", stop_away=lin(t, T_MOVED - 0.1, T_MOVED + 1.6),
                          mood="dust", terminal=(1.0 - ease(t, E[8] - 0.4, E[8]), 1.0 if t > T_TESTED - 0.3 else 0.0))
    elif era == "july":
        SR_peg_slide(0)
        green = [rack_x(i) <= pip_where(t)[0].x + 0.05 or i < 3 for i in range(7)]
        racks = ["new" if (g and t >= S[10] - 1.6) else "old" for g in green] + ["old"]
        if t < S[10] - 1.6:
            racks = ["old"] * 8
        servers.set_state(SR, t, racks, [0] * 8, lever=0, peg="off", mood="night",
                          wires=(0.4 + 0.6 * ease(t, T_REUSED - 0.2, T_REUSED + 0.3), 0.4 + 0.6 * ease(t, T_REUSED + 0.1, T_REUSED + 0.6)),
                          flag_lever=ease(t, T_REUSED - 0.2, T_REUSED + 0.4), stop_away=1.0)
    elif era == "0801":
        trading.set_market(SET, t, red=0.0, falling=False,
                           emails=max(1, min(97, 1 + 96 * lin(t, S[12] + 0.5, T_NINETY7 + 0.3))))
    elif era == "bell":
        flip = ease(t, BELL, BELL + 0.6)
        trading.set_market(SET, t, red=flip, falling=t >= BELL + 0.25)
    elif era == "crash-room":
        flags = [ease(t, T_YES13 - 0.2 + 0.05 * i, T_YES13 + 0.05 * i) for i in range(8)]
        racks = ["new" if t > T_SEVEN13 - 0.2 else "old"] * 7 + ["peg" if t > T_EIGHTH13 else "old"]
        servers.set_state(SR, t, racks, flags, lever=ease(t, T_EIGHTH13, T_EIGHTH13 + 0.3), peg="peg" if t > T_EIGHTH13 else "off",
                          pulses=lin(t, T_EIGHTH13 + 0.3, T_FIRING), mood="night" if t < T_EIGHTH13 else "crisis", stop_away=1.0)
        trading.set_market(SET, t, red=1.0)
    elif era == "rollback":
        # The new code comes off the seven good racks (amber), the flags still
        # say yes, and one by one they wake Power Peg too.
        racks = []
        for i in range(7):
            if t < T_TOOK:
                racks.append("new")
            elif t < T_ALL16 - 0.4 + 0.28 * i:
                racks.append("old")
            else:
                racks.append("peg")
        racks.append("peg")
        servers.set_state(SR, t, racks, [1] * 8, lever=1, peg="peg", pulses=1.0, mood="crisis", stop_away=1.0)
    elif era == "after":
        trading.set_market(SET, t, red=0.25, frozen=E[18])
    elif era == "empty-room":
        servers.set_state(SR, t, ["dim"] * 7 + ["peg"], [0] * 8, lever=1, peg="peg" if t < T_DELETED21 + 0.2 else "off",
                          mood="empty", stop_away=1.0)


PEG = bpy.data.objects["power peg"]
PEG_HOME = PEG.location.copy()


def SR_peg_slide(k):
    PEG.location = PEG_HOME + Vector((0, -0.35 * k, 0))


def place(frame):
    t = frame / FPS
    scene.frame_set(frame)
    era, camfn = shots(t)
    if era == "black":
        return False
    world_state(era, t)
    crowd.sway(PEOPLE, t, calm=0.3 if era in ("after", "0801") else 1.0)
    for lamp in SET["reds"]:
        if era in ("0801", "after"):
            lamp.data.energy = 2.0 if era == "0801" else 6.0
    loc, yaw, move, lt = pip_where(t)
    rigged.place(pip, loc, yaw)
    mloc, myaw = mochi_where(t)
    rigged.place(mochi, mloc, myaw)
    rigged.pose(pip, move, lt + 0.4)
    rigged.pose(mochi, "idle", 1.3 + t)
    # The loops rock the head nonstop, so hold it still: almost none of the
    # idle's motion, a little of the walk's bob.
    rigged.steady(pip, keep=0.3 if move == "walk" else 0.06, ref=move)
    rigged.steady(mochi, keep=0.06)
    still = 0.4 if t > E[18] else 1.0
    for who, key, ph in ((pip, "pip", 0.0), (mochi, "mochi", 1.7)):
        # A head dips on a stressed syllable, the way people nod when they
        # lean on a word, and is otherwise still. No waves.
        beat = max(0.0, env(key, t, avg=3) - env(key, t, avg=24))
        rigged.layer(who, nod=0.12 * min(beat, 0.5), sway=0.006 * math.sin(t * 0.9 + ph) * still)
    bpy.context.view_layer.update()
    calm = 0.6 if t > E[18] else 1.0
    for who, key in ((pip, "pip"), (mochi, "mochi")):
        lift, out = gesture(key, t, calm)
        if move == "walk" and who is pip:
            lift, out = (0.0, 0.0), (0.0, 0.0)
        rigged.arms(who, spread=0.85, forward=0.35, lift=lift, out=out)
    camfn()
    handheld(era, t)
    bpy.context.view_layer.update()
    for who, key, rows, seed in ((pip, "pip", PIP_FACE, 0.0), (mochi, "mochi", MOCHI_FACE, 0.9)):
        p = track(rows, t)
        face.express(who, p, blink=blink_at(t, seed))
        rigged.speak(who, max(env(key, t), p["jaw"]))
    # Eyes: on each other in dialogue, on the screens otherwise.
    pe, me = face.eye_point(pip), face.eye_point(mochi)
    talking = lambda a, b: env(a, t, avg=6) > 0.05 or env(b, t, avg=6) > 0.05
    if era in ("floor", "floor-red", "after", "bell") and talking("pip", "mochi"):
        face.look(pip, me)
        face.look(mochi, pe)
    else:
        face.look(pip, PIP_DESK + Vector((0.04 * math.sin(t * 1.7), -0.36, 0.24)))
        face.look(mochi, MOCHI_DESK + Vector((0.04 * math.sin(t * 1.3), -0.36, 0.24)))
    if era == "0801":
        face.look(mochi, pe)
    if era == "july":
        face.look(pip, Vector((pip_where(t)[0].x + 0.2, servers.RACK_Y - 0.2, 0.45)))
    bpy.context.view_layer.update()
    return True


BLACK_JPG = os.path.join(OUT, "_black.jpg")


def black(path):
    if not os.path.exists(BLACK_JPG):
        img = bpy.data.images.new("black", 1080, 1120)
        img.pixels.foreach_set([0.0, 0.0, 0.0, 1.0] * (1080 * 1120))
        img.filepath_raw = BLACK_JPG
        img.file_format = "JPEG"
        img.save()
    shutil.copyfile(BLACK_JPG, path)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print("END", round(END, 2), "FRAMES", FRAMES, "BELL", round(BELL, 2), flush=True)
    if os.environ.get("FRAMES"):
        frames = [int(v) for v in os.environ["FRAMES"].split(",") if v]
    else:
        frames = range(int(os.environ.get("FIRST", "0")), int(os.environ.get("LAST", str(FRAMES - 1))) + 1)
    for fr in frames:
        path = os.path.join(OUT, f"f{fr:04d}.jpg")
        if place(fr):
            scene.render.filepath = path
            bpy.ops.render.render(write_still=True)
        else:
            black(path)
        print("FRAME", fr, flush=True)
