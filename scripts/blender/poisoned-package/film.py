"""VR71, Microsoft's own package stole my keys: the night office, animated to the voice.

Built on VR70's room, editor and terminal (`scripts/blender/leaked-password/desk.py`),
with VR70's commit tracks hidden. What happens:

- Frame 0: Tara runs plain `python -c "print(1)"` and the outgoing panel on her
  screen fires. On the desk, a copy of her keyring flies into the mail slot
  every time Python starts. The keys are the one orange thing.
- "It hid a one-line file": her installed packages, with `agent_framework_meta.pth`
  lit, and its one line at the largest size in the film. On the desk, the
  slip inside the agent-framework box's lid flips open on every start.
- "Uninstalling won't bring back what it sent": `pip uninstall` fires it one
  last time, then nothing; the box leaves the shelf, the keys are already gone.
- "Thirty-one minutes": the poisoned version's window on a timeline, her
  install inside it.
- "My lockfile pins the exact version and hash": the lockfile line, and pip
  refusing a file whose hash doesn't match.
- "Change every secret": the old keys grey out and new ones replace them.

Timing truth is the voice: `<audio>/take-map.json`, `captions/take.json`,
`master/take.wav`. Measured behaviour is `runs/pth-01.json`; the incident's
times and versions are credited to the reports.

Rules this file keeps:
- Text a viewer has to read is in focus, and never sits behind the caption.
- Eyes act. Nobody's eyes are shut for longer than a blink.
- Paws stay off faces.

Usage:
    FIRST=0 LAST=1450 /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup \\
        -P scripts/blender/poisoned-package/film.py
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

Wd = D.Wd
O = D.O
plushie = O.plushie
ROOT = D.ROOT
EPISODE = os.path.join(D.ROOT, "curriculum/vertical/71-poisoned-package")
AUDIO = os.environ.get("AUDIO_DIR", os.path.join(EPISODE, "audio"))
OUT = os.environ.get("OUT", os.path.join(ROOT, "out/vr71/office"))
FPS = 24
RUN = json.load(open(os.path.join(EPISODE, "runs", "pth-01.json")))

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


def stem_end(n):
    return TAKE[n - 1]["endS"]


END = stem_end(14) + 1.6


# Voice -----------------------------------------------------------------------


def speaker_at(t):
    for row in TAKE:
        if row["startS"] <= t < row["endS"] + 0.08:
            return row["speaker"]
    return None


def load_envelopes():
    total = int(END * FPS) + 2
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
            rise = 0.75 if values[i] > smooth[i - 1] else 0.42
            smooth[i] = smooth[i - 1] + (values[i] - smooth[i - 1]) * rise
        env[who] = smooth
    return env


def load_shapes():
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


# Beats -----------------------------------------------------------------------

T_STEAL = W("stealing", S[1])
T_HANDS = W("hands", S[2])
T_SENDS = W("sends", S[2])
T_HID = W("hid", S[4])
T_LINE = W("oneline", S[4])
T_TESTS = W("tests", S[5])
T_PIP = W("pip", S[5])
T_TOKENS = W("tokens", S[6])
T_ENV = W("env", S[6])
T_CI = W("ci", S[7])
T_GONE = W("gone", S[8])
T_UNINSTALL = W("uninstalling", S[8])
T_MICROSOFT = W("microsoft", S[9])
T_PUBLISHING = W("publishing", S[10])
T_31 = W("thirtyone", S[10])
T_ELEVEN = W("eleven", S[11])
T_CLEAN = W("clean", S[11])
T_LOCKFILE = W("lockfile", S[12])
T_HASH = W("hash", S[12])
T_CHECKED = W("checked", S[12])
T_CHANGE = W("change", S[13])
T_PIN = W("pin", S[13])
T_PURPOSE = W("purpose", S[14])

TARA = RUN["tara"]
assert TARA["version"] == "1.26.1" and TARA["fires_on_3_starts"] == 3
assert RUN["ravi"]["version"] == "1.26.0" and RUN["ravi"]["fires_on_2_starts"] == 0
assert RUN["uninstall"]["sent_by_uninstall_itself"] == 1 and RUN["uninstall"]["sent_after_uninstall"] == 0
assert "DO NOT MATCH" in RUN["tampered_same_version"]
PTH_FILE, PTH_LINE = TARA["pth_file"], TARA["pth_line"]
NAMES = TARA["names_sent"]
CLEAN_SHA = RUN["wheels"]["1.26.0"]

# Every Python start that sends: a copy of her keyring flies into the slot.
RUN1 = (0.10, 0.55)  # her first python -c "print(1)", typed
RUN2 = (1.55, 2.05)  # and again, to be sure
T_UNINSTALL_CMD = (S[8] + 0.25, S[8] + 1.05)
SENDS = [RUN1[1] + 0.15, RUN2[1] + 0.15, T_UNINSTALL_CMD[1] + 0.2]
T_BOX_GONE = T_UNINSTALL_CMD[1] + 0.9
T_AFTER = (T_UNINSTALL_CMD[1] + 1.3, T_UNINSTALL_CMD[1] + 1.9)  # python -c "print(1)" after: nothing
T_NEW_KEYS = T_CHANGE + 0.6

# The screen ---------------------------------------------------------------------

D.PASSWORD = "\x00never"  # VR70 coloured its password; this film colours explicitly
WHITE, DIM, GREEN, ORANGE = D.WHITE, D.DIM, D.GREEN, D.ORANGE
SW, SH, SZ = D.SW, D.SH, D.SZ
X0 = -SW / 2 + 0.10

# Her installed packages: the file tree shows site-packages.
D.FILES[:] = ["agent_framework", "numpy", "pytest", "requests", PTH_FILE, "agent_framework_meta.py"]


def typed(body, start, end, t):
    if t < start:
        return None
    n = int(len(body) * ease(t, start, end) + 0.999) if t < end else len(body)
    return body[:n]


SCROLLBACK = [("$ pip install agent-framework", WHITE), (f"   {TARA['install']}", DIM)]
SCRIPT = [
    ('$ python -c "print(1)"', *RUN1, WHITE, True),
    ("1", RUN1[1] + 0.05, RUN1[1] + 0.05, WHITE, False),
    ('$ python -c "print(1)"', *RUN2, WHITE, True),
    ("1", RUN2[1] + 0.05, RUN2[1] + 0.05, WHITE, False),
    ("$ pip uninstall agent-framework", *T_UNINSTALL_CMD, WHITE, True),
    ("   Successfully uninstalled agent-framework-1.26.1", T_UNINSTALL_CMD[1] + 0.25, 0, DIM, False),
    ('$ python -c "print(1)"', *T_AFTER, WHITE, True),
    ("1", T_AFTER[1] + 0.05, 0, WHITE, False),
]


def terminal_rows(t):
    rows, cursor = list(SCROLLBACK), False
    for body, a, b, color, cmd in SCRIPT:
        shown = typed(body, a, b, t) if cmd else (body if t >= a else None)
        if shown is None:
            break
        rows.append((shown, color))
        cursor = cmd and t < b + 0.3
    return rows, cursor


# The outgoing panel, top right of her screen: one row per send, lit as it goes.
OUT_ROWS = [D.text(f"out {i}", 0.046) for i in range(3)]
OUT_HEAD = D.text("out head", 0.046)
OUT_X, OUT_Z = SW / 2 - 0.70, SZ + SH / 2 - 0.10


def outgoing(t):
    sent = [s for s in SENDS if t >= s]
    if not sent:
        OUT_HEAD.show("outgoing: none", OUT_X, OUT_Z, DIM, 2.2, 0.046)
        return
    flash = max(pulse(t, s, 0.6) for s in SENDS)
    OUT_HEAD.show("outgoing:", OUT_X, OUT_Z, ORANGE, 3.0 + 3.0 * flash, 0.046)
    for i, s in enumerate(sent[-3:]):
        OUT_ROWS[i].show("python -> outside server", OUT_X, OUT_Z - 0.065 * (i + 1), ORANGE, 2.6 + 2.0 * pulse(t, s, 0.6), 0.042)


def screen(t):
    D.clear_screen()
    insert = next((name for a, b, name in INSERTS if a <= t < b), None)
    if insert:
        D.INSERT_BG.hide_render = False
        {"pth": pth_insert, "starts": starts_insert, "names": names_insert, "timeline": timeline_insert,
         "lock": lock_insert}[insert](t)
        return
    tree = {f: "normal" for f in D.FILES}
    tree[PTH_FILE] = "secret"
    tree["agent_framework_meta.py"] = "secret"
    if t >= T_BOX_GONE:
        for f in ("agent_framework", PTH_FILE, "agent_framework_meta.py"):
            tree[f] = "hidden"
    D.editor("site-packages", ["agent_framework  1.26.1"] if t < T_BOX_GONE else ["agent_framework removed"], tree)
    rows, cursor = terminal_rows(t)
    D.terminal(rows, typing=cursor)
    outgoing(t)


def pth_insert(t):
    """The one-line file, at the largest size in the film."""
    a = ease(t, S[4] + 0.1, S[4] + 0.4)
    D.NOTE[0].show("site-packages/", X0, SZ + 0.34, DIM, 2.6, 0.060, a)
    D.BIG[0].show(PTH_FILE, X0, SZ + 0.22, ORANGE, 4.2, 0.085, a)
    k = ease(t, T_LINE - 0.1, T_LINE + 0.3)
    pop = 1 + 0.08 * pulse(t, T_LINE + 0.2, 0.5)
    D.BIG[1].show(PTH_LINE, X0, SZ - 0.05, WHITE, 4.8 * pop, 0.135 * pop, k)
    j = ease(t, T_LINE + 1.0, T_LINE + 1.4)
    D.NOTE[1].show("Python runs this line every time it starts", X0, SZ - 0.26, WHITE, 3.0, 0.060, j)


STARTS = ['python -c "print(1)"', "pip --version", 'python -c "import json"']


def starts_insert(t):
    """What fires it, measured in the sandbox: every start, 3 of 3."""
    D.NOTE[0].show("each start, in our sandbox:", X0, SZ + 0.34, DIM, 2.6, 0.058)
    times = (S[5] + 0.2, T_TESTS, T_PIP)
    for i, (cmd, at) in enumerate(zip(STARTS, times)):
        k = ease(t, at - 0.05, at + 0.25)
        if k > 0.02:
            D.TERM[i].show(f"$ {cmd}", X0, SZ + 0.20 - 0.17 * i, WHITE, 3.2, 0.082, k)
            D.EDIT[i].show("sent", X0 + 1.48, SZ + 0.20 - 0.17 * i, ORANGE, 4.0 + 2.0 * pulse(t, at, 0.5), 0.082, k)
    j = ease(t, T_PIP + 0.6, T_PIP + 1.0)
    D.BIG[0].show(f"{TARA['fires_on_3_starts']} of 3", X0, SZ - 0.34, ORANGE, 4.6, 0.14, j)


def names_insert(t):
    """What it sent: the names our harmless copy reported, never the values."""
    D.NOTE[0].show("it sent, every time:", X0, SZ + 0.34, DIM, 2.6, 0.058)
    for i, name in enumerate(NAMES):
        k = ease(t, T_TOKENS - 0.6 + 0.35 * i, T_TOKENS - 0.3 + 0.35 * i)
        D.BIG[i].show(name, X0, SZ + 0.17 - 0.16 * i, ORANGE, 4.6, 0.110, k)
    j = ease(t, T_ENV - 0.1, T_ENV + 0.3)
    D.TERM[0].show("+ .env, ~/.azure, .git-credentials, cloud tokens", X0, SZ - 0.33, WHITE, 3.0, 0.050, j)
    D.NOTE[1].show("the real 1.26.1 (Aikido, StepSecurity)", X0, SZ - 0.42, DIM, 2.4, 0.040, j)


def timeline_insert(t):
    """The poisoned version's 31 minutes on PyPI, and her install inside them."""
    a = ease(t, S[10] + 0.1, S[10] + 0.4)
    D.NOTE[0].show("agent-framework 1.26.1 on PyPI, 17 Nov 2026", X0, SZ + 0.34, WHITE, 3.0, 0.056, a)
    k = ease(t, S[10] + 0.5, T_31 + 0.2)
    WIN.show(-0.62, SZ + 0.05, 1.24 * k, 0.12, ORANGE, 3.6)
    TRACK.show(-0.86, SZ + 0.05, 1.72, 0.03, "#2A3150", 1.0)
    D.TERM[0].show("20:35", -0.62 - 0.07, SZ - 0.07, WHITE, 3.2, 0.060, a)
    D.TERM[1].show("21:06", 0.62 - 0.07, SZ - 0.07, WHITE, 3.2, 0.060, k)
    pop = 1 + 0.08 * pulse(t, T_31 + 0.1, 0.5)
    D.BIG[0].show("31 minutes", -0.20, SZ + 0.22, ORANGE, 4.8 * pop, 0.10 * pop, ease(t, T_31 - 0.1, T_31 + 0.2))
    m = ease(t, T_ELEVEN - 0.1, T_ELEVEN + 0.3)
    if m > 0.02:
        x = -0.62 + 1.24 * 11 / 31
        MARK.show(x - 0.006, SZ + 0.05, 0.012, 0.26, WHITE, 3.0)
        D.BIG[1].show("Tara, 20:46", x - 0.20, SZ - 0.20, WHITE, 3.4, 0.070, m)
    D.NOTE[2].show("times: StepSecurity", X0, SZ - 0.44, DIM, 2.4, 0.040, a)


def lock_insert(t):
    """Ravi's lockfile, and pip refusing a file that isn't the one he checked."""
    a = ease(t, S[12] + 0.05, S[12] + 0.35)
    D.NOTE[0].show("requirements.lock", X0, SZ + 0.34, DIM, 2.6, 0.058, a)
    D.BIG[0].show("agent-framework==1.26.0", X0, SZ + 0.20, WHITE, 4.6, 0.105, a)
    k = ease(t, T_HASH - 0.1, T_HASH + 0.3)
    D.TERM[0].show(f"--hash=sha256:{CLEAN_SHA[:24]}...", X0, SZ + 0.07, WHITE, 3.2, 0.060, k)
    j = ease(t, T_CHECKED - 0.2, T_CHECKED + 0.2)
    D.NOTE[1].show("a different file, same version number:", X0, SZ - 0.12, DIM, 2.6, 0.050, j)
    D.BIG[1].show("ERROR: THESE PACKAGES DO NOT", X0, SZ - 0.24, ORANGE, 4.0, 0.070, j)
    D.BIG[2].show("MATCH THE HASHES", X0, SZ - 0.34, ORANGE, 4.0, 0.070, j)


class Bar:
    def __init__(self, name, color, depth=0.0015):
        self.mat, self.shader = D.glow(f"vr71 {name}", color, 1.0)
        self.depth = depth
        self.obj = D.box(f"vr71 {name}", (0, D.Y_TEXT + depth, 0), (1, 0.0005, 1), self.mat, 0)

    def show(self, x, z, w, h, color, strength):
        self.obj.hide_render = w <= 0.002
        self.obj.location = (x + w / 2, D.Y_TEXT + self.depth, z)
        self.obj.scale = (max(w, 0.001), 1, h)
        O.paint(self.shader, color, strength)

    def hide(self):
        self.obj.hide_render = True


WIN, TRACK, MARK = Bar("window", ORANGE, 0.0015), Bar("track", "#2A3150", 0.0030), Bar("mark", WHITE, 0.0008)
_clear = D.clear_screen


def _clear_all():
    _clear()
    for b in (WIN, TRACK, MARK):
        b.hide()


D.clear_screen = _clear_all

# The desk -----------------------------------------------------------------------

HIDE = ("track", "rail", "commit", "block", "card", "hash", "link", "main flag", "flag")
for o in bpy.data.objects:
    if o.name.startswith(HIDE):
        o.hide_render = True
        for c in o.children_recursive:
            c.hide_render = True

DZ = O.DESK_Z
material, box, cylinder, glow = D.material, D.box, D.cylinder, D.glow
CARD = [material(f"carton {i}", c, 0.8) for i, c in enumerate(("#C9A27A", "#B98F68", "#D4B48C", "#BF9670", "#C7A07C"))]
TAPE = material("carton tape", "#E8DDC6", 0.5)
INK = material("carton ink", "#2A2220", 0.6)
SHELF_Y = -0.98
BOXES = []
for i, name in enumerate(("numpy", "requests", "agent-framework", "pytest", "flask")):
    x = -0.26 + 0.13 * i
    root = O.empty(f"pkg {name}", (x, SHELF_Y, DZ))
    box(f"pkg body {name}", (0, 0, 0.045), (0.11, 0.10, 0.09), CARD[i], 0.006, parent=root)
    box(f"pkg tape {name}", (0, 0, 0.0905), (0.11, 0.022, 0.002), TAPE, 0, parent=root)
    O.label(f"pkg label {name}", name, (0, -0.051, 0.045), 0.014, INK, O.SANS, "CENTER", root)
    BOXES.append(root)
POISON = BOXES[2]
LID = O.empty("pkg lid", (0, 0.05, 0.09), POISON)
box("pkg lid flap", (0, -0.05, 0.003), (0.11, 0.10, 0.006), CARD[2], 0.004, parent=LID)
SLIP_MAT, SLIP_SHADER = glow("slip", "#F4EFE2", 0.4)
SLIP = box("pkg slip", (0, -0.05, -0.002), (0.08, 0.05, 0.002), SLIP_MAT, 0, parent=LID)
O.label("pkg slip line", PTH_LINE, (0, -0.05, -0.0035), 0.0045, INK, O.MONO, "CENTER", LID, rot=(math.pi, 0, 0))

# Her keyring, by her keyboard: three keys, the one orange thing on the desk.
KEY_GOLD = material("key metal", "#C9CED8", 0.3, 0.8)
RING = O.empty("keyring", (-0.12, -1.20, DZ + 0.004))
RING.scale = (1.35, 1.35, 1.35)
cylinder("ring", (0, 0, 0.002), 0.030, 0.004, KEY_GOLD, parent=RING, vertices=24)
KEY_MATS = []


def key_set(name, parent):
    keys = []
    for j in range(3):
        mat, shader = glow(f"{name} key {j}", ORANGE, 2.6)
        KEY_MATS.append(shader)
        k = O.empty(f"{name} key {j}", (0, 0, 0), parent)
        k.rotation_euler = (0, 0, -0.5 + 0.5 * j)
        box(f"{name} key blade {j}", (0.062, 0, 0.004), (0.070, 0.016, 0.005), mat, 0.002, parent=k)
        for tooth in range(3):
            box(f"{name} key tooth {j}", (0.072 + 0.016 * tooth, -0.011, 0.004), (0.008, 0.008 + 0.004 * (tooth % 2), 0.005), mat, 0.001,
                parent=k)
        cylinder(f"{name} key head {j}", (0.010, 0, 0.004), 0.024, 0.006, mat, parent=k, vertices=24)
        cylinder(f"{name} key hole {j}", (0.004, 0, 0.0045), 0.007, 0.0075, KEY_GOLD, parent=k, vertices=16)
        keys.append((k, shader))
    return keys


KEYS = key_set("own", RING)
COPIES = []
for n in range(len(SENDS)):
    root = O.empty(f"copy {n}", (0, 0, 0))
    COPIES.append((root, key_set(f"copy {n}", root)))
NEW_RING = O.empty("new keys", (-0.12, -1.20, DZ + 0.006))
NEW_RING.scale = (1.35, 1.35, 1.35)
NEW_KEYS = key_set("new", NEW_RING)

# The mail slot at Ravi's end: where every copy goes.
SLOT = O.empty("mail slot", (0.20, -0.80, DZ))
box("slot box", (0, 0, 0.07), (0.16, 0.12, 0.14), material("slot box", "#2B2F3A", 0.4, 0.3), 0.01, parent=SLOT)
box("slot mouth", (0, -0.061, 0.10), (0.10, 0.004, 0.018), material("slot mouth", "#07080C", 0.6), 0.002, parent=SLOT)
O.label("slot label", "OUT", (0, -0.063, 0.045), 0.026, material("slot ink", "#E8E4DA", 0.5), O.SANS, "CENTER", SLOT)
SLOT_AT = Vector((0.20, -0.865, DZ + 0.10))


def desk(t):
    # The lid flips open on every start, then settles.
    flap = max([pulse(t, s - 0.05, 0.7) for s in SENDS] + [ease(t, T_LINE + 2.1, T_LINE + 2.6) * (1 - ease(t, S[5] - 0.3, S[5]))])
    LID.rotation_euler = (-1.9 * flap, 0, 0)
    O.paint(SLIP_SHADER, "#F4EFE2", 0.4 + 2.0 * flap)
    # Uninstalled: the box lifts off the shelf and away.
    g = ease(t, T_BOX_GONE - 0.3, T_BOX_GONE + 0.5)
    POISON.location = (0.0, SHELF_Y - 0.0 - 0.0 * g, DZ + 0.35 * g)
    POISON.scale = (max(0.001, 1 - g),) * 3
    for o in [POISON, *POISON.children_recursive]:
        o.hide_render = g > 0.98
    # Each send: a copy of the keys lifts off the ring and flies into the slot.
    for n, (root, keys) in enumerate(COPIES):
        s = SENDS[n]
        k = ease(t, s, s + 0.9)
        live = s <= t < s + 0.9
        p = Vector(RING.location).lerp(SLOT_AT, k)
        p.z += 0.22 * math.sin(math.pi * k)
        root.location = p
        root.scale = ((1 - 0.6 * k) * 1.35,) * 3
        for o in [root, *root.children_recursive]:
            o.hide_render = not live
    # New secrets: the old keys go grey, the new ones drop onto the ring.
    old = ease(t, T_CHANGE, T_CHANGE + 0.6)
    for k_, shader in KEYS:
        O.paint(shader, ORANGE if old < 0.5 else "#6E6A66", 2.6 * (1 - old) + 0.1 * old)
    n = ease(t, T_NEW_KEYS, T_NEW_KEYS + 0.5)
    NEW_RING.location = (-0.12 + 0.10, -1.20, DZ + 0.006 + 0.12 * (1 - n))
    for o in [NEW_RING, *NEW_RING.children_recursive]:
        o.hide_render = n < 0.02
    for k_, shader in NEW_KEYS:
        O.paint(shader, "#E8E4DA", 1.4)


# Tara ------------------------------------------------------------------------

TO_RAVI = 0.46
AT_RAVI, AT_SCREEN, AT_DESK = (0.55, 0.02), (0.05, 0.85), (0.25, -0.75)
K_L, K_R = (-0.44, -0.66, 1.36), (-0.62, -0.66, 1.36)
UP_L, UP_R = (-0.40, -0.56, 1.50), (-0.64, -0.56, 1.50)  # off the keyboard, at chest height
TYPING = [RUN1, RUN2]

tara_turn = [
    (0, 0.10), (S[2], 0.12), (S[2] + 0.4, TO_RAVI), (S[4] + 0.5, 0.15), (S[5], TO_RAVI), (S[6] + 0.4, 0.15), (S[7], TO_RAVI),
    (S[8] + 0.4, 0.12), (S[9], TO_RAVI), (S[10] + 0.4, 0.12), (S[11], TO_RAVI), (S[12] + 0.4, 0.15), (S[13], TO_RAVI), (END, TO_RAVI),
]
tara_look = [
    (0, AT_SCREEN), (S[2] + 0.4, AT_RAVI), (S[4] + 0.5, AT_SCREEN), (S[5], AT_RAVI), (S[6] + 0.4, AT_DESK), (S[7], AT_RAVI),
    (S[8] + 0.4, AT_SCREEN), (S[9], AT_RAVI), (S[10] + 0.4, AT_SCREEN), (S[11], AT_RAVI), (S[12] + 0.4, AT_SCREEN),
    (S[13], AT_RAVI), (END, AT_RAVI),
]
tara_lid = [(0, 0.0), (S[9], 0.15), (S[10], 0.05), (S[13], 0.20), (END, 0.10)]
tara_smile = [(0, -0.65), (S[3], -0.5), (S[5], -0.6), (S[7], -0.8), (S[9], -0.55), (S[11], -0.4), (S[13], -0.2), (S[14], 0.2),
              (END, 0.45)]
tara_wide = [(0, 1.0), (S[2], 0.7), (S[3], 0.5), (S[5], 0.7), (S[6], 0.8), (S[7], 1.0), (S[8], 0.8), (S[9], 0.6), (S[11], 0.9),
             (S[12], 0.4), (S[13], 0.3), (END, 0.1)]
tara_worry = [(0, 1.0), (S[3], 0.8), (S[7], 1.0), (S[9], 0.9), (S[11], 0.6), (S[12], 0.4), (S[13], 0.5), (S[14], 0.2), (END, 0.0)]
tara_lean = [(0, 0.10), (S[2], 0.0), (S[3], -0.04), (S[5], 0.06), (S[7], -0.06), (S[9], 0.04), (S[11], 0.06), (S[13], 0.0),
             (END, 0.04)]


def typing(t):
    for a, b in TYPING:
        if a - 0.1 <= t < b + 0.1:
            return 1.0
    return 0.0


def pose_tara(t, f):
    jaw = ENV["tara"][f]
    gasp = pulse(t, SENDS[0], 0.45) + pulse(t, S[7], 0.45) + pulse(t, T_ELEVEN, 0.5)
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
        blush=1.0 + 0.3 * ease(t, S[7], S[8]) * (1 - ease(t, S[12], S[13])),
    )
    # Typing in frame 0; paws up off the keys on "hands off"; back down later.
    up = ease(t, T_HANDS - 0.15, T_HANDS + 0.3) * (1 - ease(t, S[4] + 0.5, S[4] + 1.2))
    k = typing(t)
    tap_l = 0.010 * max(0.0, math.sin(t * 23.0)) * k
    tap_r = 0.010 * max(0.0, math.sin(t * 23.0 + 2.1)) * k
    left = Vector(K_L).lerp(Vector(UP_L), up) + Vector((0, 0, tap_l))
    right = Vector(K_R).lerp(Vector(UP_R), up) + Vector((0, 0, tap_r))
    plushie.set_arm(tara, "L", left)
    plushie.set_arm(tara, "R", right)
    lag = 0.14
    sway = (track(t, tara_turn) - track(t - lag, tara_turn)) * 0.9
    nod = (track(t, tara_lean) - track(t - lag, tara_lean)) * 2.4
    O.SPROUT.rotation_euler = (max(-0.7, min(0.7, nod)) + 0.04 * math.sin(t * 2.3), max(-0.8, min(0.8, -sway)) + 0.05 * math.sin(t * 1.7 + 1), 0)
    O.ENTER.location = O.ENTER_HOME + Vector((0, 0, -0.008 * sum(pulse(t, b - 0.2, 0.18) for _, b in TYPING)))


# Ravi ------------------------------------------------------------------------

TO_TARA = -0.46
AT_TARA = (-0.55, 0.0)
R_DESK_L, R_DESK_R = (0.86, -0.54, 1.36), (0.40, -0.54, 1.36)
R_STOP = (0.10, -0.72, 1.40)  # palm out toward her, low over the desk: stop
R_OPEN = (0.20, -0.60, 1.44)

ravi_turn = [(0, TO_TARA), (S[4] + 0.6, -0.10), (S[5], TO_TARA), (S[10] + 0.6, -0.10), (S[11], TO_TARA), (END, TO_TARA)]
ravi_look = [(0, AT_TARA), (S[4] + 0.6, (0.0, 0.85)), (S[5], AT_TARA), (S[10] + 0.6, (0.0, 0.85)), (S[11], AT_TARA), (END, AT_TARA)]
ravi_smile = [(0, -0.15), (S[4], -0.25), (S[8], -0.3), (S[10], -0.15), (S[12], 0.15), (S[14], 0.45), (END, 0.6)]
ravi_lid = [(0, 0.10), (S[6], 0.22), (S[7], 0.12), (END, 0.12)]
ravi_lean = [(0, 0.04), (S[2], 0.12), (S[3], 0.06), (S[4], 0.10), (S[8], 0.08), (S[12], 0.10), (S[14], 0.05), (END, 0.03)]
ravi_arm_r = [
    (0, R_DESK_R), (S[2] - 0.1, R_DESK_R), (S[2] + 0.25, R_STOP), (S[3] - 0.2, R_STOP), (S[3] + 0.2, R_DESK_R),
    (S[12] + 0.2, R_DESK_R), (S[12] + 0.6, R_OPEN), (S[13] - 0.2, R_OPEN), (S[13] + 0.2, R_DESK_R),
    (S[14] + 0.2, R_DESK_R), (S[14] + 0.6, R_OPEN), (END - 0.6, R_OPEN), (END, R_DESK_R),
]


def pose_ravi(t, f):
    jaw = ENV["ravi"][f]
    alarm = ease(t, S[1] + 0.3, S[1] + 0.6) * (1 - ease(t, S[3], S[3] + 0.5))
    plushie.set_face(
        ravi,
        turn=track(t, ravi_turn),
        lean=track(t, ravi_lean),
        tilt=0.05 * math.sin(t * 0.8),
        squash=0.010 * math.sin(t * 1.3 + 1),
        wide=0.6 * alarm + 0.3 * pulse(t, S[7], 0.8),
        lid=track(t, ravi_lid) * (1 - alarm),
        squint=0.35 * max(0.0, track(t, ravi_smile) - 0.45),
        look=track(t, ravi_look),
        brow_up=0.15 + 0.4 * alarm,
        brow_tilt=0.3 * ease(t, S[6], S[6] + 0.4) * (1 - ease(t, S[11], S[11] + 0.6)),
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


TARA_EYES = (-0.48, -0.30, 1.67)
SCREEN_AT = (-0.05, O.FACE_Y, 2.50)
OPEN = ((-0.05, -2.45, 2.36), (-0.05, O.FACE_Y, 2.34), 29, 6.3, SCREEN_AT)
ON_TARA = ((1.55, -2.15, 2.30), (-0.52, -0.10, 1.48), 55, 2.0, TARA_EYES)
INSERT = ((-0.05, -2.3, 2.50), SCREEN_AT, 31, 6.3, SCREEN_AT)
OVER = ((0.06, -2.05, 2.42), (0.06, -0.92, 1.60), 25, 8.0, (0.06, -1.0, DZ + 0.04))
# Steep over the desk: the keyring, the boxes and the slot, nobody's face.
DESK = ((0.03, -1.62, 2.62), (0.03, -1.00, DZ), 40, 5.0, (0.03, -1.0, DZ + 0.05))
BOX = ((0.02, -1.55, 1.80), (0.0, -0.98, DZ + 0.06), 46, 3.5, (0.0, -0.98, DZ + 0.08))

SHOTS = [
    shot(0.0, RUN2[1] - 0.25, (0.0, push(OPEN, 0.0)), (RUN2[1], push(OPEN, 0.06))),
    shot(RUN2[1] - 0.25, S[2] - 0.05, (RUN2[1], push(DESK, -0.02)), (S[2], push(DESK, 0.08))),
    shot(S[2] - 0.05, S[3] - 0.05, (S[2], push(OVER, 0.0)), (S[3], push(OVER, 0.10))),
    shot(S[3] - 0.05, S[4] - 0.05, (S[3], close(ON_TARA, 0.3)), (S[4], close(ON_TARA, 0.5))),
    shot(S[4] - 0.05, T_LINE + 2.0, (S[4], push(INSERT, -0.04)), (T_LINE + 2.0, push(INSERT, 0.10))),
    shot(T_LINE + 2.0, S[5] - 0.05, (T_LINE + 2.0, push(BOX, -0.02)), (S[5], push(BOX, 0.04))),
    shot(S[5] - 0.05, S[6] - 0.05, (S[5], push(INSERT, 0.0)), (S[6], push(INSERT, 0.10))),
    shot(S[6] - 0.05, T_TOKENS - 0.7, (S[6], push(DESK, -0.02)), (T_TOKENS, push(DESK, 0.06))),
    shot(T_TOKENS - 0.7, S[7] - 0.05, (T_TOKENS, push(INSERT, 0.0)), (S[7], push(INSERT, 0.10))),
    shot(S[7] - 0.05, S[8] - 0.05, (S[7], close(ON_TARA, 0.4)), (S[8], close(ON_TARA, 0.6))),
    shot(S[8] - 0.05, T_UNINSTALL_CMD[1] + 0.05, (S[8], push(OPEN, 0.04)), (T_UNINSTALL_CMD[1], push(OPEN, 0.10))),
    shot(T_UNINSTALL_CMD[1] + 0.05, S[9] - 0.05, (T_UNINSTALL_CMD[1], push(DESK, 0.0)), (S[9], push(DESK, 0.06))),
    shot(S[9] - 0.05, S[10] - 0.05, (S[9], push(OVER, 0.0)), (S[10], push(OVER, 0.10))),
    shot(S[10] - 0.05, T_CLEAN - 0.4, (S[10], push(INSERT, -0.04)), (T_CLEAN, push(INSERT, 0.10))),
    shot(T_CLEAN - 0.4, S[12] - 0.05, (T_CLEAN, push(OVER, 0.02)), (S[12], push(OVER, 0.08))),
    shot(S[12] - 0.05, S[13] - 0.05, (S[12], push(INSERT, 0.0)), (S[13], push(INSERT, 0.10))),
    shot(S[13] - 0.05, T_CHANGE + 0.2, (S[13], close(ON_TARA, 0.3)), (T_CHANGE, close(ON_TARA, 0.4))),
    shot(T_CHANGE + 0.2, S[14] - 0.05, (T_CHANGE, push(DESK, 0.0)), (S[14], push(DESK, 0.06))),
    shot(S[14] - 0.05, END + 1, (S[14], push(OVER, 0.04)), (END, push(OVER, -0.06))),
]
COVER_SHOT = ((-0.05, -2.85, 2.10), (-0.05, 0.76, 2.36), 27, 6.3, (-0.05, -0.3, 1.6))
# Which insert each INSERT shot shows.
_names = iter(["pth", "starts", "names", "timeline", "lock"])
INSERTS = [(a, b, next(_names)) for a, b, keys in SHOTS if keys[0][1][2] == INSERT[2]]
assert len(INSERTS) == 5, INSERTS
def camera(t):
    for start, end, keys in SHOTS:
        if start <= t < end:
            loc = Vector(track(t, [(k, p[0]) for k, p in keys]))
            at = Vector(track(t, [(k, p[1]) for k, p in keys]))
            lens = track(t, [(k, p[2]) for k, p in keys])
            stop = track(t, [(k, p[3]) for k, p in keys])
            focus = Vector(track(t, [(k, tuple(p[4])) for k, p in keys]))
            loc += Vector((0.003 * math.sin(t * 0.9), 0, 0.002 * math.sin(t * 1.3 + 1)))
            return loc, at, lens, stop, focus
    raise ValueError(t)


def place(frame):
    t = frame / FPS
    scene.frame_set(frame)
    pose_tara(t, frame)
    pose_ravi(t, frame)
    desk(t)
    screen(t)
    room(t)
    loc, at, lens, stop, focus = camera(t)
    # In the shot over both of them only the bottom edge of the screen shows,
    # and terminal lines cut off by the frame read as a mistake: keep it dark.
    if abs(lens - OVER[2]) < 1e-6 and not os.environ.get("COVER"):
        D.clear_screen()
    if os.environ.get("COVER"):
        loc, at, lens, stop, focus = (Vector(v) if isinstance(v, tuple) else v for v in COVER_SHOT)
    O.aim(loc, at, lens, stop, focus)
    bpy.context.view_layer.update()


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print("END", END, "FRAMES", int(END * FPS), flush=True)
    if os.environ.get("FRAMES"):
        frames = [int(v) for v in os.environ["FRAMES"].split(",") if v]
    else:
        frames = range(int(os.environ.get("FIRST", "0")), int(os.environ.get("LAST", str(int(END * FPS)))) + 1)
    for f in frames:
        place(f)
        scene.render.filepath = os.path.join(OUT, f"f{f:04d}.png")
        bpy.ops.render.render(write_still=True)
