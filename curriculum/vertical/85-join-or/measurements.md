# Measurements

From `runs/join-01.json`: `scripts/measure-join-or.mjs`, 8 Dec 2026, PostgreSQL 15.13 (Homebrew) on a fresh local cluster with default settings, Apple M5 Pro. The shop is made up and seeded: 50,000 customers (`id` primary key, `email` with no index) and 200,000 orders, every tenth a guest checkout with an email and no `customer_id`. Tables ANALYZEd, cache warm.

| What | Result | On screen |
| --- | --- | --- |
| Egg's query, `ON o.customer_id = c.id OR o.email = c.email` | Nested Loop, Join Filter on the whole OR | the card, rows 4 and 5 lit |
| pairs it tests | 10,000,000,000 (9,999,800,000 removed by the filter + 200,000 kept) | "10,000,000,000 pairs", "ten billion checks" |
| its time, EXPLAIN ANALYZE with timing off | 382,488 ms, 6 min 22 s | the running timer stays under it; the cover's "6 min 22 s" |
| the UNION ALL version | two Hash Joins | the rewritten card |
| its time, five runs | 40.86, 40.43, 40.30, 40.55, 40.80 ms; median 40.5 ms | "done in 40.5 ms", "forty milliseconds" |
| same rows | 200,000 both ways at full size; row by row on a tenth-size shop, 0 rows in one and not the other | not on screen |
| the OR join with an index on email | 129 ms, BitmapOr | not on screen; recorded so the reel claims no more than it shows |

The card's timer reads 5:41 at frame 0 and stops being shown at 6:11, when the pair count replaces it; the query was cancelled before its 6:22. The wall clock (8:55) and "the board meeting starts in five minutes" are the story. "Twelve orders" on her laptop is the joke, not a measurement.
