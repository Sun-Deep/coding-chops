# Publishing

Not posted. Publication requires the creator's understanding check and full phone review, muted and with sound.

Composition: `VR73-BannedOrders`. Cover: `VR73-Cover`.
Video: `out/vertical/vr73-banned-orders.mp4`, 1080 x 1920, 30 fps.
Cover: `out/vertical/vr73-banned-orders-cover.png`.

## Title

I deleted 12 banned users' orders. It deleted all 1,000,000.

## Caption

```text
banned_users has no user_id column, and SQL didn't complain. The subquery quietly borrowed the column from orders, so every order matched.

#sql #postgresql #database #programming
```

## First comment

```text
Catch it before it runs: select the subquery on its own.

SELECT user_id FROM banned_users;
ERROR: column "user_id" does not exist

And alias every column: (SELECT b.id FROM banned_users b)

Our run: Postgres 15, made-up tables, every delete rolled back. Run committed.
```

## Bilibili

Cover: `VR73-Bilibili-Cover`, rendered to `out/vertical/vr73-banned-orders-bilibili-cover.png`. English title and caption, unchanged.

Tags, ten:

```text
sql, postgresql, database, subquery, programming, coding, software engineering, backend, mysql, 3D animation
```
