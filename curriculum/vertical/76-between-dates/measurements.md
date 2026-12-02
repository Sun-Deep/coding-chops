# Measurements

Every number on screen is from `runs/report-01.json`, made by `scripts/measure-between-dates.mjs` on 1 Dec 2026, PostgreSQL 15.13 (Homebrew) on an Apple M5 Pro, a fresh throwaway cluster in UTC. Orders are made up and seeded (`setseed(0.76)`): 300 a day, 2,400 on Black Friday, 3,200 on Cyber Monday plus 900 in its last minute, and two on 1 December.

| Case | Result | On screen |
| --- | --- | --- |
| `BETWEEN '2026-11-01' AND '2026-11-30'` | 10,800 orders, $968,692.42 | the total under the calendar |
| Cyber Monday | 4,100 orders, $366,642.92 | "4,100 orders outside" on the clock; the 30th's pile |
| `... AND '2026-11-30 23:59:59'` | 14,888 orders | "14,888 orders inside" |
| The last second | 12 orders, $1,043.36, each with its microseconds | the 12 dots on the last-second line |
| `>= '2026-11-01' AND < '2026-12-01'` | 14,900 orders, $1,335,335.34 | the final total |
| 1 December's first order | 2026-12-01 00:00:00.000412, outside the range | the coin in the Dec 1 square |

The coin piles are each day's revenue at one coin per $13,600 (`per_day`); the clock's dots are Cyber Monday's orders by hour at one dot per ten (`cyber_monday_per_hour`).
