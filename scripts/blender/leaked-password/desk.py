"""VR70's world: the night office from VR68, with git drawn as git.

Built on `scripts/blender/six-minute/world.py`, so the room, the city through
the window, the cast and the keyboard are VR68's. VR68's receipt, lot, police
car, cash, controller and loading screen are hidden. What is new:

- The wall screen is Tara's editor: a file list, the open file, and a terminal
  under it. Every line on it is a real line from the measured run.
- Three tracks across the front of the desk, one per copy of the repository:
  Tara's laptop at the back by her keyboard, GitHub in the middle, Sam's
  laptop at the front.
  Each commit is a clear block standing on its track, holding one card per
  file in its snapshot and printed with its hash. The password lives in the
  `.env` card, the only orange thing on the desk.
- A `main` flag on each track's tip. Commits nothing points at any more slide
  off the track and grey, but keep their cards.

Usage, for look stills:
    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup \\
        -P scripts/blender/leaked-password/desk.py
"""
import json
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "six-minute"))
import world as Wd  # noqa: E402

O = Wd.O
box, cylinder, material, glossy, glow, blob = Wd.box, Wd.cylinder, Wd.material, Wd.glossy, Wd.glow, Wd.blob
ROOT = Wd.ROOT
OUT = os.environ.get("OUT", os.path.join(ROOT, "out/vr70/look"))
EPISODE = os.path.join(ROOT, "curriculum/vertical/70-leaked-password")
RUN = json.load(open(os.path.join(EPISODE, "runs", "leak-01.json")))
scene = O.scene
DESK_Z = O.DESK_Z
ORANGE = "#FF7A33"

# What VR68 left -----------------------------------------------------------------

HIDE = ("receipt", "roll ", "hero car", "tape", "lot", "bay ", "parked ", "police", "note ", "cash", "rebuild bg")
for o in bpy.data.objects:
    if o.name.startswith(HIDE):
        o.hide_render = True
Wd.SCAN.energy = 0
for o in [Wd.GAME, *Wd.GAME.children_recursive, Wd.PAD, *Wd.PAD.children_recursive]:
    o.hide_render = True
# Her keyboard comes in close, so her paws type where she sits.
O.KEYBOARD.location = (-0.74, -0.70, DESK_Z + 0.008)
O.KEYBOARD.rotation_euler = (0, 0, math.radians(4))
bpy.data.objects["sign"].location = (1.06, -0.62, DESK_Z)
O.DUCK.location = (1.36, -0.92, DESK_Z)
O.MUG.location = (1.62, -0.50, DESK_Z + 0.075)

# The hashes, from the run ------------------------------------------------------

LOG = [line.split(" ", 2) for line in RUN["fix"]["log"]]  # newest first
H = {msg: h for h, _, msg in LOG}
H_START, H_APP, H_DB = H["start project"], H["add app"], H["read db config from env"]
H_LEAK, H_REMOVE = RUN["frame0"]["leakCommit"], RUN["frame0"]["removeCommit"]
H_SQUASH, H_IGNORE = RUN["squash"]["squashCommit"], RUN["fix"]["ignoreCommit"]
PASSWORD, NEW_PASSWORD = RUN["password"], RUN["newPassword"]

SNAPSHOT = {
    H_START: ["README.md"],
    H_APP: ["README.md", "app.js"],
    H_DB: ["README.md", "app.js", "db.js"],
    H_LEAK: ["README.md", "app.js", "db.js", "login.js", ".env"],
    H_REMOVE: ["README.md", "app.js", "db.js", "login.js"],
    H_SQUASH: ["README.md", "app.js", "db.js", "login.js"],
    H_IGNORE: ["README.md", "app.js", "db.js", "login.js", ".gitignore"],
}

# The tracks --------------------------------------------------------------------

TRACK_Y = {"tara": -0.83, "github": -1.00, "sam": -1.17}
TRACK_X0, STEP = -0.42, 0.205  # slot 0's centre, and the distance between commits
TOP = DESK_Z + 0.010
RAIL = material("rail", "#BFC3CC", 0.28, 0.85)
RAIL_EDGE = material("rail edge", "#3A3D48", 0.5, 0.3)
PLATE = material("track plate", "#211C26", 0.6)
PLATE_INK, PLATE_SHADER = glow("track name", "#F2EDE2", 1.6)
TRACK_NAMES = {"tara": "TARA'S LAPTOP", "github": "GITHUB", "sam": "SAM'S LAPTOP"}
for who, y in TRACK_Y.items():
    box(f"track {who}", (0.03, y, DESK_Z + 0.004), (1.22, 0.11, 0.008), PLATE, 0.003)
    box(f"rail {who}", (0.03, y - 0.040, DESK_Z + 0.010), (1.18, 0.010, 0.006), RAIL, 0.002)
    box(f"rail {who}", (0.03, y + 0.040, DESK_Z + 0.010), (1.18, 0.010, 0.006), RAIL, 0.002)
    O.label(f"track name {who}", TRACK_NAMES[who], (-0.56, y - 0.056, DESK_Z + 0.0085), 0.026, PLATE_INK, O.SANS, "LEFT",
            rot=(math.radians(62), 0, 0))


def slot(k, who):
    return Vector((TRACK_X0 + k * STEP, TRACK_Y[who], TOP))


# A commit ----------------------------------------------------------------------

BW, BD, BH = 0.130, 0.085, 0.090  # block width, depth, height
CARD_COLORS = {"README.md": "#E9E4D6", "app.js": "#E8D9A8", "db.js": "#C9D3E6", "login.js": "#D6E6C9", ".gitignore": "#E6CFE3"}


class Commit:
    """A clear block on a track, a card per file inside, its hash on the front."""

    def __init__(self, name, sha, who, k):
        self.sha, self.who = sha, who
        self.root = O.empty(f"commit {name}", tuple(slot(k, who)))
        self.glass_mat, self.glass = glow(f"glass {name}", "#9FB2D9", 0.25)
        bsdf = self.glass_mat.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            bsdf.inputs["Base Color"].default_value = (0.55, 0.62, 0.78, 1)
            bsdf.inputs["Roughness"].default_value = 0.12
            bsdf.inputs["Alpha"].default_value = 0.26
        if hasattr(self.glass_mat, "surface_render_method"):
            self.glass_mat.surface_render_method = "BLENDED"
        box(f"block {name}", (0, 0, BH / 2), (BW, BD, BH), self.glass_mat, 0.010, parent=self.root)
        self.base_mat, self.base = glow(f"base {name}", "#2E3550", 0.4)
        box(f"block base {name}", (0, 0, 0.006), (BW + 0.006, BD + 0.006, 0.012), self.base_mat, 0.004, parent=self.root)
        self.ink_mat, self.ink = glow(f"hash {name}", "#F4F1EA", 2.2)
        self.hash = O.label(f"hash {name}", sha, (0, -BD / 2 - 0.002, 0.020), 0.024, self.ink_mat, O.MONO, "CENTER", self.root)
        self.cards = {}
        files = SNAPSHOT[sha]
        n = len(files)
        for i, f in enumerate(files):
            x = (i - (n - 1) / 2) * 0.020
            secret = f == ".env"
            mat, shader = glow(f"card {name} {f}", ORANGE if secret else CARD_COLORS.get(f, "#E9E4D6"), 5.0 if secret else 0.25)
            card = box(f"card {name} {f}", (x, 0.004, 0.058), (0.005 if secret else 0.004, 0.060, 0.090 if secret else 0.074), mat, 0.002, parent=self.root)
            self.cards[f] = (card, shader)
        self.dead = 0.0

    def place(self, at, tilt=0.0, show=1.0):
        self.root.location = tuple(at)
        self.root.rotation_euler = (0, 0, tilt)
        self.root.scale = (max(0.001, show),) * 3
        for o in self.root.children_recursive:
            o.hide_render = show < 0.02
        if show < 0.02:
            self.root.hide_render = True

    def grey(self, k):
        """k 0: a live commit; 1: nothing points at it any more."""
        O.paint(self.base, "#2E3550" if k < 0.5 else "#2A2A30", 0.4 * (1 - k) + 0.08 * k)
        O.paint(self.ink, "#F4F1EA" if k < 0.5 else "#8A8A90", 2.2 * (1 - k) + 0.7 * k)
        O.paint(self.glass, "#9FB2D9", 0.25 * (1 - k) + 0.04 * k)

    def secret(self, k):
        """k 1: the password on the .env card is live; 0: it opens nothing."""
        if ".env" in self.cards:
            O.paint(self.cards[".env"][1], ORANGE if k > 0.5 else "#8C7B70", 5.0 * k + 0.12 * (1 - k))


COMMITS = {}


def commit(name, sha, who, k):
    COMMITS[name] = Commit(name, sha, who, k)
    return COMMITS[name]


# Tara's laptop: everything up to her two commits.
for who in ("tara", "github", "sam"):
    commit(f"{who} start", H_START, who, 0)
    commit(f"{who} app", H_APP, who, 1)
    commit(f"{who} db", H_DB, who, 2)
    commit(f"{who} leak", H_LEAK, who, 3)
for who in ("tara", "github"):
    commit(f"{who} remove", H_REMOVE, who, 4)
    commit(f"{who} squash", H_SQUASH, who, 3)
    commit(f"{who} ignore", H_IGNORE, who, 4)

# The thin bar from each commit back to its parent.
LINK = material("parent link", "#8E96AE", 0.4, 0.5)
LINKS = {}
for who in ("tara", "github", "sam"):
    for k in range(5):
        o = box(f"link {who} {k}", (0, 0, 0), (1.0, 0.010, 0.010), LINK, 0.002)
        LINKS[(who, k)] = o


def set_link(who, k, a, b, show=True):
    """A link between two block centres, a and b, just above the base."""
    o = LINKS[(who, k)]
    if not show or (b - a).length < BW + 0.004:
        o.hide_render = True
        return
    o.hide_render = False
    d = b - a
    o.location = tuple((a + b) / 2 + Vector((0, 0, 0.024)))
    o.rotation_euler = (0, 0, math.atan2(d.y, d.x))
    o.scale = ((d.length - BW) / 1.0, 1, 1)


# The main flag on each track's tip.
FLAG_MAT, FLAG_SHADER = glow("flag", "#F4F1EA", 1.4)
FLAG_INK = material("flag ink", "#16131C", 0.6)
FLAGS = {}
for who in ("tara", "github", "sam"):
    f = O.empty(f"main flag {who}")
    cylinder("flag pole", (0, 0, 0.075), 0.0035, 0.15, RAIL, parent=f, vertices=10)
    box("flag cloth", (0.034, 0, 0.128), (0.064, 0.003, 0.036), FLAG_MAT, 0.002, parent=f)
    O.label(f"flag main {who}", "main", (0.034, -0.0025, 0.1185), 0.022, FLAG_INK, O.SANS, "CENTER", f)
    FLAGS[who] = f


def set_flag(who, at):
    FLAGS[who].location = tuple(Vector(at) + Vector((BW / 2 + 0.010, -BD / 2 + 0.006, 0)))


# The wall screen: Tara's editor ----------------------------------------------------

FACE = O.FACE_Y
SW, SH = O.SCREEN_W, O.SCREEN_H
SZ = O.SCREEN.z
Y_TEXT = FACE - 0.008
ED_BG = box("editor bg", (0, FACE - 0.001, SZ), (SW, 0.002, SH), material("editor bg", "#0E1120", 0.5, 0, 0.75), 0)
SIDE_W = 0.42
box("editor side", (-SW / 2 + SIDE_W / 2, FACE - 0.002, SZ), (SIDE_W, 0.002, SH), material("editor side", "#090B16", 0.5, 0, 0.6), 0)
TERM_TOP = SZ - 0.02  # the terminal fills the lower half
TERM_BG = box("terminal bg", (SIDE_W / 2, FACE - 0.002, (TERM_TOP + SZ - SH / 2) / 2), (SW - SIDE_W, 0.002, TERM_TOP - (SZ - SH / 2)),
              material("terminal bg", "#05060D", 0.5, 0, 0.6), 0)
box("terminal rule", (SIDE_W / 2, FACE - 0.003, TERM_TOP), (SW - SIDE_W, 0.002, 0.004), material("rule", "#2A3150", 0.5, 0, 1.0), 0)
TAB_BG = box("tab", (0, FACE - 0.003, SZ + SH / 2 - 0.045), (0.30, 0.002, 0.09), material("tab", "#1A1F36", 0.5, 0, 0.9), 0)

WHITE, DIM, GREEN, RED = "#F2F4F0", "#7D86A8", "#8FE3A6", "#FF8A8A"
ADV = 0.459  # Menlo's advance as a fraction of the text size, from office.py


class Text:
    def __init__(self, name, size, color=WHITE, strength=3.2, align="LEFT", font=None):
        self.mat, self.shader = glow(f"vr70 {name}", color, strength)
        self.obj = O.label(f"vr70 {name}", "", (0, Y_TEXT, 0), size, self.mat, font or O.MONO, align)
        self.size = size

    def show(self, body, x, z, color=WHITE, strength=3.2, size=None, alpha=1.0):
        self.obj.data.body = body if alpha > 0.02 else ""
        self.obj.hide_render = alpha <= 0.02 or not body
        self.obj.data.size = size or self.size
        self.obj.location = (x, Y_TEXT, z)
        O.paint(self.shader, color, strength * alpha)

    def hide(self):
        self.obj.hide_render = True


TEXTS = []


def text(name, size, **kw):
    t = Text(name, size, **kw)
    TEXTS.append(t)
    return t


FILES = ["README.md", "app.js", "db.js", "login.js", ".env", ".gitignore"]
TREE = [text(f"tree {f}", 0.050, font=O.MONO) for f in FILES]
TAB = text("tab", 0.046)
EDIT = [text(f"edit {i}", 0.070) for i in range(4)]
TERM = [text(f"term {i}", 0.054) for i in range(7)]  # seven rows: an eighth fell below the panel
CURSOR_MAT, CURSOR_SHADER = glow("cursor", WHITE, 3.0)
CURSOR = box("cursor", (0, Y_TEXT, 0), (0.028, 0.002, 0.052), CURSOR_MAT, 0)
NOTE = [text(f"note {i}", 0.050, font=O.MONO) for i in range(3)]
BIG = [text(f"big {i}", 0.10) for i in range(3)]
# A full-screen ground for the inserts, in front of the editor.
INSERT_BG = box("insert bg", (0, FACE - 0.0045, SZ), (SW, 0.002, SH), material("insert bg", "#05060D", 0.5, 0, 0.6), 0)

ED_X = -SW / 2 + SIDE_W + 0.05
ED_TOP = SZ + SH / 2 - 0.17
TERM_X = ED_X
TERM_Z0 = TERM_TOP - 0.075  # first terminal row's baseline
TERM_LEAD = 0.064


def chars(n, size):
    return n * ADV * size


def show_line(t, body, x, z, size, color=WHITE, alpha=1.0, strength=3.2):
    """A line that holds the password is the accent, whole."""
    if PASSWORD in body:
        t.show(body, x, z, ORANGE, 4.6, size, alpha)
    else:
        t.show(body, x, z, color, strength, size, alpha)


def clear_screen():
    for t in TEXTS:
        t.hide()
    CURSOR.hide_render = True
    INSERT_BG.hide_render = True


def editor(tab, lines, tree_state, alpha=1.0):
    """tree_state: {file: 'secret' | 'ignored' | 'normal' | 'hidden'}; lines: the open file."""
    TAB.show(tab, -SW / 2 + 0.06, SZ + SH / 2 - 0.062, WHITE, 2.4, 0.046, alpha)
    TAB_BG.location.x = -SW / 2 + 0.06 + chars(len(tab), 0.046) / 2
    TAB_BG.scale.x = (chars(len(tab), 0.046) + 0.08) / 0.30
    for i, f in enumerate(FILES):
        state = tree_state.get(f, "normal")
        if state == "hidden":
            TREE[i].hide()
            continue
        color = {"secret": ORANGE, "ignored": "#5C6380", "normal": "#C9CEDF"}[state]
        TREE[i].show(f, -SW / 2 + 0.05, SZ + SH / 2 - 0.20 - 0.075 * i, color, 3.0 if state == "secret" else 2.4, 0.050, alpha)
    for i, t in enumerate(EDIT):
        if i < len(lines):
            show_line(t, lines[i], ED_X, ED_TOP - 0.095 * i, 0.070, WHITE, alpha)
        else:
            t.hide()


def terminal(rows, typing=None, alpha=1.0):
    """rows: (text, color) oldest first, the last ones shown. typing: the row being typed gets a cursor."""
    rows = rows[-len(TERM):]
    for i, t in enumerate(TERM):
        if i < len(rows):
            body, color = rows[i]
            show_line(t, body, TERM_X, TERM_Z0 - TERM_LEAD * i, 0.054, color, alpha)
        else:
            t.hide()
    if typing is not None and rows:
        i = len(rows) - 1
        CURSOR.hide_render = False
        CURSOR.location = (TERM_X + chars(len(rows[-1][0]), 0.054) + 0.016, Y_TEXT, TERM_Z0 - TERM_LEAD * i + 0.018)
        O.paint(CURSOR_SHADER, WHITE, 3.0 if typing else 0.0)


bpy.context.view_layer.update()


def look_still():
    plushie = O.plushie
    plushie.set_face(O.tara, turn=0.10, wide=0.8, lid=0.0, brow_tilt=0.6, smile=-0.5, open_=0.5, look=(0.05, 0.85))
    plushie.set_arm(O.tara, "L", Vector((-0.52, -0.66, 1.37)))
    plushie.set_arm(O.tara, "R", Vector((-0.74, -0.66, 1.37)))
    plushie.set_face(O.ravi, turn=-0.40, smile=0.1, look=(-0.5, 0.0), lid=0.15)
    plushie.set_arm(O.ravi, "L", Vector((0.86, -0.54, 1.36)))
    plushie.set_arm(O.ravi, "R", Vector((0.40, -0.54, 1.36)))
    state = os.environ.get("STATE", "frame0")
    for c in COMMITS.values():
        c.place(c.root.location, show=0.0)
    live = {"tara": ["start", "app", "db", "leak", "remove"], "github": ["start", "app", "db", "leak", "remove"], "sam": ["start", "app", "db", "leak"]}
    for who, names in live.items():
        prev = None
        for k, n in enumerate(names):
            c = COMMITS[f"{who} {n}"]
            c.place(slot(k, who))
            c.grey(0)
            c.secret(1)
            if prev is not None:
                set_link(who, k, slot(k - 1, who), slot(k, who))
            prev = c
        set_flag(who, slot(len(names) - 1, who))
    clear_screen()
    editor(".env", ["DB_HOST=db.internal", "DB_USER=app", f"DB_PASSWORD={PASSWORD}"], {".env": "secret", ".gitignore": "hidden"})
    terminal([
        ("$ git add .", WHITE), ('$ git commit -m "add login"', WHITE), ("$ git push", WHITE),
        (f"   {RUN['frame0']['firstPush'][0]}", DIM), ("$ git rm --cached .env", WHITE), ('$ git commit -m "remove password"', WHITE),
        ("$ git push", WHITE), (f"   {RUN['frame0']['secondPush'][0]}", DIM),
    ], typing=False)
    bpy.context.view_layer.update()


if __name__ == "__main__":
    look_still()
    shots = {
        "wide": ((0.06, -2.12, 2.72), (0.06, -0.80, 1.44), 22, 7.1, (0.1, -1.0, 1.36)),
        "desk": ((0.14, -1.90, 1.95), (0.16, -0.98, 1.31), 26, 8.0, (0.1, -1.0, 1.32)),
        "tv": ((-0.05, -2.3, 2.50), (-0.05, O.FACE_Y, 2.50), 31, 6.3, (-0.05, O.FACE_Y, 2.50)),
    }
    for name in os.environ.get("SHOTS", "wide,desk,tv").split(","):
        O.aim(*shots[name])
        scene.render.filepath = os.path.join(OUT, f"{name}.png")
        bpy.ops.render.render(write_still=True)
        print("RENDERED", name, flush=True)
