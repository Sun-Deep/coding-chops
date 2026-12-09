# Vertical 86: the AI agent that wiped production

Status: rendered and checked on 8 Dec 2026 (`review.md`), for Friday 11 Dec at 8:00 AM Nepal time (9:15 PM Thursday in New York), in the reworked week 1 (`docs/research/2026-12-week-1.md`). Not yet watched by the creator.

Chosen for US viewers (`docs/research/2026-12-08-earnings.md`): SQL disasters are the page's strongest subject, and AI coding agents are what US developers watch most right now. 61.7 s, voiced, in the split layout with the headline above the card.

Egg asks her AI coding agent to clear out the test users. It runs `TRUNCATE users CASCADE`, but the `DATABASE_URL` in her `.env` points at production: every customer and, through the foreign key, every order is gone in 2.1 ms. The days sign drops from 41 to 0. Last night's backup brings back all but today's 412 signups and 1,834 orders. The fix is a database role for the agent that can only read: the same command gets `permission denied`. The tag: the agent apologises, and Potato tells her to ask it for today's orders.

On the counter the agent is a toy robot. It sweeps the recipe box of customer cards and the spike of order tickets into a bin, then bonks its arm on a glass lid once it can only read.

## Files

- `script.md` the dialogue as recorded and the facts that must stay exact.
- `runs/wipe-01.json` from `scripts/measure-agent-wipe.mjs`.
- `audio/` the take, its map, captions and envelope; `recording.md` how it was made.
- Film: `scripts/blender/agent-wipe/set.py` (the desk, robot, bin, sign, lid) and `film.py`, rendered by `render.sh` to `out/vr86/film/`, encoded to `public/vr86/film.mp4`.
- Reel: `src/vertical/86-agent-wipe/` (`Reel.tsx`, `Cover.tsx`, `BilibiliCover.tsx`).
