"""VR85, the JOIN with an OR in it: Egg and Potato's counter at night, animated to the voice.

The set, the cast and the props are `look.py` (on top of `cast/pantry.py`).
This file moves the props onto the cookbook desk so every cut shows the same
desk, and animates everything from one ElevenLabs take:

- the recipe box (customers) and the ticket spike (orders) at Egg's end of
  the desk; while Potato explains the OR, Egg holds up one ticket and flips
  through every card in the box, then takes the next ticket and starts again;
- the egg carton (the hash table) at Potato's end; when he explains the fix,
  the cards drop into its cups in one pass, then a ticket goes straight to
  its cup;
- the wall clock, which ticks once a second from 8:55;
- faces: mouths from the take's loudness per speaker, blinks, and one
  expression per line.

The code is not in the scene. It is the card at the top of the reel, so the
tablet is hidden and the two of them look up at the card when they read it.

Every frame is 1080 x 1920. The reel shows it under a code card that ends
near y 700 and a subtitle at y 1460, so every camera frames the action into
the band between, using lens shift rather than tilt so nothing leans.

Usage:
    FIRST=0 LAST=99 /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P scripts/blender/join-or/film.py
    FRAMES=0,60,120 renders only those frames. TAA=16 for proofs.
"""
import array
import json
import math
import os
import sys
import wave

HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
os.environ.setdefault("TAA", "32")
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import look as L  # noqa: E402

P = L.P
ROOT = P.ROOT
EPISODE = os.path.join(ROOT, "curriculum/vertical/85-join-or")
AUDIO = os.path.join(EPISODE, "audio")
OUT = os.environ.get("OUT", os.path.join(ROOT, "out/vr85/film"))
FPS = 30
scene = P.scene
scene.render.fps = FPS
scene.render.resolution_x, scene.render.resolution_y = 1080, 1920
scene.render.image_settings.compression = 15
egg, potato = P.egg, P.potato
TAKE = json.load(open(os.path.join(AUDIO, "edit-map.json")))
WORDS = json.load(open(os.path.join(AUDIO, "captions", "edit.json")))
assert len(TAKE) == 14, len(TAKE)

S = [None] + [row["startS"] for row in TAKE]
E = [None] + [row["endS"] for row in TAKE]
END = TAKE[-1]["endS"] + 1.4
FRAMES = int(END * FPS)


# Timing helpers ---------------------------------------------------------------------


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
    """1-based index of the line being spoken or last spoken."""
    k = 1
    for i, row in enumerate(TAKE, 1):
        if t >= row["startS"] - 0.25:
            k = i
    return k


# Voice --------------------------------------------------------------------------------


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
    """No blink inside [a, b): the eyes have to be open on the beat. A blink there moves to b."""
    return tuple(b if a <= x < b else x for x in times)


# Egg's eyes are wide open the moment the result lands ("40 milliseconds?!").
EGG_BLINKS = clear_of(blinks(1.7, 3.0), S[11] - 0.3, S[11] + 1.0)
POTATO_BLINKS = blinks(2.6, 3.6)


# The desk ---------------------------------------------------------------------------------

BOOK = P.BOOK_TOP
L.hide_tree(L.TAB)
bpy.data.objects["tablet stand"].hide_render = True
L.hide_tree(L.TICKET)
for c in L.FLIPPED:
    c.hide_render = True
L.place(egg, (-0.16, -0.02, 0))
L.place(potato, (0.19, -0.15, 0))
P.KEYBOARD.location = (-0.14, -0.38, BOOK)
L.RBOX.location = (-0.52, -0.42, BOOK)
L.RBOX.scale = (0.8, 0.8, 0.8)
L.RBOX.rotation_euler = (0, 0, math.radians(12))
L.SPIKE.location = (-0.88, -0.50, 0)
L.CART.location = (0.50, -0.44, BOOK)
L.CART.rotation_euler = (0, 0, math.radians(-12))
L.CART.scale = (0.75, 0.75, 0.75)
P.MUG.location = (0.66, -0.26, BOOK + 0.065)
CARD_REST = [c.rotation_euler.copy() for c in L.CARDS]

# Egg's ticket, held up by her left mitt while she searches the box.
HELD_TICKET = L.LEAN
HELD_TICKET.hide_render = True
# The cards Potato drops into the carton, one per cup in the pass.
CUP_ORDER = sorted(range(len(L.CUP_CARDS)), key=lambda i: L.CUP_CARDS[i].location.x)


# Beats -------------------------------------------------------------------------------------

T_SEARCH = (W("takes", S[6]) - 0.1, E[8] + 0.2)  # Egg flips every card, ticket after ticket
T_TYPE = (W("split", S[10]) + 0.2, E[10] + 0.1)  # Egg types the UNION ALL as Potato says it
T_DONE = S[11] - 0.05  # the result lands as she says the time
T_BUILD = (W("builds", S[12]) - 0.1, W("every", S[12]))  # cards drop into the cups, one pass
T_PROBE = (W("straight", S[12]) - 0.15, E[12])  # a ticket goes straight to its cup


def search_phase(t):
    """(ticket index, 0..1 through the box) while Egg searches, else None."""
    a, b = T_SEARCH
    if not a <= t < b:
        return None
    # Each ticket takes less time than the last: she speeds up and it is still hopeless.
    elapsed, length, i = t - a, 1.6, 0
    while elapsed > length:
        elapsed -= length
        length = max(0.55, length * 0.78)
        i += 1
    return i, elapsed / length


# Faces, line by line -------------------------------------------------------------------------
# (egg, potato) base expressions; speech and blinks go on top.

EGG_FACE = {
    1: dict(wide=1.0, brow_up=0.85, brow_tilt=1.0, look=(0.15, 0.55), pupil=0.65),
    2: dict(wide=0.8, brow_up=0.5, brow_tilt=0.7, look=(0.55, 0.05)),
    3: dict(wide=0.6, brow_up=0.4, smile=0.3, look=(-0.5, -0.2)),
    4: dict(wide=0.5, brow_up=0.2, look=(0.55, 0.0)),
    5: dict(wide=0.9, brow_up=0.6, brow_tilt=0.3, look=(0.0, 0.0), pupil=0.75),
    6: dict(wide=0.9, brow_tilt=0.9, look=(-0.6, -0.5), pupil=0.75),
    7: dict(wide=1.0, brow_up=0.7, brow_tilt=1.0, look=(-0.4, -0.4), pupil=0.62),
    8: dict(wide=1.0, brow_up=0.8, brow_tilt=1.0, look=(0.5, 0.0), pupil=0.6),
    9: dict(lid=0.25, brow_tilt=1.0, smile=-0.4, look=(0.0, -0.1)),
    10: dict(wide=0.8, brow_tilt=-0.2, look=(0.0, -0.22)),
    11: dict(wide=1.0, brow_up=1.0, look=(0.0, 0.6), pupil=1.25),
    12: dict(wide=0.6, brow_up=0.4, smile=0.4, look=(0.6, -0.3)),
    13: dict(wide=0.8, brow_up=0.7, brow_tilt=0.6, look=(0.55, 0.05)),
    14: dict(wide=0.9, brow_up=0.5, brow_tilt=0.8, smile=-0.2, look=(0.55, 0.0)),
}
POTATO_FACE = {
    1: dict(lid=0.45, brow_tilt=-0.3, look=(-0.55, 0.0)),
    2: dict(lid=0.5, brow_up=-0.1, brow_tilt=-0.4, look=(-0.1, 0.05)),
    3: dict(lid=0.45, look=(-0.6, 0.0)),
    4: dict(lid=0.35, brow_up=0.35, brow_tilt=-0.5, look=(-0.6, 0.0)),
    5: dict(lid=0.55, brow_tilt=-0.4, look=(-0.6, 0.0)),
    6: dict(lid=0.3, brow_tilt=-0.4, look=(-0.7, -0.3)),
    7: dict(lid=0.4, look=(-0.7, -0.3)),
    8: dict(lid=0.45, brow_tilt=-0.5, look=(-0.1, 0.05)),
    9: dict(lid=0.5, look=(-0.6, 0.0)),
    10: dict(lid=0.2, brow_tilt=-0.6, smile=0.15, look=(-0.4, 0.4)),
    11: dict(lid=0.2, smile=0.4, look=(0.0, 0.6)),
    12: dict(lid=0.25, smile=0.25, look=(0.6, -0.5)),
    13: dict(lid=0.5, brow_tilt=-0.3, look=(-0.6, 0.0)),
    14: dict(lid=0.55, brow_up=-0.1, brow_tilt=-0.4, smile=0.05, look=(-0.1, 0.05)),
}


def face_for(table, t):
    """Blend each line's expression into the next over 0.3 s."""
    k = line_at(t)
    cur = table[k]
    prev = table.get(k - 1, cur)
    mix = ease(t, S[k] - 0.25, S[k] + 0.05)
    keys = set(cur) | set(prev)
    out = {}
    for key in keys:
        a = prev.get(key, (0.0, 0.0) if key == "look" else (1.0 if key == "pupil" else 0.0))
        b = cur.get(key, (0.0, 0.0) if key == "look" else (1.0 if key == "pupil" else 0.0))
        if isinstance(a, tuple):
            out[key] = tuple(x + (y - x) * mix for x, y in zip(a, b))
        else:
            out[key] = a + (b - a) * mix
    return out


def speech(who, frame):
    o = ENV[who][frame] if frame < len(ENV[who]) else 0.0
    return dict(open_=0.62 * o, round_=SHAPES[frame] if frame < len(SHAPES) else 0.0)


# Egg -----------------------------------------------------------------------------------------


def pose_egg(t, frame):
    f = face_for(EGG_FACE, t)
    f.update(speech("egg", frame))
    f["blink"] = blink_at(t, EGG_BLINKS)
    k = line_at(t)
    turn = {1: 0.05, 2: 0.3, 3: -0.35, 6: -0.45, 7: -0.45, 9: 0.0, 10: -0.05, 11: 0.0, 12: 0.35, 13: 0.3, 14: 0.3}.get(k, 0.25)
    shake = (0.0025 * math.sin(t * 41), 0, 0) if k in (1, 7, 8) else (0, 0, 0)
    hop = 0.012 * abs(math.sin(t * 9)) if k == 11 and t < S[11] + 0.6 else 0.0
    L.SWEAT_shown = k in (1, 5, 6, 7, 8, 9)
    (L.hide_tree_show if L.SWEAT_shown else L.hide_tree)(L.SWEAT)
    P.set_face(egg, turn=turn, shake=shake, hop=hop, **f)
    bpy.context.view_layer.update()

    phase = search_phase(t)
    HELD_TICKET.hide_render = phase is None
    if phase:
        i, p = phase
        # The ticket she is matching leans on the front of the box, a new one each pass;
        # her near (right) mitt walks the cards, the far one stays at her side.
        HELD_TICKET.location = L.RBOX.matrix_world @ Vector((0.0, -0.17, 0.10))
        HELD_TICKET.rotation_euler = (math.radians(-20), 0, math.radians(12 + 4 * (i % 3)))
        HELD_TICKET.scale = (1.0, 1.0, 1.0)
        P.set_arm(egg, "L", Vector((-0.02, -0.30, 0.21)))
        n = len(L.CARDS)
        at = min(n - 1, int(p * n))
        card = L.CARDS[at]
        tip = L.RBOX.matrix_world @ (card.location + Vector((0, 0, 0.09)))
        P.set_arm(egg, "R", tip + Vector((0, -0.02, 0.03)))
        for j, c in enumerate(L.CARDS):
            lean = 0.0 if j > at else -0.55
            if j == at:
                lean = -0.55 * ((p * n) % 1)
            c.rotation_euler = (CARD_REST[j].x + lean, 0, 0)
        return
    for j, c in enumerate(L.CARDS):
        c.rotation_euler = CARD_REST[j]
    typing = T_TYPE[0] <= t < T_TYPE[1]
    if typing:
        tap = [abs(math.sin(t * 23)), abs(math.sin(t * 23 + 1.7))]
        P.set_arm(egg, "L", Vector((-0.06, -0.37, BOOK + 0.03 + 0.03 * tap[0])))
        P.set_arm(egg, "R", Vector((-0.24, -0.37, BOOK + 0.03 + 0.03 * tap[1])))
        return
    if k == 1:
        up = ease(t, 0.0, 0.5)
        P.set_arm(egg, "R", Vector((-0.38, -0.22, 0.30 + 0.16 * up)))
        P.set_arm(egg, "L", Vector((0.00, -0.30, 0.24)))
        return
    if k in (11, 13):
        up = ease(t, S[k], S[k] + 0.3)
        P.set_arm(egg, "R", Vector((-0.40, -0.20, 0.25 + 0.20 * up)))
        P.set_arm(egg, "L", Vector((0.08, -0.20, 0.25 + 0.20 * up)))
        return
    if k == 3:
        P.set_arm(egg, "R", Vector((-0.42, -0.36, 0.30)))
        P.set_arm(egg, "L", Vector((0.00, -0.33, 0.22)))
        return
    P.set_arm(egg, "L", Vector((-0.02, -0.34, 0.21)))
    P.set_arm(egg, "R", Vector((-0.30, -0.35, 0.21)))


# Potato ---------------------------------------------------------------------------------------


def pose_potato(t, frame):
    f = face_for(POTATO_FACE, t)
    f.update(speech("potato", frame))
    f["blink"] = blink_at(t, POTATO_BLINKS)
    k = line_at(t)
    turn = {2: 0.1, 8: 0.1, 11: 0.0, 12: -0.25, 14: 0.12}.get(k, -0.3)
    P.set_face(potato, turn=turn, **f)
    bpy.context.view_layer.update()

    a, b = T_BUILD
    if a - 0.2 <= t < T_PROBE[1] + 0.3:
        # Left mitt over the carton, dropping cards cup by cup.
        cups = len(L.CUP_CARDS)
        p = ease(t, a, b)
        at = L.CART.matrix_world @ L.CUPS[min(len(L.CUPS) - 1, int(p * len(L.CUPS)))]
        P.set_arm(potato, "L", at + Vector((0, -0.03, 0.10)))
        P.set_arm(potato, "R", Vector((0.08, -0.40, 0.20)))
        shown = int(p * cups + 0.5)
        for rank, i in enumerate(CUP_ORDER):
            L.CUP_CARDS[i].hide_render = rank >= shown
        return
    for c in L.CUP_CARDS:
        c.hide_render = t < a
    if k == 10:
        jab = 0.02 * math.sin(max(0.0, t - S[10]) * 6)
        P.set_arm(potato, "L", Vector((0.42, -0.30, 0.42 + jab)))
        P.set_arm(potato, "R", Vector((0.06, -0.40, 0.20)))
        return
    if k == 14:
        sip = ease(t, S[14] + 0.9, S[14] + 1.3)
        P.MUG.location = Vector((0.66, -0.26, BOOK + 0.065)).lerp(Vector((0.36, -0.40, 0.235)), sip)
        P.set_arm(potato, "L", P.MUG.location + Vector((0.04, 0.0, -0.01)))
        P.set_arm(potato, "R", Vector((0.06, -0.40, 0.20)))
        return
    P.MUG.location = (0.66, -0.26, BOOK + 0.065)
    P.set_arm(potato, "L", Vector((0.44, -0.36, 0.21)))
    P.set_arm(potato, "R", Vector((0.06, -0.40, 0.20)))


# The clock ------------------------------------------------------------------------------------

CLOCK_START = 8 * 3600 + 55 * 60  # 8:55:00 at frame 0


def clock(t):
    now = CLOCK_START + int(t)
    tick = ease(t % 1, 0.0, 0.12)
    sec = (now % 60) + tick
    minute = (now // 60) % 60 + sec / 60
    hour = (now // 3600) % 12 + minute / 60
    L.SECOND.rotation_euler = (0, math.radians(sec * 6), 0)
    L.MINUTE.rotation_euler = (0, math.radians(minute * 6), 0)
    L.HOUR.rotation_euler = (0, math.radians(hour * 30), 0)


# Cameras -----------------------------------------------------------------------------------------
# (loc, at, lens, f-stop, focus, shift_y). shift_y > 0 moves the picture down the frame.

WIDE = ((0.02, -1.25, 0.36), (0.02, 0.0, 0.36), 21, 7.0, (0.0, -0.12, 0.35), 0.115)
WIDE_IN = ((0.02, -1.15, 0.36), (0.02, 0.0, 0.36), 22, 7.0, (0.0, -0.12, 0.35), 0.115)
EGG_CU = ((-0.30, -1.02, 0.42), (-0.14, 0.0, 0.40), 24, 5.6, (-0.16, -0.20, 0.40), 0.06)
POTATO_CU = ((0.12, -1.10, 0.38), (0.19, 0.0, 0.30), 24, 5.6, (0.19, -0.33, 0.30), 0.06)
BOX = ((-0.58, -1.18, 0.44), (-0.38, -0.20, 0.30), 22, 7.0, (-0.45, -0.42, 0.28), 0.03)
CARTON = ((0.58, -1.12, 0.46), (0.36, -0.22, 0.28), 22, 7.0, (0.48, -0.44, 0.22), 0.04)
REACT = ((0.02, -1.02, 0.40), (0.02, 0.0, 0.40), 24, 7.0, (0.02, -0.10, 0.40), 0.08)
BOX_IN = ((-0.52, -1.02, 0.42), (-0.38, -0.20, 0.30), 22, 7.0, (-0.45, -0.42, 0.28), 0.03)


def shots():
    """(start, end, [(time, cam)]) cut on the line starts."""
    cut = lambda k: S[k] - 0.12  # noqa: E731
    return [
        (0.0, cut(2), [(0.0, WIDE), (cut(2), WIDE_IN)]),
        (cut(2), cut(3), [(cut(2), POTATO_CU)]),
        (cut(3), cut(4), [(cut(3), BOX)]),
        (cut(4), cut(5), [(cut(4), POTATO_CU)]),
        (cut(5), cut(6), [(cut(5), EGG_CU)]),
        (cut(6), cut(9), [(cut(6), BOX), (cut(9), BOX_IN)]),
        (cut(9), cut(10), [(cut(9), EGG_CU)]),
        (cut(10), cut(11), [(cut(10), WIDE), (cut(11), WIDE_IN)]),
        (cut(11), cut(12), [(cut(11), REACT)]),
        (cut(12), cut(13), [(cut(12), CARTON)]),
        (cut(13), cut(14), [(cut(13), EGG_CU)]),
        (cut(14), END + 1, [(cut(14), POTATO_CU)]),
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
    clock(t)
    loc, at, lens, stop, focus, shift = camera(t)
    P.aim(loc, at, lens, stop, focus)
    P.cam.data.shift_y = shift
    bpy.context.view_layer.update()


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print("END", END, "FRAMES", FRAMES, flush=True)
    if os.environ.get("LIST_SHOTS"):
        for start, end, _ in SHOTS:
            print("SHOT", round(start * FPS), round(end * FPS), flush=True)
        raise SystemExit
    if os.environ.get("FRAMES"):
        frames = [int(v) for v in os.environ["FRAMES"].split(",") if v]
    else:
        frames = range(int(os.environ.get("FIRST", "0")), int(os.environ.get("LAST", str(FRAMES - 1))) + 1)
    for f in frames:
        if os.environ.get("SKIP_DONE") and os.path.exists(os.path.join(OUT, f"f{f:04d}.png")):
            continue
        place(f)
        scene.render.filepath = os.path.join(OUT, f"f{f:04d}.png")
        bpy.ops.render.render(write_still=True)
