"""VR95's beats, shared by the film and the reel. Times are seconds in the
14 second reel; words come from the voice edit (audio/captions/edit.json).

Run it to write src/vertical/95-terminal-shortcuts/timeline.json, which the
Remotion side reads for the screen states, the sounds and the subtitles.
"""
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../.."))
AUDIO = os.path.join(ROOT, "curriculum/vertical/95-terminal-shortcuts/audio")
WORDS = json.load(open(os.path.join(AUDIO, "captions/edit.json")))
END, FPS = 14.0, 30

bare = lambda s: "".join(c for c in s.lower() if c.isalnum())


def W(text, after=0.0):
    for w in WORDS:
        if w["startMs"] / 1000 >= after - 0.02 and bare(w["text"]) == bare(text):
            return w["startMs"] / 1000
    raise KeyError(text)


# Pip on the left arrow: one letter a stomp, from the end of the line.
BAD, GOOD = "gti push origin main", "git push origin main"
STOMPS = [round(0.12 + 0.42 * k, 3) for k in range(8)]
# "Control A, Pip." He leaps the whole board and lands on A.
LEAP = (W("pip", 4) - 0.32, 5.02)
# She says "nine", and he goes through the other nine, two a second.
NINE0, STEP = W("nine") - 0.02, 0.5
KEYS = ["A"] + list("EWUYRLCZD")
PRESS = [LEAP[1]] + [round(NINE0 + STEP * k, 3) for k in range(9)]
FLIGHT = 0.30                       # time in the air before each landing
HOME = (PRESS[-1] + 0.42, END + STOMPS[0])   # back to the arrow: the loop


def states():
    """[time, line, cursor, active key, is it program output]"""
    out = [[0.0, BAD, 20, None, False]]
    for k, t in enumerate(STOMPS):
        out.append([t, BAD, 19 - k, None, False])
    a = dict(zip(KEYS, PRESS))
    half = 0.27
    out += [
        [a["A"], BAD, 0, "A", False],
        [W("held"), BAD, 1, None, False],          # and fixes the typo while he rants
        [W("arrow"), "gi push origin main", 2, None, False],
        [W("key"), GOOD, 3, None, False],
        [a["E"], GOOD, 20, "E", False],
        [a["W"], "git push origin ", 16, "W", False],
        [a["U"], "", 0, "U", False],
        [a["Y"], GOOD, 20, "Y", False],            # W then U then Y brings back the whole line
        [a["R"], "docker compose up", 17, "R", False],
        [a["R"] + half, "Container web-1  Started", -1, "R", True],
        [a["L"], "", 0, "L", False],
        [a["L"] + half, "npm run dev", 11, "L", False],
        [a["C"], "npm run dev ^C", 14, "C", False],
        [a["C"] + half, "vim notes.txt", 13, "C", False],
        [a["Z"], "[1]+ Stopped  vim", -1, "Z", True],
        [a["Z"] + half, "", 0, "Z", False],
        [a["D"], "logout", -1, "D", True],
        [HOME[0] + 0.12, BAD, 20, None, False],
    ]
    return out


def state_at(t):
    k = 0
    for i, s in enumerate(STATES):
        if t >= s[0] - 1e-6:
            k = i
    return k


STATES = states()

if __name__ == "__main__":
    out = os.path.join(ROOT, "src/vertical/95-terminal-shortcuts/timeline.json")
    json.dump(dict(
        end=END, stomps=STOMPS, leap=LEAP, home=HOME, keys=KEYS, press=PRESS,
        states=[dict(at=round(a, 3), line=b, cursor=c, active=d, output=e) for a, b, c, d, e in STATES],
    ), open(out, "w"), indent=2)
    print(len(STATES), "states; presses", PRESS, "leap", LEAP, "home", HOME)
