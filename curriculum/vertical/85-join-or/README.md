# Vertical 85: one OR in a JOIN

Status: rendered and checked on 8 Dec 2026 (`review.md`) for Wednesday 10 Dec at 8:00 AM (week 1 of `docs/research/2026-12-07-growth-plan.md`, the "inside a daily tool" slot). Waiting on the creator's watch. Nothing is committed.

The first cut in the split layout the creator approved for code reels (`docs/research/2026-12-08-layouts.md`): the query in a code card at the top for the whole cut, Egg and Potato's counter below it in Blender, plain subtitles. 51.7 s, voiced.

The board meeting starts in five minutes and Egg's sales report has been loading for almost six. Her JOIN matches each order on the customer ID or, for guest orders, on the email. The email column has no index, so with that OR Postgres can't look anything up: it checks every order against every customer, 200,000 × 50,000, ten billion pairs. Potato splits it into two joins glued with UNION ALL and it runs in 40.5 ms. The tag: it was instant on her laptop because her laptop has twelve orders.

On the counter, orders are kitchen tickets on a spike and customers are cards in a recipe box; Egg flips the whole box for every ticket. The fix is an egg carton: the cards drop into its cups in one pass, and a ticket goes straight to its cup.

## Files

- `script.md` the dialogue, as recorded, and the facts that must stay exact.
- `runs/join-01.json` from `scripts/measure-join-or.mjs`: both plans, both times, the pair count, the row check, and the same OR join with an index on email.
- `audio/` the take, its map, captions and envelope; `recording.md` how it was made.
- Film: `scripts/blender/join-or/look.py` (set, cast, props) and `film.py` (animation), rendered by `render.sh` to `out/vr85/film/`, encoded to `public/vr85/film.mp4`.
- Reel: `src/vertical/85-join-or/` (`Reel.tsx`, `Cover.tsx`, `BilibiliCover.tsx`; `Split.tsx` and `LayoutMock.tsx` are the approved layout stills).
