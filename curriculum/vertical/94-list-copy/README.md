# VR94, this is not a copy

Status: rendered and checked from sampled frames on 18 Dec 2026, with the score in (50.5 s, about -20 LUFS, no single-frame flicker). The creator gave the go-ahead to commit on 18 Dec 2026. Planned for Saturday 19 Dec 2026, Facebook 8:00 AM Kathmandu time.

Beginner Python, voiced, Pip and Mochi, 50.5 seconds. `todo = orders` gives one list a second name, so crossing pizzas off `todo` empties `orders` too.

## Files

- `script.md`: the dialogue, what is on screen, and the facts that must stay exact.
- `storyboard.md`: the set and the shots.
- `recording.md`: the one ElevenLabs take and its corrections.
- `runs/python-01.json`: from `scripts/measure-list-copy.py`, Python 3.15.0. The counts in the pill and everything the prompt prints come from here.
- `audio/score/`: the ElevenLabs Music score, the plan it was made from, and `build.sh`, which cuts it to the reel.
- The set and the film: `scripts/blender/list-copy/pizzeria.py` and `film.py`, rendered by `render.sh` and encoded to `public/vr94/film.mp4`.
- The reel: `src/vertical/94-list-copy/Reel.tsx`.

## The card, against the take

1. Headline and `todo = orders  # my own copy` from frame 0, with `orders: 0 left`. Line 1.
2. Pip types `bake()` while he defends it. Line 2.
3. `todo = orders` lights as Mochi reads it. Lines 3 and 4.
4. The Python prompt: three pizzas, `todo = orders`, remove pepperoni from `todo`, print `orders`. Pepperoni is gone. Lines 5 and 6.
5. `todo is orders` prints `True`. Line 7.
6. The kitchen code again, then `.copy()` is typed and the pill reads `orders: 12 left`. Lines 8 to 11.

The film moves up or down inside the frame on its own cuts (`OFFSETS` in `Reel.tsx`), so the card never covers the list or the board and the subtitles stay under the mouths.
