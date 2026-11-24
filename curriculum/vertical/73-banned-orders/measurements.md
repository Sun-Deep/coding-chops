# Measurements

Every Postgres result on screen is from `runs/subquery-01.json`, made by `scripts/measure-subquery-delete.mjs` on 24 Nov 2026 on an Apple M5 Pro, PostgreSQL 15.13 (Homebrew), on a fresh throwaway cluster. The tables are made up: `orders` has 1,000,000 rows over 50,000 users, with `user_id = (id % 50000) + 1`; `banned_users` has 12 rows with columns `id` and `reason`. Every DELETE runs inside BEGIN and is rolled back, so each case starts from the same million rows.

| Case | Result | On screen |
| --- | --- | --- |
| The job's line, nobody banned | `DELETE 0` | the cleanup log, "until today 0 rows" |
| The same line, twelve banned | `DELETE 1000000`; 0 rows left inside the transaction; 1,000,000 after ROLLBACK | frame 0, "since 09:12 12 rows" |
| `EXPLAIN VERBOSE` of that line | the scan of `banned_users` outputs `orders.user_id` | the plan, stem 6 |
| The inner query alone | `ERROR: column "user_id" does not exist` | the last line |
| With aliases, `b.user_id` | `ERROR: column b.user_id does not exist`, `HINT: Perhaps you meant to reference the column "o.user_id".` | stem 11 (the `LINE 1` echo and caret are left out) |
| Taking the hint, `o.user_id` | `DELETE 1000000` | "the hint" pane, stem 12 |
| The right line, `b.id` | `DELETE 240`, the twelve users' orders and no others | stem 13 |

The "every order" pane works three orders through by the same formula: order 1 has user_id 2, and the subquery returns 2 twelve times. "1,000,000 of 1,000,000 true" is the DELETE count. The cron line, the log dates, 09:12, 21:47 and "next run 25 Nov" are the story; only the DELETE counts on those lines are measured.
