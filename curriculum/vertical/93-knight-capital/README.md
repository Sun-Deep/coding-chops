# VR93, Forty-Five Minutes

Status: sets rebuilt 16 Dec 2026 after the first render read as mid; full render of the rebuilt sets finished 17 Dec 2026 (163.6 s, -20.5 LUFS, peak -3.7 dBTP), checked end to end with no flicker or chunk seams. Posts Friday 18 Dec 2026.

A short docu-drama of Knight Capital's 1 August 2012 loss, told by a narrator, with Pip and Mochi as fictional stand-ins on the trading floor. 2:44. Every fact is from the SEC's 2013 order (`sources/sec-34-70694.txt`), with paragraph numbers in `runs/facts.json` and `script.md`.

## Files

- `script.md`: the locked script and the facts it must keep.
- `storyboard.md`: the look, the emotional journeys, the hands, the structure, and every shot with its time.
- `audio/`: the take, `edit-plan.json` (the cut-back order), the edit, captions and envelope; `pickups/`, the three lines added later; `audio/score/`, the ElevenLabs Music score and the plan it was generated from.
- Sets: `scripts/blender/knight-capital/trading.py` (the trading floor, with the Hudson and Lower Manhattan) and `servers.py` (the server room). The film is `film.py`, rendered by `render.sh`.
- The reel: `src/vertical/93-knight-capital/`.

## What changed in the cast pipeline

- `cast/rigged.py` `arms`: the hands stay clear of the body, and the forearms move with speech.
- `cast/face.py`: fear and aftermath presets (panic, forced, proud, doubt, alarm, investigating, frustrated, numb, disbelief).
- `scripts/assemble-voice-edit.mjs` builds a voice track from line clips in any order, for films whose edit doesn't follow the recording.
