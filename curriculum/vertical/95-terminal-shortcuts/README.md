# VR95, 10 terminal shortcuts

Status: rendered and checked from sampled frames on 18 Dec 2026 (14 s, -19.9 LUFS, peak -4.4 dBFS, no flicker, the last frame meets the first). The creator watched the final and approved it on 19 Dec 2026. Planned for Sunday 20 Dec 2026, Facebook 8:00 AM Kathmandu time.

A 14 second cheat sheet with a voice. All ten shortcuts stay on the monitor from the first frame to the last, and the voices carry the pain rather than read the list. It took the place of Python's mutable default argument, which teaches nearly the same thing as VR94 the day before.

## Files

- `script.md`: the four lines, what is on screen, and the facts that must stay exact.
- `recording.md`: the one ElevenLabs take and how it was cut.
- `runs/shells.txt`: from `scripts/measure-terminal-shortcuts.py`, which types all ten into interactive bash 3.2.57 and zsh 5.9.
- The set and the film: `scripts/blender/terminal-shortcuts/desk.py` and `film.py`, rendered with Cycles by `render.sh`.
- The beats: `timeline.py`, which the film imports and which writes `src/vertical/95-terminal-shortcuts/timeline.json` for the reel.
- The reel: `src/vertical/95-terminal-shortcuts/`. `Screen.tsx` draws the monitor's 27 states, which Blender maps onto the screen.

## To render

```bash
npx remotion render src/index.ts VR95-Screens out/vr95/screens --sequence --image-format=png
npx remotion still src/index.ts VR95-Mark out/vr95/screens/mark.png
OUT=$PWD/out/vr95/film ENGINE=CYCLES SAMPLES=128 scripts/blender/terminal-shortcuts/render.sh
```

## The set

After the creator's reference photo: a walnut desk at dusk, shelves with trailing plants, framed forest prints, a paper lamp and a window on a fir forest. The title is a cinema lightbox on the shelf and the channel mark is printed on the monitor's chin, so no type floats over the picture except the subtitle.

The plants move in a light breeze. Every wave in it fits the 14 seconds a whole number of times, and Pip's last jump lands on the first frame's key, so the reel loops.
