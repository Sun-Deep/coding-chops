# Vertical 73: I deleted 12 banned users' orders and it deleted all 1,000,000

Status: rendered and checked frame by frame; waiting on the creator's watch and understanding check.

Episode 10 of Days Since Last Incident, and the series' return to SQL. Tara deletes the orders of twelve banned users with a line copied from the nightly cleanup job, and Postgres deletes every order. `banned_users` has no `user_id` column, so the subquery quietly reads `orders.user_id` from the outer query. She typed BEGIN, so it rolls back. The job has no BEGIN, and it has deleted nothing since March only because the banned list was empty. The fix puts a table alias on every column, and the last hook is Postgres's own hint, which offers the same mistake again.

## Files

`script.md` holds the lines, direction and staging. `sources.md` says what the mechanism rests on. `measurements.md` traces every Postgres result on screen to `runs/subquery-01.json`, made by `scripts/measure-subquery-delete.mjs`. The voice is from `scripts/elevenlabs-dialogue.mjs`; `recording.md` says how. The wall screen is the `VR73-Screen` composition in `src/vertical/73-banned-orders/Screen.tsx`, rendered to frames and mapped onto the screen by `scripts/blender/banned-orders/film.py`, which is built on VR70's room and VR72's film. The reel is `src/vertical/73-banned-orders/`.
