# Vertical 76: Our November report says Cyber Monday made $0

Status: rendered and checked on 1 Dec 2026; waiting on the creator's watch and understanding check. Nothing is committed.

Egg and Potato, voiced, in a 2D Remotion cut with no Blender film, so it could be posted the same day. Egg runs November's revenue report with `created_at BETWEEN '2026-11-01' AND '2026-11-30'`. The date means the first instant of the 30th, and the 30th was Cyber Monday: 4,100 orders, $366,642.92, left out. Ending at 23:59:59 still misses 12 orders in the last second. `>= '2026-11-01' AND < '2026-12-01'` gets all of November.

## Files

`script.md` holds the lines and staging. `measurements.md` traces every number to `runs/report-01.json`, made by `scripts/measure-between-dates.mjs`. `recording.md` says how the voice was made. The reel is `src/vertical/76-between-dates/`: the picture in `Scene.tsx`, the layout, faces, captions and sound in `Reel.tsx`.
