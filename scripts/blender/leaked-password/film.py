"""VR70, I deleted the password and git still has it: the night office, animated to the voice.

The set is `desk.py`. What happens:

- Frame 0: Tara's push has just gone up with `.env` in it. She types the
  rushed fix: `git rm --cached .env`, a commit, a push. A new block lands on
  her track and then on GitHub's, and the block under it still holds the
  orange `.env` card.
- "One command finds it": the wall screen runs `git log -p -S` and prints the
  deleted password, the largest thing in the film.
- "Squash them and force push": her two commits fold into one; on GitHub the
  two old blocks are knocked off the track, grey, still holding the card.
  Sam's track never changes: his laptop still has the old commit.
- "Change the password": she retypes it, and every orange card greys out.
- "Put .env in your gitignore": a `.gitignore` commit, `git status` comes
  back clean, and `.env` is still in her file list, dimmed.

Timing truth is the voice: `<audio>/take-map.json`, `captions/take.json`,
`master/take.wav`. Every hash, command and output line is from
`runs/leak-01.json`.

Rules this file keeps:
- Text a viewer has to read is in focus, and never sits behind the caption.
- Eyes act. Nobody's eyes are shut for longer than a blink.
- Paws stay off faces.

Usage:
    FIRST=0 LAST=1440 /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup \\
        -P scripts/blender/leaked-password/film.py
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
sys.path.insert(0, HERE)
import desk as D  # noqa: E402

Wd = D.Wd
O = D.O
plushie = O.plushie
ROOT = D.ROOT
EPISODE = D.EPISODE
AUDIO = os.environ.get("AUDIO_DIR", os.path.join(EPISODE, "audio"))
OUT = os.environ.get("OUT", os.path.join(ROOT, "out/vr70/office"))
FPS = 24
RUN = D.RUN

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

T_NEW = W("deleted", S[1]) - 1.2  # her second commit lands
T_PUSH1 = W("deleted", S[1]) - 0.3  # and goes up
T_COMMIT = W("commit", S[2])  # "made a new commit"
T_OLD = W("old", S[2])  # "and the old one"
T_COMMAND = W("command", S[4])
T_FINDS = W("finds", S[4])
T_SQUASH = W("squash", S[5])
T_FORCE = W("force", S[5])
T_OFF_MAIN = W("main", S[6])
T_SAM = W("sam", S[6])
T_LAPTOP = W("laptop", S[6])
T_TOYOTA = W("toyota", S[8])
T_THOUSAND = W("three", S[8])
T_FIVE = W("five", S[8])
T_CHANGE = W("password", S[10])
T_COPY = W("copy", S[10])
T_USELESS = W("useless", S[10])
T_GITIGNORE = W("gitignore", S[12])
T_ACTS = W("acts", S[12])
T_STAYS = W("stays", S[14])
T_GOES = W("goes", S[14])

# What the screen and the desk do, keyed to the beats.
T_SQUASH_DONE = T_SQUASH + 0.8
T_FORCE_OUT = T_FORCE + 0.55  # the forced update line prints
T_DESK_FORCE = T_FORCE + 0.95  # the desk shows it, after the cut
T_RETYPE = (T_CHANGE + 0.05, T_CHANGE + 1.05)
T_IGNORE_COMMIT = T_GITIGNORE + 0.9
T_STATUS = T_ACTS + 0.3
T_LAST_PUSH = T_STAYS + 0.7

PASSWORD, NEW_PASSWORD = D.PASSWORD, D.NEW_PASSWORD
F0 = RUN["frame0"]
assert RUN["search"]["commits"] == [f"{D.H_REMOVE} remove password", f"{D.H_LEAK} add login"]
assert RUN["copies"]["samHasOldCommit"] and RUN["copies"]["remoteServesOldCommitByHash"]
assert "nothing to commit, working tree clean" in RUN["fix"]["statusClean"]
assert RUN["fix"]["envOnDisk"] and ".env" not in RUN["fix"]["lastCommitFiles"]
SEARCH_S = RUN["bigHistory"]["medianMs"] / 1000
assert SEARCH_S < 1.0

# The terminal -----------------------------------------------------------------

WHITE, DIM, GREEN = D.WHITE, D.DIM, D.GREEN


def typed(body, start, end, t):
    """The part of a command typed by time t, or None before it starts."""
    if t < start:
        return None
    n = int(len(body) * ease(t, start, end) + 0.999) if t < end else len(body)
    return body[:n]


SCROLLBACK = [
    ("$ git status", WHITE), ("?? .env", "#FF9A9A"), ("?? login.js", "#FF9A9A"),
    ("$ git add .", WHITE), ('$ git commit -m "add login"', WHITE), ("$ git push", WHITE),
    (f"   {F0['firstPush'][0]}", DIM),
]
# (body, start, end, color, is_command): every line after the scrollback.
SCRIPT = [
    ("$ git rm --cached .env", 0.05, 0.75, WHITE, True),
    ('$ git commit -m "remove password"', 0.95, T_NEW - 0.15, WHITE, True),
    ("$ git push", T_NEW + 0.2, T_PUSH1 - 0.15, WHITE, True),
    (f"   {F0['secondPush'][0]}", T_PUSH1, T_PUSH1, DIM, False),
    ("$ git reset --soft HEAD~2", T_SQUASH - 0.25, T_SQUASH + 0.35, WHITE, True),
    ('$ git commit -m "add login"', T_SQUASH + 0.45, T_SQUASH_DONE, WHITE, True),
    ("$ git push --force", T_FORCE - 0.05, T_FORCE + 0.4, WHITE, True),
    (f"   {RUN['squash']['forcePush'][0]}", T_FORCE_OUT, T_FORCE_OUT, DIM, False),
    ("$ git add .gitignore", T_GITIGNORE + 0.15, T_GITIGNORE + 0.6, WHITE, True),
    ('$ git commit -m "ignore .env"', T_GITIGNORE + 0.65, T_IGNORE_COMMIT, WHITE, True),
    ("$ git status", T_ACTS - 0.3, T_ACTS + 0.1, WHITE, True),
    ("   nothing to commit, working tree clean", T_STATUS, T_STATUS, GREEN, False),
    ("$ git push", T_STAYS - 0.2, T_LAST_PUSH - 0.1, WHITE, True),
    (f"   {RUN['fix']['lastPush'][0]}", T_LAST_PUSH, T_LAST_PUSH, DIM, False),
]


def terminal_rows(t):
    rows = list(SCROLLBACK)
    cursor = False
    for body, a, b, color, cmd in SCRIPT:
        shown = typed(body, a, b, t) if cmd else (body if t >= a else None)
        if shown is None:
            break
        rows.append((shown, color))
        cursor = cmd and t < b + 0.3
    return rows, cursor


ENV_OLD = ["DB_HOST=db.internal", "DB_USER=app", f"DB_PASSWORD={PASSWORD}"]


def env_lines(t):
    if t < T_RETYPE[0]:
        return ENV_OLD
    # Delete the old one, type the new one.
    a, b = T_RETYPE
    mid = (a + b) / 2
    if t < mid:
        keep = len(PASSWORD) - int(len(PASSWORD) * ease(t, a, mid))
        return ENV_OLD[:2] + [f"DB_PASSWORD={PASSWORD[:keep]}"]
    return ENV_OLD[:2] + [f"DB_PASSWORD={typed(NEW_PASSWORD, mid, b, t) or ''}"]


def screen(t):
    D.clear_screen()
    insert = next(((a, b) for a, b in INSERT_SPANS if a <= t < b), None)
    if insert and insert[0] == INSERT_SPANS[0][0] and t < T_SQUASH - 0.35:
        search(t)
        return
    if insert and insert[0] == INSERT_SPANS[1][0]:
        toyota(t)
        return
    ignored = t >= T_ACTS
    gitignore_open = T_GITIGNORE - 0.1 <= t < T_STAYS - 0.4
    tree = {
        ".env": "ignored" if ignored else ("normal" if t >= T_RETYPE[1] else "secret"),
        ".gitignore": "normal" if t >= T_GITIGNORE - 0.1 else "hidden",
    }
    if gitignore_open:
        D.editor(".gitignore", [".env"], tree)
    else:
        D.editor(".env", env_lines(t), tree)
    rows, cursor = terminal_rows(t)
    D.terminal(rows, typing=cursor)


SEARCH_CMD = f"$ git log -p -S {PASSWORD}"


def search(t):
    """The insert: the command, the two commits it finds, the password at the largest size."""
    D.INSERT_BG.hide_render = False
    x = -O.SCREEN_W / 2 + 0.10
    z = O.SCREEN.z
    cmd = typed(SEARCH_CMD, T_COMMAND - 0.55, T_COMMAND + 0.25, t)
    if cmd is not None:
        D.BIG[0].show(cmd, x, z + 0.37, WHITE, 3.2, 0.060)
    k = ease(t, T_FINDS - 0.05, T_FINDS + 0.25)
    if k > 0.02:
        D.NOTE[0].show(f"{D.H_REMOVE} remove password", x, z + 0.24, DIM, 2.8, 0.054, k)
        D.TERM[0].show(f"-DB_PASSWORD={PASSWORD}", x, z + 0.15, D.ORANGE, 3.6, 0.054, k)
        D.NOTE[1].show(f"{D.H_LEAK} add login", x, z + 0.02, WHITE, 3.2, 0.060, k)
        pop = 1 + 0.10 * pulse(t, T_FINDS + 0.15, 0.5)
        D.BIG[1].show(f"+DB_PASSWORD={PASSWORD}", x, z - 0.17, D.ORANGE, 5.2 * pop, 0.125 * pop, k)
    j = ease(t, T_FINDS + 0.6, T_FINDS + 1.0)
    if j > 0.02:
        D.NOTE[2].show(f"Searched 10,000 commits in {SEARCH_S:.2f} s", x, z - 0.40, DIM, 2.6, 0.046, j)


def toyota(t):
    """Toyota's own figures, credited on the screen, filled in as Ravi says them."""
    D.INSERT_BG.hide_render = False
    x = -O.SCREEN_W / 2 + 0.10
    z = O.SCREEN.z
    a = ease(t, S[8], S[8] + 0.3)
    D.BIG[0].show("Toyota", x, z + 0.36, WHITE, 3.2, 0.088, a)
    D.NOTE[0].show("a server key, in code on public GitHub", x, z + 0.22, DIM, 2.8, 0.066, a)
    # Dec 2017 to 15 Sep 2022 is four years and nine months.
    y = ease(t, T_FIVE - 0.1, T_FIVE + 0.3)
    D.BIG[2].show("public for 4 years 9 months", x, z + 0.08, WHITE, 3.6, 0.075, y)
    k = ease(t, T_TOYOTA + 0.5, T_TOYOTA + 0.9)
    pop = 1 + 0.10 * pulse(t, T_THOUSAND + 0.1, 0.5)
    D.BIG[1].show("296,019", x, z - 0.16, WHITE, 4.6 * pop, 0.36 * pop, k)
    D.NOTE[1].show("customer email addresses at risk", x, z - 0.30, WHITE, 3.0, 0.066, k)
    D.NOTE[2].show("Toyota's statement, October 2022", x, z - 0.44, DIM, 2.4, 0.048, a)


# The desk -----------------------------------------------------------------------

C = D.COMMITS
slot = D.slot


def lift(a, b, t, t0, t1, height=0.10):
    """From a to b between t0 and t1, in an arc."""
    k = ease(t, t0, t1)
    p = Vector(a).lerp(Vector(b), k)
    p.z += height * math.sin(math.pi * k)
    return p


def desk(t):
    for c in C.values():
        c.place(c.root.location, show=0.0)
        c.grey(0.0)
    secret = 1 - ease(t, T_COPY, T_COPY + 0.9)
    live = {"tara": [], "github": [], "sam": []}

    def put(name, at, show=1.0, grey=0.0, tilt=0.0, on_track=True):
        c = C[name]
        c.place(at, tilt, show)
        c.grey(grey)
        c.secret(secret)
        if on_track and show > 0.5:
            live[c.who].append(Vector(at))

    for who in ("tara", "github", "sam"):
        for k, n in enumerate(("start", "app", "db")):
            put(f"{who} {n}", slot(k, who))
    # Sam pulled once, this morning, and never again.
    put("sam leak", slot(3, "sam"))

    # Tara's track.
    if t < T_SQUASH:
        put("tara leak", slot(3, "tara"))
        if t >= T_NEW - 0.35:
            drop = slot(4, "tara") + Vector((0, 0, 0.14 * (1 - ease(t, T_NEW - 0.35, T_NEW))))
            put("tara remove", drop, show=ease(t, T_NEW - 0.35, T_NEW - 0.1))
    elif t < T_SQUASH_DONE:
        # Both rise and fold into one.
        k = ease(t, T_SQUASH, T_SQUASH_DONE)
        mid = (slot(3, "tara") + slot(4, "tara")) / 2 + Vector((0, 0, 0.12))
        put("tara leak", slot(3, "tara").lerp(mid, k), show=1 - k, on_track=False)
        put("tara remove", slot(4, "tara").lerp(mid, k), show=1 - k, on_track=False)
        put("tara squash", mid.lerp(slot(3, "tara"), k), show=k)
    else:
        put("tara squash", slot(3, "tara"))
    if t >= T_IGNORE_COMMIT - 0.3:
        drop = slot(4, "tara") + Vector((0, 0, 0.14 * (1 - ease(t, T_IGNORE_COMMIT - 0.3, T_IGNORE_COMMIT))))
        put("tara ignore", drop, show=ease(t, T_IGNORE_COMMIT - 0.3, T_IGNORE_COMMIT - 0.05))

    # GitHub's track.
    if t < T_DESK_FORCE:
        put("github leak", slot(3, "github"))
        if t >= T_PUSH1:
            put("github remove", lift(slot(4, "tara"), slot(4, "github"), t, T_PUSH1, T_PUSH1 + 0.6))
    else:
        # Knocked off main: nothing points at them, but they are still there.
        k = ease(t, T_DESK_FORCE, T_DESK_FORCE + 0.7)
        off_leak = Vector((0.66, -1.00, D.DESK_Z + 0.002))
        off_remove = Vector((0.82, -0.99, D.DESK_Z + 0.002))
        put("github leak", lift(slot(3, "github"), off_leak, t, T_DESK_FORCE, T_DESK_FORCE + 0.7, 0.06), grey=k, tilt=0.25 * k,
            on_track=False)
        put("github remove", lift(slot(4, "github"), off_remove, t, T_DESK_FORCE + 0.1, T_DESK_FORCE + 0.8, 0.06), grey=k,
            tilt=-0.18 * k, on_track=False)
        put("github squash", lift(slot(3, "tara"), slot(3, "github"), t, T_DESK_FORCE + 0.2, T_DESK_FORCE + 0.9),
            show=ease(t, T_DESK_FORCE + 0.2, T_DESK_FORCE + 0.35))
    if t >= T_LAST_PUSH:
        put("github ignore", lift(slot(4, "tara"), slot(4, "github"), t, T_LAST_PUSH, T_LAST_PUSH + 0.6))

    # Parent links and the main flags follow what is on each track.
    for who in ("tara", "github", "sam"):
        pts = sorted(live[who], key=lambda p: p.x)
        for k in range(5):
            if k + 1 < len(pts):
                D.set_link(who, k, pts[k], pts[k + 1])
            else:
                D.set_link(who, k, Vector(), Vector(), show=False)
        tip = max(pts, key=lambda p: p.x)
        D.set_flag(who, Vector((tip.x, D.TRACK_Y[who], D.TOP)))


# Tara ------------------------------------------------------------------------

TO_RAVI = 0.46
AT_RAVI, AT_SCREEN, AT_DESK = (0.55, 0.02), (0.05, 0.85), (0.25, -0.75)
K_L, K_R = (-0.44, -0.66, 1.36), (-0.62, -0.66, 1.36)  # paws on the keys
TYPING = [(0.0, T_PUSH1), (T_SQUASH - 0.3, T_FORCE + 0.45), (T_RETYPE[0] - 0.1, T_RETYPE[1]),
          (T_GITIGNORE + 0.1, T_ACTS + 0.15), (T_STAYS - 0.25, T_LAST_PUSH)]

tara_turn = [
    (0, 0.12), (S[1] + 1.0, 0.30), (S[1] + 2.0, 0.12), (S[2], TO_RAVI), (S[3], TO_RAVI), (S[4] + 0.4, 0.10), (S[5], 0.12),
    (S[6], TO_RAVI), (S[7], TO_RAVI), (S[8] + 0.4, 0.15), (S[9], TO_RAVI), (S[10] + 0.3, 0.10), (S[11], TO_RAVI),
    (S[12] + 0.6, 0.12), (S[13], TO_RAVI), (S[14], TO_RAVI), (END, 0.30),
]
tara_look = [
    (0, AT_SCREEN), (S[1] + 1.0, AT_RAVI), (S[1] + 2.2, AT_SCREEN), (S[2], AT_RAVI), (S[3], AT_RAVI), (S[4] + 0.4, AT_SCREEN),
    (S[6], AT_RAVI), (S[6] + 1.2, AT_DESK), (S[7], AT_RAVI), (S[8] + 0.4, AT_SCREEN), (S[9], AT_RAVI), (S[10] + 0.3, AT_SCREEN),
    (S[11], AT_RAVI), (S[12] + 0.6, AT_SCREEN), (S[13], AT_RAVI), (S[14] + 1.0, AT_SCREEN), (END, AT_RAVI),
]
tara_lid = [(0, 0.0), (S[3], 0.15), (S[4], 0.0), (S[9], 0.30), (S[10], 0.10), (S[11], 0.05), (END, 0.10)]
tara_smile = [
    (0, -0.55), (S[2], -0.45), (S[3], 0.15), (S[4], -0.25), (S[5], -0.05), (S[6], -0.40), (S[7], -0.65), (S[9], -0.75),
    (S[10], -0.45), (S[11], 0.45), (S[12], 0.25), (S[13], -0.35), (S[14], 0.35), (END, 0.75),
]
tara_wide = [(0, 0.9), (S[2], 0.6), (S[3], 0.2), (S[4], 0.4), (T_FINDS, 1.0), (S[5], 0.3), (S[6], 0.5), (S[7], 1.0),
             (S[8], 0.8), (S[9], 0.6), (S[10], 0.3), (S[11], 0.1), (S[13], 0.6), (S[14], 0.2), (END, 0.1)]
tara_worry = [(0, 0.8), (S[3], 0.3), (S[4], 0.6), (S[5], 0.5), (S[7], 1.0), (S[9], 1.0), (S[10], 0.6), (S[11], 0.0),
              (S[13], 0.7), (S[14], 0.2), (END, 0.0)]
tara_lean = [(0, 0.10), (S[2], 0.02), (S[3], -0.02), (S[5], 0.10), (S[6], 0.0), (S[7], -0.06), (S[9], -0.04), (S[11], 0.06),
             (S[12], 0.08), (S[13], -0.02), (END, 0.04)]


def typing(t):
    for a, b in TYPING:
        if a <= t < b:
            return min(ease(t, a, a + 0.15), 1 - ease(t, b - 0.15, b))
    return 0.0


def pose_tara(t, f):
    jaw = ENV["tara"][f]
    gasp = pulse(t, T_FINDS, 0.45) + pulse(t, S[7], 0.45) + pulse(t, T_THOUSAND, 0.5)
    worry = track(t, tara_worry)
    plushie.set_face(
        tara,
        turn=track(t, tara_turn),
        lean=track(t, tara_lean),
        tilt=0.06 * pulse(t, S[3], 0.9) + 0.06 * pulse(t, S[13], 1.0),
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
        blush=1.0 + 0.4 * ease(t, S[9], S[10]) * (1 - ease(t, S[11], S[12])),
    )
    k = typing(t)
    tap_l = 0.010 * max(0.0, math.sin(t * 23.0)) * k
    tap_r = 0.010 * max(0.0, math.sin(t * 23.0 + 2.1)) * k
    plushie.set_arm(tara, "L", Vector(K_L) + Vector((0, 0, tap_l + 0.012 * (1 - k))))
    plushie.set_arm(tara, "R", Vector(K_R) + Vector((0, 0, tap_r + 0.012 * (1 - k))))
    lag = 0.14
    sway = (track(t, tara_turn) - track(t - lag, tara_turn)) * 0.9
    nod = (track(t, tara_lean) - track(t - lag, tara_lean)) * 2.4
    O.SPROUT.rotation_euler = (max(-0.7, min(0.7, nod)) + 0.04 * math.sin(t * 2.3), max(-0.8, min(0.8, -sway)) + 0.05 * math.sin(t * 1.7 + 1), 0)
    O.ENTER.location = O.ENTER_HOME + Vector((0, 0, -0.008 * sum(pulse(t, b - 0.2, 0.18) for _, b in TYPING)))


# Ravi ------------------------------------------------------------------------

TO_TARA = -0.46
AT_TARA = (-0.55, 0.0)
R_DESK_L, R_DESK_R = (0.86, -0.54, 1.36), (0.40, -0.54, 1.36)
R_OPEN = (0.20, -0.60, 1.44)  # palm open toward her, low, over the back track

ravi_turn = [
    (0, -0.25), (S[1] + 0.4, TO_TARA), (S[4] + 0.6, -0.10), (S[5], TO_TARA), (S[6], TO_TARA), (S[6] + 1.0, 0.0), (S[7], TO_TARA),
    (S[8] + 0.6, -0.05), (S[9], TO_TARA), (S[12] + 0.5, -0.05), (S[13], TO_TARA), (END, TO_TARA),
]
ravi_look = [
    (0, AT_TARA), (S[4] + 0.6, (0.0, 0.85)), (S[5], AT_TARA), (S[6] + 1.0, (0.1, -1.1)), (S[7], AT_TARA), (S[8] + 0.6, (0.0, 0.85)),
    (S[9], AT_TARA), (S[12] + 0.5, (0.0, 0.85)), (S[13], AT_TARA), (END, AT_TARA),
]
ravi_smile = [(0, 0.05), (S[2], 0.05), (S[4], 0.15), (S[6], -0.20), (S[8], -0.15), (S[10], 0.0), (S[12], 0.35), (S[14], 0.70),
              (END, 0.80)]
ravi_lid = [(0, 0.12), (S[6], 0.22), (S[7], 0.12), (END, 0.12)]
ravi_lean = [(0, 0.02), (S[2], 0.08), (S[4], 0.10), (S[5], 0.02), (S[6], 0.10), (S[8], 0.06), (S[10], 0.12), (S[11], 0.02),
             (S[12], 0.08), (S[14], 0.04), (END, 0.03)]
ravi_arm_r = [
    (0, R_DESK_R), (S[12] + 0.2, R_DESK_R), (S[12] + 0.6, R_OPEN), (S[13] - 0.2, R_OPEN), (S[13] + 0.2, R_DESK_R),
    (S[14] + 0.2, R_DESK_R), (S[14] + 0.6, R_OPEN), (END - 0.6, R_OPEN), (END, R_DESK_R),
]


def pose_ravi(t, f):
    jaw = ENV["ravi"][f]
    alarm = ease(t, S[1] + 0.3, S[1] + 0.6) * (1 - ease(t, S[2], S[2] + 0.5))
    plushie.set_face(
        ravi,
        turn=track(t, ravi_turn),
        lean=track(t, ravi_lean),
        tilt=0.05 * math.sin(t * 0.8),
        squash=0.010 * math.sin(t * 1.3 + 1),
        wide=0.5 * alarm + 0.3 * pulse(t, S[7], 0.8),
        lid=track(t, ravi_lid) * (1 - alarm),
        squint=0.35 * max(0.0, track(t, ravi_smile) - 0.45),
        look=track(t, ravi_look),
        brow_up=0.15 + 0.4 * alarm,
        brow_tilt=0.25 * ease(t, S[6], S[6] + 0.4) * (1 - ease(t, S[10], S[10] + 0.6)),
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
DZ = O.DESK_Z

# High and in front: both of them, the screen's lower edge, and the three tracks.
# The whole screen above them and the three tracks in front, so the caption sits over the lights.
WIDE = ((0.03, -3.45, 2.28), (0.03, -0.30, 2.00), 24, 5.0, (0.05, -0.62, 1.45))
# Frame 0: the screen large, both of them under it, her fix being typed.
OPEN = ((-0.05, -2.45, 2.36), (-0.05, O.FACE_Y, 2.34), 29, 6.3, SCREEN_AT)
# From Ravi's side, so the screen is out of frame behind her.
ON_TARA = ((1.55, -2.15, 2.30), (-0.52, -0.10, 1.48), 55, 2.0, TARA_EYES)
INSERT = ((-0.05, -2.3, 2.50), SCREEN_AT, 31, 6.3, SCREEN_AT)
# Over the tracks, high enough that both faces sit under the captions.
OVER = ((0.06, -1.98, 2.50), (0.06, -0.92, 1.43), 25, 8.0, (0.06, -1.0, DZ + 0.04))
# Down at GitHub's track, from the right: the old blocks knocked off main.
GH = ((0.86, -1.80, 2.40), (0.66, -1.03, DZ + 0.01), 56, 5.0, (0.66, -1.0, DZ + 0.05))
# All three tracks, large, with nobody in frame.
TRACKS = ((0.0, -1.80, 2.55), (0.03, -1.08, DZ - 0.02), 44, 6.0, (0.05, -1.0, DZ + 0.05))
# Low over Sam's track, the front one: his old commit, still orange.
SAM = ((0.05, -1.90, 2.40), (0.12, -1.12, DZ + 0.01), 48, 4.5, (0.195, -1.17, DZ + 0.06))

SHOTS = [
    # Frame 0: her push has gone up, and she types the fix.
    shot(0.0, T_NEW - 0.4, (0.0, push(OPEN, 0.0)), (T_NEW - 0.4, push(OPEN, 0.08))),
    # Her commit lands and goes up; "and the old one still has it".
    shot(T_NEW - 0.4, S[2] - 0.05, (T_NEW - 0.4, push(TRACKS, -0.06)), (S[2], push(TRACKS, 0.02))),
    shot(S[2] - 0.05, T_OLD - 0.1, (S[2], push(OVER, 0.0)), (T_OLD, push(OVER, 0.06))),
    shot(T_OLD - 0.1, S[3] - 0.05, (T_OLD, push(TRACKS, 0.10, side=0.12, aim=(0.12, 0, 0))),
         (S[3], push(TRACKS, 0.30, side=0.14, aim=(0.14, 0, 0)))),
    shot(S[3] - 0.05, S[4] - 0.05, (S[3], close(ON_TARA, 0.3)), (S[4], close(ON_TARA, 0.5))),
    # The search, then her squash typed on the same screen.
    shot(S[4] - 0.05, T_FORCE + 0.75, (S[4], push(INSERT, -0.05)), (T_FORCE + 0.75, push(INSERT, 0.14))),
    # GitHub's old blocks fall off main, then Sam's track.
    shot(T_FORCE + 0.75, T_SAM - 0.05, (T_FORCE + 0.75, push(GH, -0.03)), (T_SAM, push(GH, 0.05))),
    shot(T_SAM - 0.05, S[7] - 0.05, (T_SAM, push(SAM, -0.03)), (S[7], push(SAM, 0.06))),
    shot(S[7] - 0.05, S[8] - 0.05, (S[7], close(ON_TARA, 0.4)), (S[8], close(ON_TARA, 0.6))),
    shot(S[8] - 0.05, S[9] - 0.05, (S[8], push(INSERT, 0.0)), (S[9], push(INSERT, 0.12))),
    shot(S[9] - 0.05, S[10] - 0.05, (S[9], close(ON_TARA, 0.5)), (S[10], close(ON_TARA, 0.7))),
    # She retypes it on the screen, then every orange card greys out.
    shot(S[10] - 0.05, T_COPY - 0.25, (S[10], push(INSERT, 0.0)), (T_COPY, push(INSERT, 0.08))),
    shot(T_COPY - 0.25, S[11] - 0.05, (T_COPY, push(TRACKS, 0.0)), (S[11], push(TRACKS, 0.08))),
    shot(S[11] - 0.05, S[12] - 0.05, (S[11], close(ON_TARA, 0.3)), (S[12], close(ON_TARA, 0.45))),
    shot(S[12] - 0.05, S[13] - 0.05, (S[12], push(INSERT, 0.0)), (S[13], push(INSERT, 0.12))),
    shot(S[13] - 0.05, S[14] - 0.05, (S[13], close(ON_TARA, 0.4)), (S[14], close(ON_TARA, 0.55))),
    # The last push goes up without the file, and the file is still in her list.
    shot(S[14] - 0.05, T_LAST_PUSH + 0.15, (S[14], push(INSERT, 0.0)), (T_LAST_PUSH + 0.15, push(INSERT, 0.08))),
    shot(T_LAST_PUSH + 0.15, END + 1, (T_LAST_PUSH + 0.15, push(OVER, 0.04)), (END, push(OVER, -0.06))),
]
# The cover: the password line on the screen just under the title band, both of
# them panicking below it, and the tracks on the desk.
COVER_SHOT = ((-0.05, -2.85, 2.10), (-0.05, 0.76, 2.36), 27, 6.3, (-0.05, -0.3, 1.6))
INSERT_SPANS = [(a, b) for a, b, keys in SHOTS if keys[0][1][2] == INSERT[2]]
assert len(INSERT_SPANS) == 5, INSERT_SPANS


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
