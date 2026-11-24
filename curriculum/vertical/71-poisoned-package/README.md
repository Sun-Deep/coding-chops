# Vertical 71: Microsoft's own package stole my keys

Status: rendered; waiting on the creator's watch and understanding check.

Episode 8 of Days Since Last Incident. On 17 Nov 2026 a poisoned version of Microsoft's `agent-framework` sat on PyPI for 31 minutes. It added a one-line `.pth` file that Python runs every time it starts and sent tokens, passwords and `.env` files out. Tara installed it eleven minutes in; Ravi's lockfile pinned the exact version and its hash, so his laptop is clean.

## Files

`script.md` holds the lines, direction and staging. `sources.md` has Aikido, StepSecurity and BleepingComputer. `measurements.md` traces what the film shows to `runs/`, made by `scripts/measure-poisoned-package.sh`. The voice is from `scripts/elevenlabs-dialogue.mjs`; `recording.md` says how. The film is `scripts/blender/poisoned-package/film.py`, built on VR70's room in `scripts/blender/leaked-password/desk.py`. The reel is `src/vertical/71-poisoned-package/`.
