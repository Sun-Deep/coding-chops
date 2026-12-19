"""VR95, 10 terminal shortcuts: Pip and Mochi on a gaming keyboard.

The beats are in timeline.py, from the voice. Pip stomps the left arrow; on
"Control A, Pip" Mochi holds Ctrl and he leaps the board onto A; when she says
"nine" he goes through the other nine, two a second; after Ctrl+D he jumps back
to the arrow, and the last frame runs into the first.

Usage:
    FRAMES=0,150 OUT=/abs/dir [ENGINE=CYCLES SAMPLES=96] RESOLUTION=100 \\
        /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P scripts/blender/terminal-shortcuts/film.py
FAST=1 drops the ray tracing, for previews.
"""
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "cast"), os.path.join(HERE, "..", "knight-capital")]
os.environ.setdefault("TAA", "32")
os.environ.setdefault("RESOLUTION", "100")
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import bodega  # noqa: E402  (first: it puts the shared modules on the path)
import desk  # noqa: E402
import face  # noqa: E402
import look  # noqa: E402
import rigged  # noqa: E402
import timeline as tl  # noqa: E402
from kit import area  # noqa: E402

ROOT = tl.ROOT
OUT = os.environ.get("OUT", os.path.join(ROOT, "out/vr95/film"))
SCREENS = os.path.join(ROOT, "out/vr95/screens")
FPS, END = tl.FPS, tl.END
TURN = 2 * math.pi / END
CAST = 1.4          # bigger than a key, so the faces read on a phone

scene, cam = bodega.scene_setup()
scene.render.fps = FPS
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 95
scene.view_settings.look = "AgX - Medium High Contrast"
world = scene.world.node_tree.nodes["Background"]
world.inputs["Color"].default_value = (0.35, 0.24, 0.16, 1)
world.inputs["Strength"].default_value = 0.16
if scene.render.engine == "CYCLES":
    scene.cycles.max_bounces, scene.cycles.diffuse_bounces = 6, 3
    scene.cycles.sample_clamp_indirect = 4.0
    scene.render.use_persistent_data = True
elif not os.environ.get("FAST"):
    look.engine(scene)
    scene.eevee.use_volumetric_shadows = False
look.compositor(scene, bloom=0.22, vignette=0.30, dispersion=0.0)
SET = desk.build(os.path.join(SCREENS, "element-00.png"))
STATE_IMG = [bpy.data.images.load(os.path.join(SCREENS, f"element-{k:02d}.png"), check_existing=True) for k in range(len(tl.STATES))]

pip, mochi = rigged.load("pip"), rigged.load("mochi")
for c in (pip, mochi):
    c["root"].scale = (CAST,) * 3
    rigged.pose(c, "idle", 0.5)
bpy.context.view_layer.update()
for c in (pip, mochi):
    face.rig(c)

area("face key", (-2.0, -5.2, 4.0), (0, 0, 0.8), 330, 2.6, (1.0, 0.80, 0.60))
area("dusk", (5.6, 2.4, 4.4), (0.4, 0.2, 0.6), 260, 2.6, (0.52, 0.72, 1.0))
area("room", (-1.0, -2.0, 9.5), (-0.5, 3.0, 3.0), 260, 5.0, (1.0, 0.74, 0.48))
for light in bpy.data.lights:
    light.volume_factor = 0.0
cam.data.clip_end = 100
cam.data.shift_y = 0.018

S = [None] + [r["startS"] for r in json.load(open(os.path.join(tl.AUDIO, "edit-map.json")))]
E = [None] + [r["endS"] for r in json.load(open(os.path.join(tl.AUDIO, "edit-map.json")))]
ENV = json.load(open(os.path.join(tl.AUDIO, "envelope.json")))


def ease(t, a, b):
    if b <= a:
        return 1.0 if t >= b else 0.0
    p = max(0.0, min(1.0, (t - a) / (b - a)))
    return p * p * (3 - 2 * p)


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
    i = int(round(t * FPS))
    if not avg:
        return vals[i] if 0 <= i < len(vals) else 0.0
    part = [vals[j] for j in range(i - avg, i + avg + 1) if 0 <= j < len(vals)]
    return sum(part) / max(1, len(part))


# Where Pip is: a list of landings, each with the flight that led to it --------------------------
# (landing time, key, flight, height)
LANDINGS = [(tl.STOMPS[0], "left", tl.HOME[1] - tl.HOME[0], 0.55)]
LANDINGS += [(t, "left", 0.27, 0.26) for t in tl.STOMPS[1:]]
LANDINGS += [(tl.PRESS[0], "A", tl.LEAP[1] - tl.LEAP[0], 0.62)]
for k, t in enumerate(tl.PRESS[1:], 1):
    a = SET["keys"][tl.KEYS[k - 1]]["home"]
    b = SET["keys"][tl.KEYS[k]]["home"]
    LANDINGS.append((t, tl.KEYS[k], 0.38 if k == 1 else tl.FLIGHT, 0.20 + 0.16 * min(2.0, (a - b).length)))
LANDINGS.append((tl.HOME[1], "left", tl.HOME[1] - tl.HOME[0], 0.55))
HOLD = 0.17


def pressed(t):
    """How far each key is down at t: Pip's landings, and Mochi on Ctrl."""
    down = {}
    for at, key, *_ in LANDINGS + [(LANDINGS[0][0] - END, "left")]:
        hold = tl.W("held") - at if key == "A" else HOLD
        if at - 0.02 <= t < at + hold + 0.12:
            p = min(1.0, (t - at + 0.02) / 0.05) * (1 - ease(t, at + hold, at + hold + 0.12))
            down[key] = max(down.get(key, 0.0), p)
    for on, off in CTRL:
        if on - 0.02 <= t < off + 0.12:
            down["Ctrl"] = min(1.0, (t - on + 0.02) / 0.05) * (1 - ease(t, off, off + 0.12))
    return down


# Mochi holds Ctrl for Ctrl+A, and then from just before the nine to the end of them.
CTRL = [(4.70, tl.W("held")), (tl.NINE0 - 0.20, tl.PRESS[-1] + 0.30)]


def pip_place(t, down):
    """Returns his feet, how he is stretched, his lean, and 0..1 in flight."""
    prev = (tl.PRESS[-1] - END, "D", 0, 0)
    for land in LANDINGS:
        at, key, flight, height = land
        if t < at:
            if t >= at - flight:
                u = (t - at + flight) / flight
                a, b = desk.key_top(SET, prev[1]), desk.key_top(SET, key)
                p = a.lerp(b, u * u * (3 - 2 * u) * 0.5 + u * 0.5)
                p.z += height * 4 * u * (1 - u)
                return p, 1.0 + 0.10 * math.sin(math.pi * u), (b.x - a.x), math.sin(math.pi * u)
            break
        prev = land
    since = t - prev[0]
    nxt = next((l for l in LANDINGS if l[0] > t), None)
    p = desk.key_top(SET, prev[1], down.get(prev[1], 0.0))
    squash = 1.0 - 0.24 * math.exp(-since / 0.085) * math.cos(since * 19)
    if nxt:                                  # a crouch before he goes
        squash -= 0.10 * ease(t, nxt[0] - nxt[2] - 0.12, nxt[0] - nxt[2])
    return p, squash, 0.0, 0.0


# Faces ------------------------------------------------------------------------------------------
face.PRESETS.update(
    furious=dict(lid=0.74, lower=0.22, slant=0.95, brow_l=-0.55, brow_r=-0.55, worry=-1.0, smile=-0.95, pupil=0.82),
    stunned=dict(lid=1.0, brow_l=1.0, brow_r=1.0, worry=0.4, smile=-0.25, pupil=0.7, jaw=0.22),
)
PIP_FACE = [
    (0.0, "furious"), (E[1] + 0.1, "cross"), (S[2] + 0.45, "suspicious"), (tl.PRESS[0] + 0.06, "stunned"),
    (tl.W("held") - 0.1, "wounded"), (tl.W("six") - 0.1, "panic"),
    (S[4] + 0.1, "doubt"), (tl.NINE0 - 0.35, "furious"), (tl.PRESS[-1] + 0.1, "dismayed"), (tl.HOME[0] + 0.1, "furious"),
]
MOCHI_FACE = [
    (0.0, "unimpressed"), (S[2] - 0.15, "deadpan"), (S[3] + 0.5, "patient"), (tl.W("six"), "sarcastic"),
    (S[4] - 0.1, "teaching"), (tl.W("save") - 0.1, "smug"), (13.5, "unimpressed"),
]


def track(rows, t, blend=0.22):
    k = max(i for i, (start, _) in enumerate(rows) if t >= start)
    cur = face.preset(rows[k][1])
    if k > 0 and t < rows[k][0] + blend:
        return face.blend(face.preset(rows[k - 1][1]), cur, ease(t, rows[k][0], rows[k][0] + blend))
    return cur


BLINKS = {"pip": [3.55, 5.75, 8.75, 13.3], "mochi": [1.3, 3.2, 5.55, 7.7, 9.9, 12.3]}


def blink(key, t):
    for b in BLINKS[key]:
        if b <= t < b + 0.15:
            return math.sin(math.pi * (t - b) / 0.15)
    return 0.0


def place(frame):
    t = frame / FPS
    down = pressed(t)
    # The board takes the hits: a small dip and a flare of its lights.
    hit = sum(math.exp(-(t - at) / 0.06) * math.cos((t - at) * 30) for at, *_ in LANDINGS if 0 <= t - at < 0.5)
    flare = sum(math.exp(-(t - at) / 0.16) for at, *_ in LANDINGS if 0 <= t - at < 0.9)
    SET["kb"].location.z = 0.30 - 0.022 * hit
    SET["rgb_glow"].default_value = 6.5 + 5.0 * min(1.4, flare)
    slide = 0.55 * math.sin(2 * TURN * t)
    SET["rgb"].inputs["From Min"].default_value = -2.25 + slide
    SET["rgb"].inputs["From Max"].default_value = 2.25 + slide
    bpy.context.view_layer.update()
    desk.press(SET, down)
    desk.animate_plants(t)
    SET["screen_tex"].image = STATE_IMG[tl.state_at(t)]

    # Pip.
    rant = ease(t, S[3] + 0.5, S[3] + 0.9) * (1 - ease(t, E[3] + 0.1, E[3] + 0.5))
    p, k, dx, air = pip_place(t, down)
    yaw = math.radians(-8 + 30 * math.copysign(min(1, abs(dx) / 1.5), dx) * air)
    to_her = ease(t, E[1] + 0.15, E[1] + 0.45) * (1 - ease(t, 4.2, 4.4)) + ease(t, 5.1, 5.3) * (1 - ease(t, 7.3, 7.6))
    yaw += math.radians(-30) * to_her
    shake = rant * 0.05 * math.sin(t * 23)
    burst = ease(t, tl.W("for", 6) - 0.10, tl.W("for", 6) + 0.12) * (1 - ease(t, E[3] + 0.02, E[3] + 0.40))
    rigged.pose(pip, "idle", 0.4 + t)
    rigged.steady(pip, keep=0.04)
    beat = max(0.0, env("pip", t, avg=2) - env("pip", t, avg=16))
    rigged.layer(pip, nod=0.16 * min(beat, 0.5) - 0.10 * air, sway=shake)
    rigged.place(pip, p, yaw)
    pip["root"].rotation_euler = (0.10 * air, 0.22 * max(-1, min(1, dx / 1.5)) * air, yaw)
    # The rant: little furious bounces on the spot, a big one on "six years".
    tl_b = rant * abs(math.sin((t - tl.W("held")) * 8.5)) * (0.05 + 0.10 * burst)
    pip["root"].location.z += tl_b
    k *= 1 + 0.5 * tl_b - 0.05 * rant * (1 - abs(math.sin((t - tl.W("held")) * 8.5)))
    wide = 1 / math.sqrt(max(0.5, k))
    pip["root"].scale = (CAST * wide, CAST * wide, CAST * k)
    # Mochi: on Ctrl all the way, with a small hop each time she presses it.
    m_down = down.get("Ctrl", 0.0)
    mp = desk.key_top(SET, "Ctrl", m_down)
    mk = 1.0
    for on, _ in CTRL:
        if on - 0.28 <= t < on:
            u = (t - on + 0.28) / 0.28
            mp.z += 0.15 * 4 * u * (1 - u)
            mk += 0.05 * math.sin(math.pi * u)
        elif on <= t < on + 0.5:
            mk -= 0.14 * math.exp(-(t - on) / 0.085) * math.cos((t - on) * 19)
    at_cam = ease(t, tl.W("save") - 0.15, tl.W("save") + 0.2) * (1 - ease(t, 13.2, 13.7))
    m_yaw = math.radians(26 - 18 * at_cam)
    rigged.pose(mochi, "idle", 1.3 + t)
    rigged.steady(mochi, keep=0.04)
    mb = max(0.0, env("mochi", t, avg=3) - env("mochi", t, avg=20))
    rigged.layer(mochi, nod=0.14 * min(mb, 0.5), sway=0.012 * math.sin(3 * TURN * t))
    rigged.place(mochi, mp, m_yaw)
    mw = 1 / math.sqrt(mk)
    mochi["root"].scale = (CAST * mw, CAST * mw, CAST * mk)
    bpy.context.view_layer.update()

    talk = min(1.0, env("pip", t, avg=5) * 1.4)
    angry = 0.35 if t < E[1] or t > tl.NINE0 - 0.4 else 0.0
    wave = 0.5 + 0.5 * math.sin(t * 9.0)
    lift = min(1.0, angry + 0.65 * air + 0.75 * rant * talk * wave)
    lift_b = min(1.0, angry + 0.65 * air + 0.75 * rant * talk * (1 - wave))
    flail = 0.22 * math.sin(t * 26) * burst       # both arms thrown up, shaking
    rigged.arms(pip, spread=0.90 + 0.35 * air + 1.60 * burst + flail, forward=0.32 * (1 - burst),
                lift=(lift * (1 - burst), lift_b * (1 - burst)), out=(0.25, 0.25))
    mg = min(1.0, env("mochi", t, avg=8) * 1.2)
    rigged.arms(mochi, spread=0.95, forward=0.22, lift=(0.75 * mg, 0.15 * mg), out=(0.5 * mg, 0.2))
    bpy.context.view_layer.update()

    for who, key, rows in ((pip, "pip", PIP_FACE), (mochi, "mochi", MOCHI_FACE)):
        f = track(rows, t)
        face.express(who, f, blink=blink(key, t))
        rigged.speak(who, max(env(key, t) * (1.15 if who is pip else 1.0), f["jaw"]))
    pe, me = face.eye_point(pip), face.eye_point(mochi)
    ahead = Vector((-0.2, -4.0, 0.9))
    nxt = next((l for l in LANDINGS if l[0] > t + 0.02), LANDINGS[0])
    if t < E[1] + 0.2 or t > tl.HOME[0] + 0.2:
        face.look(pip, pe + ahead)                         # shouting at the world
    elif t < tl.LEAP[0] - 0.15 or tl.PRESS[0] + 0.1 < t < tl.W("six") - 0.1 or S[4] < t < tl.NINE0 - 0.45:
        face.look(pip, me)
    elif tl.W("six") - 0.1 <= t <= S[4]:
        face.look(pip, pe + ahead)
    else:
        face.look(pip, desk.key_top(SET, nxt[1]) if nxt[0] - t < 0.30 else pe + Vector((0, -3, -0.6)))
    face.look(mochi, me + Vector((0.5, -4.0, 1.2)) if at_cam > 0.5 else pe)

    # A slow drift that comes back to where it began.
    loc = Vector((0.82 + 0.16 * math.sin(TURN * t), -13.4, 6.05 + 0.07 * math.sin(TURN * t + 1.2)))
    bodega.aim(cam, loc, (-0.02, 1.2, 1.95), 50, 11.0, (0, 1.2, 1.2))
    bpy.context.view_layer.update()


os.makedirs(OUT, exist_ok=True)
for f in [int(x) for x in os.environ.get("FRAMES", "0").split(",") if x.strip()]:
    place(f)
    scene.render.filepath = os.path.join(OUT, f"f{f:04d}.jpg")
    bpy.ops.render.render(write_still=True)
    print("DONE FRAME", f, flush=True)
