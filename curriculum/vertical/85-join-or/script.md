# Script

Status: written 8 Dec 2026 after the creator approved the split layout and said to build it. Roles stay fixed: Potato the dry skeptic who finds it, Egg the eager one who wrote it. The mistake happens on screen in the first line (the report is still loading), every line after adds stakes or the reason, and the last line lands on something every developer has lived.

Every number spoken or shown is from `runs/join-01.json`.

## Copy for ElevenLabs

```text
Egg: Potato, the board meeting starts in five minutes, and the sales report has been loading for almost six minutes!
Potato: It's one JOIN, Egg. Two tables.
Egg: Orders and customers! I match each order on the customer ID, or on the email, for guest orders.
Potato: Is the customer email indexed?
Egg: Should it be?
Potato: Then with that OR, Postgres can't look anything up. It takes every order and checks it against every customer.
Egg: We have fifty thousand customers.
Potato: And two hundred thousand orders. That's ten billion checks.
Egg: For one report.
Potato: Split it. Join on the ID, join the guests on their email, and glue the two with UNION ALL.
Egg: Forty milliseconds?!
Potato: Each half builds a lookup once, so every order goes straight to its customer.
Egg: But it ran instantly on my laptop!
Potato: Your laptop has twelve orders.
```

## Facts that must stay exact

- The slow query ran 382.5 s (6 min 22 s). The card's timer starts at 5:46 and Egg says "almost six minutes"; the query is cancelled before it would have finished.
- The fast query's median is 40.5 ms, said as "forty milliseconds" and shown as 40.5 ms.
- The slow query is a nested loop with the whole OR as its join filter: 200,000 orders × 50,000 customers = 10,000,000,000 pairs tested.
- It is slow because `customers.email` has no index. With an index the same OR join probes both indexes per order; that time is in the run as `indexed` and is not claimed on screen.
- The UNION ALL version returns the same rows (checked row by row on a shop a tenth the size, and by count at full size) and uses two hash joins.
