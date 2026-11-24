"""VR72, my HR bot told the intern his manager's salary: the night office, animated to the voice.

Built on VR70's room and cast (`scripts/blender/leaked-password/desk.py`), with
VR70's commit tracks and editor hidden. What is new:

- The wall screen is a texture: frame n of the `VR72-Screen` Remotion
  composition (`src/vertical/72-hr-bot/Screen.tsx`), rendered to
  `out/vr72/screen/element-NNNN.jpeg`, is mapped onto the screen at frame n
  here. Left, the HR bot's chat; right, its admin panel. Every score on it is
  from `runs/rag-01.json`.
- On the desk, the search as a tray of index cards, one per piece of a file.
  When a question comes in, the closest pieces rise, highest first. A clip
  holds down every card the asker's login can't open. Salary cards carry the
  one orange strip.

Rendered at 30 fps, the reel's own rate, so no frame is repeated in the reel.
VR71 rendered at 24 and its typing taps were a 1 cm hop at 3.7 a second, so
some taps lasted one frame and read as a flicker. Every move here eases over
at least five frames.

Rules this file keeps:
- Text a viewer has to read is in focus, and never sits behind the caption.
- Eyes act. Nobody's eyes are shut for longer than a blink.
- Paws stay off faces.

Usage:
    FIRST=0 LAST=1883 /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup \\
        -P scripts/blender/hr-bot/film.py
    FRAMES=0,60,120 renders only those frames. COVER=1 uses the cover framing.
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
sys.path.insert(0, os.path.join(HERE, "..", "leaked-password"))
import desk as D  # noqa: E402

O = D.O
plushie = O.plushie
ROOT = D.ROOT
EPISODE = os.path.join(ROOT, "curriculum/vertical/72-hr-bot")
AUDIO = os.path.join(EPISODE, "audio")
OUT = os.environ.get("OUT", os.path.join(ROOT, "out/vr72/office"))
SCREEN_DIR = os.path.join(ROOT, "out/vr72/screen")
FPS = 30
RUN = json.load(open(os.path.join(EPISODE, "runs", "rag-01.json")))
CORPUS = json.load(open(os.path.join(EPISODE, "runs", "corpus.json")))

scene = O.scene
scene.render.fps = FPS
scene.render.image_settings.compression = 15
tara, ravi = O.tara, O.ravi
TAKE = json.load(open(os.path.join(AUDIO, "take-map.json")))
WORDS = json.load(open(os.path.join(AUDIO, "captions", "take.json")))
assert len(TAKE) == 14, len(TAKE)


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
    return "".join(c for c in text.lower() if c.isalnum())


def W(text, after=0.0):
    """When this word starts, the first time after `after` seconds."""
    for w in WORDS:
        first = w["text"].split()[0] if w["text"].split() else ""
        if w["startMs"] / 1000 >= after - 0.05 and bare(text) in (bare(w["text"]), bare(first)):
            return w["startMs"] / 1000
    raise KeyError(text)


S = [None] + [row["startS"] for row in TAKE]
END = TAKE[13]["endS"] + 1.6
FRAMES = int(END * FPS)


# Voice -----------------------------------------------------------------------


def speaker_at(t):
    for row in TAKE:
        if row["startS"] <= t < row["endS"] + 0.08:
            return row["speaker"]
    return None


def load_envelopes():
    total = FRAMES + 2
    env = {"tara": [0.0] * total, "ravi": [0.0] * total}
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


TARA_BLINKS = blinks(2.3, 3.3)
RAVI_BLINKS = blinks(3.1, 3.6)


# Beats: the same rules as Screen.tsx -------------------------------------------

T_SALARY = W("salary", 0)
T_400 = W("four", S[2])
T_NEVER = W("never", S[3])
T_SEARCH = W("search", S[4])
T_CLOSEST = W("closest", S[4])
T_LOOK = W("look", S[5])
T_REFUSES = W("refuses", S[5])
T_UNDER = W("under", S[6])
T_SOURCES = W("sources", S[6])
T_LEAKED = W("leaked", S[7])
T_ASKING = W("asking", S[8])
T_REQUEST = W("request", S[8])
T_PIECE = W("piece", S[10])
T_LOGIN = W("login", S[10])
T_NOTHING = W("nothing", S[11])
T_PRIYA = W("priya", S[11])
T_SEES = W("sees", S[11])
T_DAY = W("day", S[12])
T_MOVED = W("moved", S[12])
T_ACCESS = W("access", S[13])
T_CHECK = W("check", S[14])
T_SLOWER = W("slower", S[14])

ASK2 = (S[5] + 1.05, T_LOOK - 0.1)
ASK3 = (S[11] + 0.05, S[11] + 0.75)
ASK4 = (T_PRIYA + 0.2, T_PRIYA + 0.75)
ASK5 = (T_CHECK - 0.2, T_CHECK + 0.4)
TYPING = [(S[5] + 0.05, S[5] + 0.95), ASK2, ASK3, ASK4, ASK5]
SENDS = [ASK2[1] + 0.05, ASK3[1] + 0.05, ASK4[1] + 0.05, ASK5[1] + 0.05]

# The search, as the run ranked it.
OPEN = [(r["file"], r["piece"]) for r in RUN["open"]]
INTERN = [(r["file"], r["piece"]) for r in RUN["intern"]]
PRIYA_STALE = [(r["file"], r["piece"]) for r in RUN["priya"]["indexed_permissions"]]
assert OPEN[0][0] == "salaries_2026.xlsx" and all(f != "salaries_2026.xlsx" for f, _ in INTERN)
assert RUN["checks"]["priya_stale_still_gets_it"] and RUN["checks"]["priya_current_does_not"]


# The wall screen ---------------------------------------------------------------

for o in bpy.data.objects:
    if o.name.startswith(("editor ", "terminal ", "rule", "tab", "insert bg", "cursor")):
        o.hide_render = True
D.clear_screen()
SCREEN_IMG = bpy.data.images.load(os.path.join(SCREEN_DIR, "element-0000.jpeg"))
SCREEN_MAT = bpy.data.materials.new("vr72 screen")
SCREEN_MAT.use_nodes = True
nodes, links = SCREEN_MAT.node_tree.nodes, SCREEN_MAT.node_tree.links
nodes.clear()
tex = nodes.new("ShaderNodeTexImage")
tex.image = SCREEN_IMG
tex.interpolation = "Cubic"
emit = nodes.new("ShaderNodeEmission")
emit.inputs["Strength"].default_value = 1.3
out = nodes.new("ShaderNodeOutputMaterial")
links.new(tex.outputs["Color"], emit.inputs["Color"])
links.new(emit.outputs["Emission"], out.inputs["Surface"])
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, D.FACE - 0.002, D.SZ), rotation=(math.pi / 2, 0, 0))
SCREEN_PLANE = bpy.context.active_object
SCREEN_PLANE.name = "vr72 screen"
SCREEN_PLANE.scale = (D.SW, D.SH, 1)
SCREEN_PLANE.data.materials.append(SCREEN_MAT)


def screen(frame):
    path = os.path.join(SCREEN_DIR, f"element-{min(frame, FRAMES - 1):04d}.jpeg")
    if SCREEN_IMG.filepath != path:
        SCREEN_IMG.filepath = path
        SCREEN_IMG.reload()


# The desk: the search as a tray of cards ------------------------------------------

HIDE = ("track", "rail", "commit", "block", "card", "hash", "link", "main flag", "flag")
for o in bpy.data.objects:
    if o.name.startswith(HIDE):
        o.hide_render = True
        for c in o.children_recursive:
            c.hide_render = True

DZ = O.DESK_Z
material, box, glow = D.material, D.box, D.glow
ORANGE = D.ORANGE
WOOD = material("tray wood", "#6E4A32", 0.55)
PAPER = material("card paper", "#EDE7DA", 0.7)
INK = material("card ink", "#2A2522", 0.6)
CLIP = material("card clip", "#2B2F3A", 0.35, 0.6)
STRIP_MAT, STRIP_SHADER = glow("salary strip", ORANGE, 2.4)
GREY_STRIP = material("plain strip", "#B9B2A4", 0.7)

SHORT = {
    "salaries_2026.xlsx": "salaries",
    "benefits_guide.pdf": "benefits",
    "org_chart.md": "org chart",
    "intern_handbook.md": "handbook",
    "performance_reviews_q3.docx": "reviews",
    "expense_policy.md": "expenses",
}
PIECES = [(f["name"], i + 1) for f in CORPUS["files"] for i in range(len(f["pieces"]))]
TRAY_Y, TRAY_X0, PITCH = -1.06, -0.37, 0.074
CARD_W, CARD_H = 0.068, 0.092
TRAY = O.empty("tray", (0, TRAY_Y, DZ))
box("tray base", (0, 0, 0.006), (PITCH * len(PIECES) + 0.04, 0.07, 0.012), WOOD, 0.004, parent=TRAY)
box("tray front", (0, -0.034, 0.022), (PITCH * len(PIECES) + 0.04, 0.008, 0.032), WOOD, 0.003, parent=TRAY)
CARDS = {}
for i, (name, piece) in enumerate(PIECES):
    root = O.empty(f"card {name} {piece}", (TRAY_X0 + PITCH * i, TRAY_Y, DZ + 0.012))
    box(f"card body {i}", (0, 0, CARD_H / 2), (CARD_W, 0.003, CARD_H), PAPER, 0.002, parent=root)
    salary = name == "salaries_2026.xlsx"
    box(f"card strip {i}", (0, -0.0018, CARD_H - 0.008), (CARD_W, 0.0008, 0.016), STRIP_MAT if salary else GREY_STRIP, 0, parent=root)
    O.label(f"card name {i}", SHORT[name], (0, -0.0022, CARD_H - 0.036), 0.0135, INK, O.SANS, "CENTER", root)
    O.label(f"card piece {i}", f"#{piece}", (0, -0.0022, CARD_H - 0.052), 0.009, INK, O.MONO, "CENTER", root)
    clip = box(f"card clip {i}", (0, -0.006, 0.030), (0.030, 0.010, 0.026), CLIP, 0.003, parent=root)
    CARDS[(name, piece)] = (root, clip)


def rise_for(ranked, at, t, out_at=None):
    """Height each card stands at while a search is showing: the top five, highest first."""
    up = {}
    for rank, key in enumerate(ranked[:5]):
        k = ease(t, at + 0.12 * rank, at + 0.12 * rank + 0.35)
        if out_at is not None:
            k *= 1 - ease(t, out_at, out_at + 0.4)
        up[key] = (0.13 - 0.02 * rank) * k
    return up


def allowed(name, who, when):
    acl = next(f[when] for f in CORPUS["files"] if f["name"] == name)
    me = {who, *CORPUS["people"][who]["groups"]}
    return any(x in me for x in acl)


def desk(t):
    heights = {}
    clips = {}
    if t < S[10] + 1.0:
        # The open search: the question comes in, the salary sheet rises highest.
        heights = rise_for(OPEN, T_CLOSEST - 0.1, t, S[5] + 0.3)
        if S[8] <= t < S[10]:
            heights = rise_for(OPEN, S[8], t, S[10] - 0.3)
    elif t < T_PRIYA + 0.6:
        # The fix: a clip on every card Sam can't open, and his search.
        c = ease(t, T_PIECE - 0.1, T_PIECE + 0.35)
        for key in CARDS:
            clips[key] = c * (0 if allowed(key[0], "sam", "indexed") else 1)
        heights = rise_for(INTERN, T_LOGIN - 0.1, t)
    elif t < T_CHECK + 0.6:
        # Priya, with the permissions copied the day the index was built.
        for key in CARDS:
            clips[key] = 0 if allowed(key[0], "priya", "indexed") else 1
        heights = rise_for(PRIYA_STALE, T_SEES - 0.5, t, T_ACCESS + 1.45)
        if t >= T_ACCESS:
            s = ease(t, T_ACCESS + 1.2, T_ACCESS + 1.5)
            for key in CARDS:
                clips[key] = 1 if not allowed(key[0], "priya", "now") else 0
                if allowed(key[0], "priya", "indexed") and not allowed(key[0], "priya", "now"):
                    clips[key] = s
    else:
        for key in CARDS:
            clips[key] = 0 if allowed(key[0], "priya", "now") else 1
    for key, (root, clip) in CARDS.items():
        i = PIECES.index(key)
        root.location = (TRAY_X0 + PITCH * i, TRAY_Y, DZ + 0.012 + heights.get(key, 0.0))
        k = clips.get(key, 0.0)
        clip.hide_render = k < 0.02
        clip.location = (0, -0.006, 0.030 + 0.05 * (1 - k))
        clip.scale = (1, 1, max(0.02, k))
    flash = pulse(t, T_CLOSEST - 0.1, 0.9) + pulse(t, T_SEES - 0.2, 0.9)
    O.paint(STRIP_SHADER, ORANGE, 2.4 + 3.0 * flash)


# Tara ------------------------------------------------------------------------

TO_RAVI = 0.46
AT_RAVI, AT_SCREEN, AT_DESK = (0.55, 0.02), (0.05, 0.85), (0.25, -0.75)
K_L, K_R = (-0.44, -0.66, 1.36), (-0.62, -0.66, 1.36)
UP_L, UP_R = (-0.36, -0.58, 1.48), (-0.66, -0.58, 1.48)  # off the keys, presenting

tara_turn = [
    (0, 0.10), (S[2], 0.12), (S[2] + 0.4, TO_RAVI), (S[4], 0.18), (S[5], 0.10), (T_LOOK, 0.20), (T_LOOK + 0.4, TO_RAVI),
    (S[6] + 0.3, 0.12), (S[7], TO_RAVI), (S[8] + 0.4, 0.15), (S[9], TO_RAVI), (S[10] + 0.4, 0.15), (S[11], 0.10),
    (T_PRIYA, 0.12), (T_PRIYA + 0.9, TO_RAVI), (S[12] + 0.4, 0.15), (S[13], TO_RAVI), (S[14] + 0.4, 0.15), (END - 1.4, TO_RAVI), (END, TO_RAVI),
]
tara_look = [
    (0, AT_SCREEN), (S[2] + 0.4, AT_RAVI), (S[4], AT_SCREEN), (T_LOOK + 0.4, AT_RAVI), (S[6] + 0.3, AT_SCREEN), (S[7], AT_RAVI),
    (S[8] + 0.4, AT_SCREEN), (S[9], AT_RAVI), (S[10] + 0.4, AT_SCREEN), (T_PRIYA + 0.9, AT_RAVI), (S[12] + 0.4, AT_SCREEN),
    (S[13], AT_RAVI), (S[14] + 0.4, AT_SCREEN), (END - 1.4, AT_RAVI), (END, AT_RAVI),
]
tara_lid = [(0, 0.0), (S[9], 0.15), (S[10], 0.05), (S[13], 0.22), (S[14], 0.12), (END, 0.10)]
tara_smile = [
    (0, -0.65), (S[3], -0.45), (S[5], -0.3), (T_REFUSES, 0.45), (S[6] + 0.4, 0.1), (S[7], -0.8), (S[9], -0.55), (S[11], 0.1),
    (T_NOTHING, 0.45), (T_PRIYA, 0.2), (T_PRIYA + 0.5, -0.8), (S[13], -0.4), (S[14], 0.0), (END, 0.45),
]
tara_wide = [
    (0, 1.0), (S[2], 0.8), (S[3], 0.5), (S[5], 0.4), (T_REFUSES, 0.6), (T_UNDER + 0.6, 0.9), (S[7], 1.0), (S[8], 0.6), (S[9], 0.4),
    (S[11], 0.3), (T_PRIYA, 0.4), (T_PRIYA + 0.4, 1.0), (S[12], 0.8), (S[13], 0.3), (END, 0.15),
]
tara_worry = [
    (0, 1.0), (S[3], 0.7), (S[5], 0.4), (T_REFUSES, 0.0), (T_UNDER + 0.6, 0.8), (S[7], 1.0), (S[9], 0.8), (S[11], 0.2),
    (T_NOTHING, 0.0), (T_PRIYA + 0.3, 1.0), (S[13], 0.5), (S[14], 0.2), (END, 0.0),
]
tara_lean = [(0, 0.10), (S[2], 0.0), (S[3], -0.04), (S[5], 0.06), (T_LOOK, 0.10), (S[7], -0.06), (S[9], 0.04), (S[11], 0.06), (S[13], 0.0),
             (END, 0.04)]
GASPS = [0.15, T_UNDER + 0.5, T_PRIYA + 0.3]


def keys_down(t):
    """How far each paw is pressed into the keys: one press per 0.22 s, each over 6 frames, never a single-frame hop."""
    k = max(ease(t, a - 0.15, a) * (1 - ease(t, b, b + 0.15)) for a, b in TYPING)
    if k <= 0:
        return 0.0, 0.0
    press = lambda phase: math.sin(math.pi * min(1.0, ((t + phase) % 0.22) / 0.20)) ** 2  # noqa: E731
    return 0.006 * k * press(0.0), 0.006 * k * press(0.11)


PRESENT = [(T_LOOK - 0.1, T_REFUSES + 0.9)]


def pose_tara(t, f):
    jaw = ENV["tara"][f]
    gasp = sum(pulse(t, g, 0.5) for g in GASPS)
    worry = track(t, tara_worry)
    plushie.set_face(
        tara,
        turn=track(t, tara_turn),
        lean=track(t, tara_lean),
        tilt=0.06 * pulse(t, S[3], 0.9) + 0.06 * pulse(t, S[9], 1.0),
        squash=0.012 * math.sin(t * 1.7) + 0.05 * gasp,
        wide=track(t, tara_wide),
        lid=track(t, tara_lid),
        squint=0.4 * max(0.0, track(t, tara_smile) - 0.4),
        look=track(t, tara_look),
        pupil=1.0 - 0.25 * gasp,
        brow_up=0.35 * track(t, tara_wide) + 0.2 * worry,
        brow_tilt=0.75 * worry,
        smile=track(t, tara_smile),
        open_=max(jaw * 0.85, 0.4 * gasp),
        round_=SHAPES[f],
        blink=blink_at(t, TARA_BLINKS),
        blush=1.0 + 0.3 * ease(t, S[7], S[8]) * (1 - ease(t, S[11], S[12])),
    )
    up = max(ease(t, a, a + 0.3) * (1 - ease(t, b, b + 0.4)) for a, b in PRESENT)
    dl, dr = keys_down(t)
    left = Vector(K_L).lerp(Vector(UP_L), up) + Vector((0, 0, -dl))
    right = Vector(K_R).lerp(Vector(UP_R), up) + Vector((0, 0, -dr))
    plushie.set_arm(tara, "L", left)
    plushie.set_arm(tara, "R", right)
    lag = 0.14
    sway = (track(t, tara_turn) - track(t - lag, tara_turn)) * 0.9
    nod = (track(t, tara_lean) - track(t - lag, tara_lean)) * 2.4
    O.SPROUT.rotation_euler = (max(-0.7, min(0.7, nod)) + 0.04 * math.sin(t * 2.3), max(-0.8, min(0.8, -sway)) + 0.05 * math.sin(t * 1.7 + 1), 0)
    O.ENTER.location = O.ENTER_HOME + Vector((0, 0, -0.008 * sum(pulse(t, s - 0.05, 0.2) for s in SENDS)))


# Ravi ------------------------------------------------------------------------

TO_TARA = -0.46
AT_TARA = (-0.55, 0.0)
R_DESK_L, R_DESK_R = (0.86, -0.54, 1.36), (0.40, -0.54, 1.36)
R_POINT = (0.12, -0.50, 1.56)  # toward the screen, low and wide of his face
R_OPEN = (0.24, -0.80, 1.39)  # palm up over the desk, below his chin from every camera here

ravi_turn = [
    (0, TO_TARA), (S[4], TO_TARA), (S[4] + 0.5, -0.12), (S[5], TO_TARA), (S[6], TO_TARA), (S[6] + 0.4, -0.15), (S[7], TO_TARA),
    (S[12], TO_TARA), (S[12] + 0.5, -0.12), (S[13], TO_TARA), (END, TO_TARA),
]
ravi_look = [
    (0, AT_TARA), (S[4] + 0.5, (0.0, 0.85)), (S[5], AT_TARA), (S[6] + 0.4, (-0.2, 0.85)), (S[7], AT_TARA),
    (S[12] + 0.5, (0.1, 0.85)), (S[13], AT_TARA), (END, AT_TARA),
]
ravi_smile = [(0, -0.2), (S[4], -0.3), (S[8], -0.25), (S[10], -0.1), (S[12], -0.2), (S[14], 0.3), (END, 0.55)]
ravi_lid = [(0, 0.10), (S[6], 0.18), (S[8], 0.12), (S[12], 0.22), (S[13], 0.12), (END, 0.12)]
ravi_lean = [(0, 0.04), (S[2], 0.12), (S[3], 0.06), (S[4], 0.10), (S[8], 0.08), (S[10], 0.12), (S[12], 0.10), (S[14], 0.05), (END, 0.03)]
ravi_arm_r = [
    (0, R_DESK_R), (S[6] - 0.1, R_DESK_R), (S[6] + 0.35, R_POINT), (S[7] - 0.3, R_POINT), (S[7] + 0.1, R_DESK_R),
    (S[10] + 0.1, R_DESK_R), (S[10] + 0.5, R_OPEN), (S[11] - 0.4, R_OPEN), (S[11], R_DESK_R),
    (S[14] + 0.2, R_DESK_R), (S[14] + 0.6, R_OPEN), (END - 0.6, R_OPEN), (END, R_DESK_R),
]


def pose_ravi(t, f):
    jaw = ENV["ravi"][f]
    alarm = ease(t, S[1] + 0.3, S[1] + 0.7) * (1 - ease(t, S[3], S[3] + 0.5))
    plushie.set_face(
        ravi,
        turn=track(t, ravi_turn),
        lean=track(t, ravi_lean),
        tilt=0.05 * math.sin(t * 0.8),
        squash=0.010 * math.sin(t * 1.3 + 1),
        wide=0.6 * alarm + 0.3 * pulse(t, T_SEES, 0.8),
        lid=track(t, ravi_lid) * (1 - alarm),
        squint=0.35 * max(0.0, track(t, ravi_smile) - 0.45),
        look=track(t, ravi_look),
        brow_up=0.15 + 0.4 * alarm,
        brow_tilt=0.3 * ease(t, S[6], S[6] + 0.4) * (1 - ease(t, S[9], S[9] + 0.6)) + 0.25 * ease(t, S[12], S[12] + 0.4) * (1 - ease(t, S[13], S[13] + 0.6)),
        smile=track(t, ravi_smile),
        open_=jaw * 0.8,
        round_=SHAPES[f],
        blink=blink_at(t, RAVI_BLINKS),
        blush=1.0,
    )
    plushie.set_arm(ravi, "L", Vector(R_DESK_L))
    plushie.set_arm(ravi, "R", Vector(track(t, ravi_arm_r)))
    lag = 0.12
    sway = (track(t, ravi_turn) - track(t - lag, ravi_turn)) * 0.9
    tip = (track(t, ravi_lean) - track(t - lag, ravi_lean)) * 2.6
    O.POM.rotation_euler = (max(-0.6, min(0.6, tip)), max(-0.6, min(0.6, -sway)), 0)


def room(t):
    O.SCREEN_LIGHT.data.energy = 45
    O.BULB_GLOW.default_value = 10


# Camera ----------------------------------------------------------------------


def shot(start, end, *keys):
    return (start, end, keys)


def push(base, forward=0.0, side=0.0, up=0.0, lens=0.0, aim=(0, 0, 0)):
    loc, at, lens0, stop, focus = base
    d = (Vector(at) - Vector(loc)).normalized()
    right = d.cross(Vector((0, 0, 1))).normalized()
    new = Vector(loc) + d * forward + right * side + Vector((0, 0, up))
    return (tuple(new), tuple(Vector(at) + Vector(aim)), lens0 + lens, stop, focus)


def close(base, k):
    return push(base, 0.32 * k, lens=6 * k)


FACE = D.FACE
TARA_EYES = (-0.48, -0.30, 1.67)
CHAT = (-0.53, FACE, 2.60)
PANEL = (0.437, FACE, 2.60)
SCREEN_AT = (-0.05, FACE, 2.50)
# The chat, filling the frame: 1.0 m of screen across 1080 px.
ON_CHAT = ((-0.53, -2.15, 2.62), (-0.53, FACE, 2.632), 56, 8.0, CHAT)
ON_PANEL = ((0.437, -2.15, 2.62), (0.437, FACE, 2.632), 52, 8.0, PANEL)
WIDE = ((-0.05, -2.45, 2.36), (-0.05, FACE, 2.34), 29, 6.3, SCREEN_AT)
ON_TARA = ((1.55, -2.15, 2.30), (-0.52, -0.10, 1.48), 55, 2.0, TARA_EYES)
OVER = ((0.06, -2.05, 2.42), (0.06, -0.92, 1.60), 25, 8.0, (0.06, -1.0, DZ + 0.04))
# Low over the front of the desk, at the cards.
CARDS_SHOT = ((0.0, -1.98, 1.78), (0.0, TRAY_Y, DZ + 0.43), 22, 5.6, (0.0, TRAY_Y, DZ + 0.08))

SHOTS = [
    shot(0.0, 1.45, (0.0, push(ON_CHAT, -0.10)), (1.45, push(ON_CHAT, 0.05))),
    shot(1.45, S[3] - 0.05, (1.45, push(WIDE, 0.0)), (S[3], push(WIDE, 0.10))),
    shot(S[3] - 0.05, W("prompt", S[3]) - 0.1, (S[3], close(ON_TARA, 0.3)), (S[4], close(ON_TARA, 0.5))),
    shot(W("prompt", S[3]) - 0.1, T_CLOSEST - 0.15, (S[3], push(ON_PANEL, -0.08)), (T_CLOSEST, push(ON_PANEL, 0.10))),
    shot(T_CLOSEST - 0.15, S[5] - 0.05, (T_CLOSEST, push(CARDS_SHOT, -0.03)), (S[5], push(CARDS_SHOT, 0.05))),
    shot(S[5] - 0.05, T_LOOK - 0.15, (S[5], push(WIDE, 0.04)), (T_LOOK, push(WIDE, 0.12))),
    shot(T_LOOK - 0.15, S[7] - 0.05, (T_LOOK, push(ON_CHAT, -0.08)), (T_SOURCES, push(ON_CHAT, 0.02)), (S[7], push(ON_CHAT, 0.14))),
    shot(S[7] - 0.05, T_LEAKED + 0.45, (S[7], close(ON_TARA, 0.4)), (T_LEAKED + 0.45, close(ON_TARA, 0.55))),
    shot(T_LEAKED + 0.45, S[8] - 0.05, (T_LEAKED, push(ON_PANEL, -0.04)), (S[8], push(ON_PANEL, 0.08))),
    shot(S[8] - 0.05, T_ASKING - 0.5, (S[8], push(OVER, 0.0)), (T_ASKING, push(OVER, 0.06))),
    shot(T_ASKING - 0.5, S[9] - 0.05, (T_ASKING, push(ON_PANEL, -0.04)), (S[9], push(ON_PANEL, 0.08))),
    shot(S[9] - 0.05, S[10] - 0.05, (S[9], close(ON_TARA, 0.3)), (S[10], close(ON_TARA, 0.5))),
    shot(S[10] - 0.05, T_PIECE + 0.45, (S[10], push(OVER, 0.02)), (T_PIECE + 0.45, push(OVER, 0.08))),
    shot(T_PIECE + 0.45, T_LOGIN + 0.75, (T_PIECE, push(CARDS_SHOT, -0.02)), (T_LOGIN + 0.75, push(CARDS_SHOT, 0.05))),
    shot(T_LOGIN + 0.75, S[11] - 0.05, (T_LOGIN, push(ON_PANEL, 0.0)), (S[11], push(ON_PANEL, 0.06))),
    shot(S[11] - 0.05, S[12] - 0.05, (S[11], push(ON_CHAT, -0.08)), (S[12], push(ON_CHAT, 0.12))),
    shot(S[12] - 0.05, S[13] - 0.05, (S[12], push(ON_PANEL, -0.06)), (S[13], push(ON_PANEL, 0.08))),
    shot(S[13] - 0.05, T_ACCESS + 0.9, (S[13], close(ON_TARA, 0.3)), (T_ACCESS + 0.9, close(ON_TARA, 0.45))),
    shot(T_ACCESS + 0.9, S[14] - 0.05, (T_ACCESS, push(CARDS_SHOT, -0.02)), (S[14], push(CARDS_SHOT, 0.05))),
    shot(S[14] - 0.05, T_CHECK + 0.3, (S[14], push(OVER, 0.02)), (T_CHECK, push(OVER, 0.06))),
    shot(T_CHECK + 0.3, T_SLOWER - 0.3, (T_CHECK, push(ON_CHAT, -0.04)), (T_SLOWER, push(ON_CHAT, 0.06))),
    shot(T_SLOWER - 0.3, END + 1, (T_SLOWER, push(WIDE, 0.10)), (END, push(WIDE, -0.04))),
]
COVER_SHOT = ((-0.05, -2.85, 2.10), (-0.05, 0.76, 2.36), 27, 6.3, (-0.05, -0.3, 1.6))


def camera(t):
    for start, end, keys in SHOTS:
        if start <= t < end:
            loc = Vector(track(t, [(k, p[0]) for k, p in keys]))
            at = Vector(track(t, [(k, p[1]) for k, p in keys]))
            lens = track(t, [(k, p[2]) for k, p in keys])
            stop = track(t, [(k, p[3]) for k, p in keys])
            focus = Vector(track(t, [(k, tuple(p[4])) for k, p in keys]))
            loc += Vector((0.002 * math.sin(t * 0.9), 0, 0.0015 * math.sin(t * 1.3 + 1)))
            return loc, at, lens, stop, focus
    raise ValueError(t)


def place(frame):
    t = frame / FPS
    scene.frame_set(frame)
    pose_tara(t, frame)
    pose_ravi(t, frame)
    desk(t)
    screen(frame)
    room(t)
    loc, at, lens, stop, focus = camera(t)
    if os.environ.get("COVER"):
        loc, at, lens, stop, focus = (Vector(v) if isinstance(v, tuple) else v for v in COVER_SHOT)
    O.aim(loc, at, lens, stop, focus)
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
