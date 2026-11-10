# Review

Full cut, 61.5 seconds, all 14 stems. Composition `VR65-ForcePush`, render `out/vertical/vr65-force-push.mp4`. The creator watched it on 10 Nov 2026 and said it looks good. Not publish-ready until the understanding check is ticked.

## Checked

- Half-second contact sheets of the whole film after the second render, and full-size stills at every shot that shows the screen.
- Screen text is sharp wherever a viewer should read it: those shots are stopped down to f/5.6 or more.
- No screen text sits behind the caption box or the mark, y 190 to 430.
- The sign's flip to 0 sits above y 1500.
- Peak is -3.1 dBFS.
- `7e70522`, `6dfa5f9`, 47 commits, five people, the refspec error, the rebase output and the lease's "stale info" all come from `runs/force-push-01.json`, through `measurements.md`.

## Fixed after the first 10 seconds

- The screen was soft, shot at f/2.2 focused on Pip. Screen shots now stop down.
- Bao's eyes were shut. They are half open at rest, snap wide on "Don't" and soften after the rescue.

## Fixed after the first full render

- Screen text ran behind the caption or the mark at 0:00 to 0:03, 0:16, 0:19 to 0:22, 0:23 and 0:56. Each shot was reframed.
- Bao's closed mouth read as a straight stick under his nose. It is narrower, sits closer to the snout and curves with his mood.
- The reframed sign shot dropped the 0 below y 1500. It was tilted back up.

## Cover

`VR65-Cover` and `VR65-Bilibili-Cover`, from `COVER=1 FRAMES=94` in `scripts/blender/force-push/film.py`, with `public/vr65/cover.png` as the image. Checked at 9:16 and 1:1: the headline, the forced update on the screen, both characters and the sign stay inside the square. The 47 is the commit count in `measurements.md`. The Bilibili cover's Chinese text has not been read by a native speaker.

## Not checked

- The overlay was not run through a safe-area check on Facebook or Instagram.

## Known

- Lip sync follows loudness and each word's vowels, without detailed mouth shapes.
- The rain is the generated bed. A CC0 rain recording would replace it, and downloading one waits on the creator.
- The hash close-up crops the end of `main -> main (forced update)`. The hash row is whole.

## Still to do before posting

- The creator's understanding check.
