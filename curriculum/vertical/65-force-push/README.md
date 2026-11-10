# Vertical 65: I force pushed to main

Status: built. The full cut was approved by the creator on 10 Nov 2026. Waiting on the understanding check.

Episode 2 of Days Since Last Incident, after VR64.

## Why this one next

VR64 did 129,163 views, 559 follows and 92.4% non-followers in its first two days on Facebook. The same week's silent reels did 4.6K to 13K. The series is the thing that worked. At the creator's request, episode 2 changes the cast and the room and keeps the series' ritual: the sign, the whispered first line and the senior's question.

Git is the page's biggest subject at 2.47M, and "I just wiped out a week of everyone's work" is understood in one second by anyone who has had a job.

The twist is measured and it mirrors VR64 without repeating it. In VR64 the careful move, checking the damage, would have destroyed the rows. Here the obvious move fails and the team move is the dangerous one:

1. The force push printed the old hash, but Pip cannot push it back, because her laptop never had that week.
2. Asking the team to pull is the trap. With `pull.rebase=true`, git rewrites a teammate's main to match Pip's and reports success. Jun already has.
3. Bao, who pulled at nine and has not left his bath since, is the one laptop still sitting on the old hash. The rescue is one line, and the viewer can match its hash against the line Pip's push printed.
4. `--force-with-lease` would have refused.

## What stays from VR64

The sign, the whispered first line, the senior's "Okay, what did you type?", both characters and the code in one frame, the duck, and the sign reset as the last beat.

## What is new

Pip, a hamster junior, and Bao, a capybara senior who never leaves his hot tub, in a rainy attic. Built in `scripts/blender/cast/attic.py`; look still at `out/cast/bath-attic.png`. Vertical only. New voices.

## Files

`script.md` holds the lines and direction. `measurements.md` traces every claim to `runs/`, made by `scripts/measure-force-push.mjs`. `experiment.md` records the rule exceptions. `storyboard.md` is the first plan for the picture. `recording.md` says how to deliver the voice. `review.md` records what was checked and fixed, and `publishing.md` holds the title, caption and covers.
