"""VR88, binary search on a million-name phone book: Moose and Bean on the bodega counter.

The set is the bodega (`cast/bodega.py`) with the cast from `cast/pets.py`. The
phone book lies closed on the counter between them, cover open to the left, its
pages stacked from A at the top to W at the bottom, so the order of the names
is the order of the pages:

- line 1 to 3: Bean flips pages from the top, one name at a time;
- line 4: Moose lifts the top half at the middle ("Lin") and, at "useless",
  shoves it off the front of the counter; Bean's pages and the cover go with it;
- line 6: "Reiner, after. Starbuck, after. Toft, after.": three more halves;
- line 8: the counting, fifteen more halves going faster, thinner each time;
- line 9: "Walter, Mary": one page left, and it lights;
- line 14 to 16: Bean looks over the edge at the A's on the floor.

Everything is timed from the take's line and word times (`audio/edit-map.json`,
`audio/captions/edit.json`), the files the reel uses, so the card and the
picture agree. Each shove's half is exactly half the stack that was left, which
is the run's 1,000,000, 500,000, 250,000 in thickness.

Usage:
    FRAMES=0,300,600 /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P scripts/blender/phone-book/film.py
    FIRST=0 LAST=99 renders a range.
"""
import array
import json
import math
import os
import sys
import wave

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
os.environ.setdefault("TAA", "32")
os.environ.setdefault("RESOLUTION", "100")
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import bodega  # noqa: E402
import pets  # noqa: E402
from kit import box, material  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
AUDIO = os.path.join(ROOT, "curriculum/vertical/88-phone-book/audio")
OUT = os.environ.get("OUT", os.path.join(ROOT, "out/vr88/film"))
FPS = 30

scene, cam = bodega.scene_setup()
bodega.build_shop()
scene.render.fps = FPS
scene.render.image_settings.compression = 15
moose = pets.moose((-0.26, 0.16, 0), 1.0)
bean = pets.bean((0.37, -0.20, 0), 0.92)

TAKE = json.load(open(os.path.join(AUDIO, "edit-map.json")))
WORDS = json.load(open(os.path.join(AUDIO, "captions", "edit.json")))
assert len(TAKE) == 16, len(TAKE)
S = [None] + [row["startS"] for row in TAKE]
E = [None] + [row["endS"] for row in TAKE]
END = TAKE[-1]["endS"] + 1.4
FRAMES = int(END * FPS)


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


def clear_of(times, a, b):
    return tuple(b if a <= x < b else x for x in times)


# The phone book ------------------------------------------------------------------------------

BOOK_C = Vector((-0.02, -0.24, 0.0))  # centre of the book's footprint on the counter
BOOK_W, BOOK_D = 0.40, 0.30  # x by y
T0 = 0.22  # a million names of paper
PAGE = 0.003
COUNTER_FRONT = bodega.COUNTER_Y0

paper = material("phone book pages", "#EEE6D2", 0.85)
cover_mat = material("phone book cover", "#D8B23C", 0.55)
edge_mat = bpy.data.materials.new("page edges")
edge_mat.use_nodes = True
_n, _l = edge_mat.node_tree.nodes, edge_mat.node_tree.links
_wave = _n.new("ShaderNodeTexWave")
_wave.wave_type, _wave.bands_direction = "BANDS", "Z"
_wave.inputs["Scale"].default_value = 160
_wave.inputs["Distortion"].default_value = 1.5
_ramp = _n.new("ShaderNodeValToRGB")
_ramp.color_ramp.elements[0].color = (0.62, 0.58, 0.50, 1)
_ramp.color_ramp.elements[1].color = (0.90, 0.86, 0.76, 1)
_l.new(_wave.outputs["Color"], _ramp.inputs["Fac"])
_l.new(_ramp.outputs["Color"], _n["Principled BSDF"].inputs["Base Color"])
_n["Principled BSDF"].inputs["Roughness"].default_value = 0.9

# The top page: two columns of small grey lines, the look of a page of listings.
page_mat = bpy.data.materials.new("listing page")
page_mat.use_nodes = True
_n, _l = page_mat.node_tree.nodes, page_mat.node_tree.links
_coord = _n.new("ShaderNodeTexCoord")
_sep = _n.new("ShaderNodeSeparateXYZ")
_l.new(_coord.outputs["Generated"], _sep.inputs[0])
_rows = _n.new("ShaderNodeMath")
_rows.operation = "SINE"
_mul = _n.new("ShaderNodeMath")
_mul.operation, _mul.inputs[1].default_value = "MULTIPLY", 140
_l.new(_sep.outputs["Y"], _mul.inputs[0])
_l.new(_mul.outputs[0], _rows.inputs[0])
_gate = _n.new("ShaderNodeMath")
_gate.operation, _gate.inputs[1].default_value = "GREATER_THAN", 0.55
_l.new(_rows.outputs[0], _gate.inputs[0])
_cols = _n.new("ShaderNodeMath")
_cols.operation = "PINGPONG"
_cols.inputs[1].default_value = 0.5
_l.new(_sep.outputs["X"], _cols.inputs[0])
_colgate = _n.new("ShaderNodeMath")
_colgate.operation, _colgate.inputs[1].default_value = "GREATER_THAN", 0.06
_l.new(_cols.outputs[0], _colgate.inputs[0])
_both = _n.new("ShaderNodeMath")
_both.operation = "MULTIPLY"
_l.new(_gate.outputs[0], _both.inputs[0])
_l.new(_colgate.outputs[0], _both.inputs[1])
_pr = _n.new("ShaderNodeValToRGB")
_pr.color_ramp.elements[0].color = (0.92, 0.89, 0.80, 1)
_pr.color_ramp.elements[1].color = (0.22, 0.21, 0.20, 1)
_l.new(_both.outputs[0], _pr.inputs["Fac"])
_l.new(_pr.outputs["Color"], _n["Principled BSDF"].inputs["Base Color"])
_n["Principled BSDF"].inputs["Roughness"].default_value = 0.85
glow_mat = material("found page", "#FFF4D6", 0.6, 0, 0)


def slab(name, mat_sides):
    o = box(name, (0, 0, 0), (BOOK_W, BOOK_D, 1.0), mat_sides, 0.004)
    o.data.materials.append(page_mat)
    # Top face shows a page of listings.
    for p in o.data.polygons:
        if p.normal.z > 0.9:
            p.material_index = 1
    return o


# What is left of the book, and the halves that leave it.
BLOCK = slab("phone book", edge_mat)
COVER = box("phone book cover", (0, 0, 0), (BOOK_W, BOOK_D, 0.006), cover_mat, 0.003)
BACK = box("phone book back", (BOOK_C.x, BOOK_C.y, 0.003), (BOOK_W + 0.006, BOOK_D + 0.006, 0.006), cover_mat, 0.003)
FLIP = box("flipping page", (0, 0, 0), (BOOK_W, BOOK_D, 0.0015), paper, 0)
FLIP.data.materials.append(page_mat)
for p in FLIP.data.polygons:
    if p.normal.z > 0.9:
        p.material_index = 1
FLIPPED = box("flipped pages", (0, 0, 0), (BOOK_W, BOOK_D, 1.0), edge_mat, 0.002)
# The spine: yellow along the left edge, so the stack reads as a bound book.
SPINE = box("phone book spine", (0, 0, 0), (0.010, BOOK_D + 0.006, 1.0), cover_mat, 0.003)

STEPS = json.load(open(os.path.join(ROOT, "curriculum/vertical/88-phone-book/runs/search-01.json")))["target"]["binary"]["steps"]
assert len(STEPS) == 20 and STEPS[-1]["kept"] == "found"
HALVES = [slab(f"half {i + 1}", edge_mat) for i in range(19)]


def thickness_after(n):
    """The stack after n halvings: the run's 1,000,000, 500,000, 250,000 ... in paper."""
    return max(PAGE, T0 / (2 ** n))


# Beats ------------------------------------------------------------------------------------

T_LIN = W("lin", S[4])
T_SHOVES = [W("useless", S[4])]
t = S[6]
for _ in range(3):
    t = W("after", t + 0.05)
    T_SHOVES.append(t)
# Line 8: the counting, fifteen more halves, quicker and quicker.
_a, _b = S[8] + 0.5, E[8] - 0.25
T_SHOVES += [_a + (_b - _a) * (i / 14) ** 0.85 for i in range(15)]
assert len(T_SHOVES) == 19
LOOK_NAMES = [W("reiner", S[6]), W("starbuck", S[6]), W("toft", S[6])]
T_FOUND = W("walter", S[9])
# Bean's page flips, as he reads: every 0.28 s from the start until the first shove.
FLIPS = [0.05 + 0.28 * i for i in range(int((T_SHOVES[0] - 0.6) / 0.28))]
MOOSE_BLINKS = clear_of(blinks(1.6, 3.4), S[15] - 0.2, S[15] + 2.0)
BEAN_BLINKS = clear_of(clear_of(blinks(2.3, 2.9), S[5] - 0.2, S[5] + 1.6), S[16] - 0.1, S[16] + 1.4)


def shoves_done(t):
    return sum(1 for ts in T_SHOVES if t >= ts - 0.05)


def place_book(t):
    n = shoves_done(t)
    h = thickness_after(n)
    BLOCK.location = (BOOK_C.x, BOOK_C.y, 0.006 + h / 2)
    BLOCK.scale = (1, 1, h)
    SPINE.location = (BOOK_C.x - BOOK_W / 2 - 0.004, BOOK_C.y, 0.006 + h / 2)
    SPINE.scale = (1, 1, h + 0.006)
    # The cover lies open to the left until the first half takes it away.
    gone = n >= 1
    COVER.hide_render = FLIPPED.hide_render = gone
    COVER.location = (BOOK_C.x - BOOK_W - 0.01, BOOK_C.y, 0.003)
    flipped = sum(1 for f in FLIPS if t >= f + 0.22)
    fh = min(0.03, 0.0015 * flipped)
    FLIPPED.location = (BOOK_C.x - BOOK_W - 0.01, BOOK_C.y, 0.006 + fh / 2)
    FLIPPED.scale = (1, 1, max(1e-4, fh))
    FLIPPED.hide_render = gone or flipped == 0
    # The page Bean is turning: hinged on the spine (the block's left edge).
    FLIP.hide_render = True
    if not gone:
        for f in FLIPS:
            if f <= t < f + 0.22:
                k = ease(t, f, f + 0.22)
                ang = math.pi * k
                spine = Vector((BOOK_C.x - BOOK_W / 2, BOOK_C.y, 0.006 + T0))
                FLIP.rotation_euler = (0, -ang, 0)
                FLIP.location = spine + Vector((BOOK_W / 2 * math.cos(ang), 0, BOOK_W / 2 * math.sin(ang) + 0.001))
                FLIP.hide_render = False
    # The halves: each sits on top of what is left until its shove, then slides
    # off the front of the counter and falls.
    for i, half in enumerate(HALVES):
        ts = T_SHOVES[i]
        hh = thickness_after(i) - thickness_after(i + 1)
        if hh < 1e-4 or t < ts - 0.05 or t > ts + 1.6:
            half.hide_render = True
            continue
        half.hide_render = False
        base = 0.006 + thickness_after(i + 1)
        dur = 0.34 if i >= 4 else 0.5
        k = max(0.0, (t - ts) / dur)
        # Swiped off to the left: it speeds up, spins a little, and drops once it is clear of the book.
        x = BOOK_C.x - 1.4 * (k ** 1.7)
        drop = max(0.0, k - 0.55) * dur
        half.location = (x, BOOK_C.y - 0.06 * min(k, 1.5), base + hh / 2 + 0.03 * math.sin(math.pi * min(k, 1.0)) - 3.0 * drop * drop)
        half.rotation_euler = (0, 0.35 * min(k, 1.5), 0.55 * k * (1 if i % 2 else -0.6))
        half.scale = (1, 1, hh)
        half.hide_render = k > 2.2

    # The last page, lit at "Walter, Mary".
    glow = ease(t, T_FOUND - 0.05, T_FOUND + 0.35)
    p = BLOCK.data.materials[1].node_tree.nodes["Principled BSDF"]
    p.inputs["Emission Color"].default_value = (1.0, 0.85, 0.55, 1)
    p.inputs["Emission Strength"].default_value = 1.6 * glow


# Faces --------------------------------------------------------------------------------------

MOOSE_FACE = {
    1: dict(look=(0.55, -0.35), smile=-0.1),
    2: dict(lid=0.15, brow_tilt=-0.3, smile=-0.25, look=(0.6, -0.1), ears=-0.2),
    3: dict(lid=0.25, smile=-0.2, look=(0.55, -0.35), ears=-0.3),
    4: dict(lid=0.0, look=(0.1, -0.55), smile=0.05),
    5: dict(lid=0.10, look=(0.6, -0.1), smile=0.1),
    6: dict(lid=0.05, look=(0.1, -0.6), smile=0.1),
    7: dict(lid=0.2, look=(0.6, -0.05), smile=0.15, brow_tilt=-0.2),
    8: dict(lid=0.0, look=(0.05, -0.6)),
    9: dict(wide=0.2, look=(0.0, -0.6), smile=0.25),
    10: dict(lid=0.15, look=(0.6, -0.1), smile=0.2),
    11: dict(lid=0.1, look=(0.6, -0.05), smile=0.3, ears=0.2),
    12: dict(lid=0.2, look=(0.6, -0.1), smile=0.1),
    13: dict(lid=0.05, look=(0.0, 0.0), smile=0.0, brow_up=0.2),
    14: dict(lid=0.1, look=(0.6, -0.1)),
    15: dict(lid=0.35, brow_tilt=-0.6, smile=-0.4, look=(0.6, -0.1), ears=-0.9),
    16: dict(lid=0.45, brow_tilt=-0.5, smile=-0.45, look=(0.55, -0.1), ears=-1.0),
}
BEAN_FACE = {
    1: dict(wide=0.6, brow_up=0.6, smile=0.5, look=(-0.3, -0.6), ears=0.8, pupil=1.1),
    2: dict(wide=0.5, brow_up=0.4, smile=0.3, look=(-0.6, 0.2), ears=0.6),
    3: dict(wide=0.5, brow_up=0.5, smile=0.6, look=(-0.3, -0.6), ears=0.8),
    4: dict(wide=0.3, brow_up=0.3, look=(-0.6, 0.1), ears=0.4),
    5: dict(wide=1.0, brow_up=1.0, brow_tilt=0.8, look=(-0.2, -0.7), ears=-0.4, pupil=0.7),
    6: dict(wide=0.8, brow_tilt=0.9, smile=-0.3, look=(-0.6, 0.1), ears=-0.3, pupil=0.8),
    7: dict(wide=1.0, brow_up=0.8, brow_tilt=1.0, smile=-0.4, look=(-0.6, 0.1), ears=-0.5, pupil=0.75),
    8: dict(wide=0.7, brow_tilt=0.8, smile=-0.2, look=(-0.3, -0.6), ears=-0.3),
    9: dict(wide=0.8, brow_up=0.5, look=(-0.3, -0.6), ears=0.2),
    10: dict(lid=0.35, brow_tilt=0.9, smile=-0.4, look=(-0.2, -0.4), ears=-0.6),
    11: dict(wide=0.3, brow_up=0.3, look=(-0.6, 0.15), ears=0.0),
    12: dict(wide=0.6, brow_up=0.7, smile=0.4, look=(-0.6, 0.15), ears=0.7, pupil=1.15),
    13: dict(wide=0.2, brow_tilt=0.3, look=(-0.6, 0.15)),
    14: dict(squint=0.5, smile=0.7, look=(-0.6, 0.1), ears=0.5),
    15: dict(squint=0.4, smile=0.8, look=(-0.6, 0.1), ears=0.7),
    16: dict(wide=0.8, brow_up=0.9, smile=1.0, look=(-0.5, 0.15), ears=1.0, pupil=1.2),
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


def pose_moose(t, frame):
    f = face_for(MOOSE_FACE, t)
    f.update(speech("moose", frame))
    f["blink"] = blink_at(t, MOOSE_BLINKS)
    k = line_at(t)
    turn = {4: 0.25, 6: 0.25, 8: 0.25, 9: 0.25}.get(k, -0.15)
    lean = 0.12 if k in (4, 6, 8, 9) else 0.0
    pets.set_face(moose, turn=turn, lean=lean, tail=0.5 * math.sin(t * 1.1), **f)
    bpy.context.view_layer.update()
    # Moose's left front paw does the work: up to the back of the top half, then a shove.
    n = shoves_done(t + 0.5)
    top = 0.006 + thickness_after(min(n, 19) if n else 0)
    back = Vector((BOOK_C.x + 0.14, BOOK_C.y + 0.02, top + 0.035))
    front = Vector((BOOK_C.x - 0.22, BOOK_C.y - 0.02, top + 0.035))
    rest = moose["root"].matrix_world @ Vector(moose["rest"]["L"])
    paw = rest
    for i, ts in enumerate(T_SHOVES):
        lead = 0.45 if i < 4 else 0.18
        if ts - lead <= t < ts + 0.5:
            if t < ts:
                paw = rest.lerp(back, ease(t, ts - lead, ts - 0.02))
            else:
                paw = back.lerp(front, ease(t, ts, ts + (0.30 if i < 4 else 0.14)))
                if i == 18 or T_SHOVES[min(18, i + 1)] - ts > 0.7:
                    paw = paw.lerp(rest, ease(t, ts + 0.25, ts + 0.5))
            break
    if S[9] - 0.2 <= t < E[9] + 0.3:  # the tap on the last page
        tap = Vector((BOOK_C.x, BOOK_C.y, 0.02 + 0.04 * (1 - ease(t, T_FOUND - 0.3, T_FOUND))))
        paw = rest.lerp(tap, ease(t, S[9] - 0.2, T_FOUND - 0.3) - ease(t, E[9] - 0.2, E[9] + 0.3))
    # The look at the middle in line 4: the top half lifts at "Lin" before it goes.
    if T_LIN - 0.3 <= t < T_SHOVES[0]:
        paw = rest.lerp(back, ease(t, T_LIN - 0.3, T_LIN + 0.2))
    pets.set_arm(moose, "L", paw)
    pets.set_arm(moose, "R", moose["root"].matrix_world @ Vector(moose["rest"]["R"]))


def pose_bean(t, frame):
    f = face_for(BEAN_FACE, t)
    f.update(speech("bean", frame))
    f["blink"] = blink_at(t, BEAN_BLINKS)
    k = line_at(t)
    reading = t < T_SHOVES[0] - 0.3 and k in (1, 2, 3, 4)
    bob = 0.0
    if reading:
        for fl in FLIPS:
            if fl <= t < fl + 0.28:
                bob = math.sin(math.pi * (t - fl) / 0.28)
    turn = {1: -0.5, 3: -0.5, 5: -0.35, 9: -0.4, 10: -0.3, 14: -0.1, 16: -0.2}.get(k, -0.55)
    lean = 0.16 * bob + (0.18 if reading else 0.0) + (0.22 if k in (5, 7) else 0.0)
    hop = 0.05 * abs(math.sin(t * 9)) if k == 16 and t > W("one", S[16]) else 0.0
    shake = (0.003 * math.sin(t * 47), 0, 0) if k in (5, 7) else (0, 0, 0)
    pets.set_face(bean, turn=turn, lean=lean, hop=hop, shake=shake, **f)


# Cameras -----------------------------------------------------------------------------------
# (loc, at, lens, f-stop, focus, shift_y). Positive shift_y moves the picture down the frame.

B = BOOK_C
OPEN_BEAN = ((0.66, -1.30, 0.70), (0.16, -0.20, 0.30), 30, 5.6, (0.37, -0.32, 0.44), 0.06)
OPEN_BEAN_IN = ((0.60, -1.18, 0.66), (0.16, -0.20, 0.30), 31, 5.6, (0.37, -0.32, 0.44), 0.06)
MOOSE_CU = ((-0.06, -1.36, 0.78), (-0.24, 0.05, 0.62), 32, 5.6, (-0.26, -0.02, 0.72), 0.05)
BEAN_CU = ((0.55, -1.32, 0.52), (0.37, -0.15, 0.40), 32, 5.6, (0.37, -0.34, 0.46), 0.11)
WIDE = ((0.04, -2.05, 0.52), (0.03, -0.10, 0.36), 27, 8.0, (0.06, -0.32, 0.25), 0.09)
WIDE_IN = ((0.04, -1.92, 0.51), (0.03, -0.10, 0.36), 28, 8.0, (0.06, -0.32, 0.25), 0.09)
BOOK_TOP = ((-0.02, -1.30, 1.05), (-0.06, -0.10, 0.15), 30, 8.0, (-0.02, -0.27, 0.10), 0.05)
BOOK_TOP_IN = ((-0.02, -1.15, 0.95), (-0.06, -0.10, 0.15), 32, 8.0, (-0.02, -0.27, 0.05), 0.05)
# In front of the book, a little above it: the stack in the middle of the frame,
# each half swiped off to the left, what is left visibly halved.
SHOVE = ((0.04, -1.30, 0.46), (-0.06, -0.24, 0.14), 34, 7.0, (-0.02, -0.30, 0.12), 0.0)
SHOVE_IN = ((0.04, -1.15, 0.40), (-0.06, -0.24, 0.11), 36, 7.0, (-0.02, -0.30, 0.08), 0.0)
SHOVE_LOW = ((0.04, -1.00, 0.30), (-0.06, -0.24, 0.06), 40, 7.0, (-0.02, -0.30, 0.04), 0.0)
EDGE = ((0.40, -1.15, 0.30), (0.10, -0.55, -0.15), 28, 6.0, (0.10, -0.60, -0.05), 0.10)


def shots():
    cut = lambda k: S[k] - 0.12  # noqa: E731
    return [
        (0.0, cut(2), [(0.0, OPEN_BEAN), (cut(2), OPEN_BEAN_IN)]),
        (cut(2), cut(3), [(cut(2), MOOSE_CU)]),
        (cut(3), cut(4), [(cut(3), BEAN_CU)]),
        (cut(4), T_LIN - 0.4, [(cut(4), WIDE), (T_LIN - 0.4, WIDE_IN)]),
        (T_LIN - 0.4, cut(5), [(T_LIN - 0.4, SHOVE), (cut(5), SHOVE_IN)]),
        (cut(5), cut(6), [(cut(5), BEAN_CU)]),
        (cut(6), LOOK_NAMES[0] - 0.3, [(cut(6), WIDE)]),
        (LOOK_NAMES[0] - 0.3, cut(7), [(LOOK_NAMES[0] - 0.3, SHOVE_IN)]),
        (cut(7), cut(8), [(cut(7), BEAN_CU)]),
        (cut(8), cut(9), [(cut(8), SHOVE_IN), (cut(9), SHOVE_LOW)]),
        (cut(9), cut(10), [(cut(9), BOOK_TOP_IN)]),
        (cut(10), cut(11), [(cut(10), BEAN_CU)]),
        (cut(11), cut(12), [(cut(11), WIDE), (cut(12), WIDE_IN)]),
        (cut(12), cut(13), [(cut(12), BEAN_CU)]),
        (cut(13), cut(14), [(cut(13), MOOSE_CU)]),
        (cut(14), cut(15), [(cut(14), BEAN_CU)]),
        (cut(15), cut(16), [(cut(15), MOOSE_CU)]),
        (cut(16), END + 1, [(cut(16), BEAN_CU)]),
    ]


SHOTS = shots()


def camera(t):
    for start, end, keys in SHOTS:
        if start <= t < end:
            vals = [track(t, [(k, c[i]) for k, c in keys]) if len(keys) > 1 else keys[0][1][i] for i in range(6)]
            loc = Vector(vals[0]) + Vector((0.0015 * math.sin(t * 0.9), 0, 0.0012 * math.sin(t * 1.3 + 1)))
            return loc, Vector(vals[1]), vals[2], vals[3], Vector(vals[4]), vals[5]
    raise ValueError(t)


def place(frame):
    t = frame / FPS
    scene.frame_set(frame)
    pose_moose(t, frame)
    pose_bean(t, frame)
    place_book(t)
    loc, at, lens, stop, focus, shift = camera(t)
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
        scene.render.filepath = os.path.join(OUT, f"f{f:04d}.png")
        bpy.ops.render.render(write_still=True)
        print("FRAME", f, flush=True)
