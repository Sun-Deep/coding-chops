# Script

Status: approved by the creator 24 Nov 2026. In the voice copy, code names are written the way they are said ("the banned users table", "user ID"); the captions spell them as code through `audio/caption-corrections.json`.

Episode 10 of Days Since Last Incident. Working title: I deleted 12 banned users' orders. It deleted all 1,000,000.

Back to SQL after four episodes away from it. VR64 (DELETE with no WHERE, 270K), VR67 (login injection, 102K) and VR66 (one column, 36K) are lines the viewer types. The flops since were about things the viewer doesn't do. This is the same shape as VR64, one line and every row gone, with a cause most developers have never heard of.

Tara bans twelve users for chargeback fraud and deletes their orders with a line she copied from the nightly cleanup job:

```sql
DELETE FROM orders WHERE user_id IN (SELECT user_id FROM banned_users);
```

`banned_users` has `id`, not `user_id`. SQL doesn't raise an error. A column a subquery can't find in its own tables is looked up in the outer query, so `user_id` there means `orders.user_id`, and every order is in a list of its own user ID.

## Why this shape

Hook, conversation, hook again, as the creator asked for VR72:

- **Hook 1, 0:00.** `DELETE 1000000` on the screen, with the twelve banned names above it.
- **Conversation.** She typed BEGIN this time, a callback to VR64 that pays regulars, so nothing is lost yet. Why didn't it fail? The subquery borrowed the column. The query plan shows it: inside the subquery, Postgres is reading `orders.user_id`. That's the checkable moment, at the largest size in its shot.
- **Hook 2, about 0:27.** The line came from the nightly job, which runs at two with no BEGIN. It has run since March without deleting anything, because an empty list matches nothing. Today the list has twelve names.
- **Conversation.** The fix: a short table name in front of every column, so a wrong name is an error, not every row.
- **Hook 3, about 0:44.** It is an error now, and Postgres's hint offers `o.user_id`, which is the same mistake again. Taking the hint deletes all one million.
- **Ending on the habit, not the win:** run each subquery on its own, because one that fails alone is borrowing.

Checked against VR64, VR70 and VR72. There is no "what did you type" and no callback joke at the end. The danger moves on every line: rows gone, then the 2 AM job, then a helpful hint that is the trap.

## Copy for ElevenLabs

```text
Tara: Ravi, I went to delete twelve banned users' orders, and Postgres says it deleted one million!

Ravi: That's every order we have. Tell me you typed BEGIN first.

Tara: I did. But the banned users table doesn't even have a user ID column, so why didn't it fail?

Ravi: Because a subquery that can't find a column quietly borrows it from the outer query.

Tara: So every order checked its own user ID against itself?

Ravi: Yes, look at the plan. Inside the subquery, it's reading orders dot user ID.

Tara: Wait, I copied this line from the nightly cleanup job, and that runs at two without a BEGIN!

Ravi: It's run every night since March. Why hasn't it wiped us already?

Tara: Because nobody was banned until today, and an empty list matches nothing. Tonight it has twelve names.

Ravi: Then fix it now. Put a short table name in front of every column.

Tara: Okay, now it's an error, and the hint says I probably meant o dot user ID!

Ravi: Don't take that hint, it's the same mistake again. You want b dot ID.

Tara: Two hundred and forty orders, just those twelve users, and it's committed long before two.

Ravi: Good. Now run every subquery in that job on its own, because if one fails alone, it's borrowing.
```

Each paragraph is one stem, `stem-01` to `stem-14`, in this order. 203 words. At VR72's pace (185 words in 61.4 s) that is about 67 seconds, a little over a minute. If the take runs long, cut "Tonight it has twelve names" last, because hook 2 needs it; cut "Wait," and "just those twelve users" first.

## How it should sound

| Stem | Who  | Direction |
| ---: | ---- | --------- |
|   01 | Tara | Panicked, fast, reading the number off the screen. |
|   02 | Ravi | Slow, then urgent on "BEGIN". |
|   03 | Tara | A breath of relief, then confused and a little angry. |
|   04 | Ravi | Flat, the way you state a rule you learned the hard way. |
|   05 | Tara | Slowly, working it out. |
|   06 | Ravi | Pointing, quiet. |
|   07 | Tara | Horrified, faster than anything before it. |
|   08 | Ravi | Puzzled, really asking. |
|   09 | Tara | Getting it, and the last sentence lands cold. |
|   10 | Ravi | Firm, no hurry. |
|   11 | Tara | Pleased, then hopeful about the hint. |
|   12 | Ravi | Sharp on "don't", then calm. |
|   13 | Tara | Relieved, almost laughing. |
|   14 | Ravi | Warm, the last clause slow. |

## On screen and in the room

The night office from VR68 to VR72, both of them at the desk. The wall screen is built in Remotion (`VR73-Screen`) and mapped onto the screen frame by frame, the way VR72's chat was. Left, her psql session; right, a pane for whatever the line is about.

- **Frame 0:** both of them, the left pane over them, the rack of order slips in front. The DELETE is already typed; `DELETE 1000000` prints in orange at 0.45 s and every slip topples.
- **Stem 03 to 04:** `id | reason` lights up in the `banned_users` pane, the subquery's `user_id` turns orange, and `orders.` slides in front of it on "borrows".
- **Stem 05:** orders 1 to 3 worked through, each user_id in a list of itself, then "1,000,000 of 1,000,000 true".
- **Stem 06, the checkable moment:** `EXPLAIN VERBOSE`, and the line `Output: orders.user_id` under `Seq Scan on public.banned_users`, large and orange.
- **Stem 07 to 09:** the crontab line, `cleanup.sql` with no BEGIN, the log of `DELETE 0` since March, then `0 rows` against `12 rows`.
- **Stem 10:** her ROLLBACK, and the slips stand back up. She types the aliased line.
- **Stem 11:** the error and its HINT as Postgres prints them, without the `LINE 1` echo. psql's prompt turns to `shop=!#`.
- **Stem 12:** the right pane shows what taking the hint does: `DELETE 1000000`. She rolls back and edits `b.user_id` to `b.id`.
- **Stem 13:** `DELETE 240`; the two stamped slips fall and the rest stand. `COMMIT`.
- **Last line:** the inner query run alone, failing with `column "user_id" does not exist`.

## Facts that must stay exact

- An unqualified column in a subquery resolves to the nearest query level that has a column of that name. If the subquery's own table doesn't have it, the outer table's column is used and the subquery becomes correlated. This is standard SQL, not a Postgres quirk; MySQL, SQL Server, SQLite and Oracle resolve it the same way. On screen we only claim what we ran, Postgres 15.
- `x IN (empty set)` is false, so the job deletes nothing while `banned_users` is empty.
- With an alias, `b.user_id` raises `column b.user_id does not exist`, and Postgres 15's hint offers `o.user_id`. Using `o.user_id` deletes every order again.
- A DELETE inside BEGIN can be rolled back. The nightly job has no BEGIN, so it commits as it runs.

Tara, Ravi, the twelve users, the fraud, March and the two o'clock job are the story. The tables are made up. Every number on screen comes from the run.

## What was measured

`scripts/measure-subquery-delete.mjs` on a fresh Postgres 15.13 cluster on this Mac, written to `runs/subquery-01.json`. One million orders across 50,000 users, twelve banned users, every DELETE inside BEGIN and rolled back:

| Case | Result |
| --- | --- |
| The job's line, nobody banned | `DELETE 0` |
| The same line, twelve banned | `DELETE 1000000`, 0 rows left in the transaction, 1,000,000 after ROLLBACK |
| The plan | the subquery's scan of `banned_users` outputs `orders.user_id` |
| The inner query alone | `ERROR: column "user_id" does not exist` |
| With aliases, `b.user_id` | `ERROR: column b.user_id does not exist`, `HINT: Perhaps you meant to reference the column "o.user_id".` |
| Taking the hint, `o.user_id` | `DELETE 1000000` |
| The right line, `b.id` | `DELETE 240`, the twelve users' orders and no others |
