# Measurements

From `runs/wipe-01.json`: `scripts/measure-agent-wipe.mjs`, 8 Dec 2026, PostgreSQL 15.13 (Homebrew) on a fresh local cluster with default settings, Apple M5 Pro. A made-up, seeded shop: 49,963 customers and 37 test accounts (`@test.example`), 200,000 orders with a foreign key to users. Last night's backup is a `pg_dump -Fc`; then the day's 412 signups and 1,834 orders are added, so "since the backup" is real rows.

| What | Result | On screen |
| --- | --- | --- |
| Before | 50,412 users, 201,834 orders | "was 50,412", "was 201,834" |
| What she asked for, on a copy | `DELETE FROM users WHERE email LIKE '%@test.example';` → `DELETE 37` | "37 rows", "37 test users" |
| The agent's command, as the owner | `TRUNCATE users CASCADE;` → `TRUNCATE TABLE`, `NOTICE: truncate cascades to table "orders"`, 2.1 ms (1.9 ms in a first run) | the card, "2 ms" in the headline and the cover |
| After | 0 users, 0 orders | the counts |
| Restore of last night's dump | 50,000 users and 200,000 orders back, in 157 ms (848 ms in a first run) | `pg_restore`, the counts |
| Lost | 412 users and 1,834 orders, everything since the backup | "1,834 orders not in backup", spoken in full |
| A role with SELECT only | the same TRUNCATE and the DELETE: `ERROR: permission denied for table users`; it can still count the 37 test accounts | the card |

"Fifty thousand customers and two hundred thousand orders" in the dialogue round 50,412 and 201,834. The days sign's 41, the agent's words and the `prod-db` host name are the story, not measurements.
