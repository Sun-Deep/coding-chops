# Script

Status: approved 15 Dec 2026, for Wednesday 16 Dec at 8:00 AM Kathmandu. The creator brought a longer, livelier draft, and this is the merge of the two: their seagull topper, bouncer picture, noon-and-two realisation, "doesn't know about the kids" and "you'll be back", cut to about 215 words.

Pip and Mochi run two ice cream carts on a boardwalk at the end of the day. Pip wrote the query that adds up both carts. The jar holds the money for ten ice creams and his report says eight. The code card sits above the boardwalk, as in VR91.

The shape, checked against the last two episodes. VR91 opened on Pip proud of a one-line change, the printer proved him wrong, a guess the viewer shares got corrected, and it ended on a cost nobody can undo. VR90 was a silent cheat sheet. This one opens on the mismatch itself, the jar against the report, with no setup line. Pip fails with an excuse first (the seagull), then finds the copied rows himself. The last beat turns the lesson around: plain UNION is the right tool the day the duplicates are people, not sales.

Every number is from `runs/union-01.json` (PostgreSQL 15.13).

## Copy for ElevenLabs

```text
Mochi: Thirty-three dollars in the jar, Pip, which is ten ice creams. So why does your report say we only sold eight?
Pip: It wasn't my fault! A seagull swooped down and took two cones out of my hand while I was counting.
Mochi: Then he was a very polite thief, because he left the exact change. Stop blaming the wildlife and read me your query.
Pip: It takes the flavor and the price from both carts and stacks them together with UNION.
Mochi: UNION doesn't just stack them. It works like a bouncer, and it throws out any row that's an exact copy of one it already let in.
Pip: But we didn't have copies. Wait, I sold a three dollar vanilla at noon, and you sold one at two.
Mochi: And we both sold a three dollar chocolate. You only gave it flavor and price, so it saw twins and kept one of each. Six dollars, gone.
Pip: Those were four completely different kids!
Mochi: The database doesn't know about the kids, it only sees the columns you give it. UNION ALL keeps every row, and it's faster, because it never hunts for copies.
Pip: Ten sales, thirty-three dollars! Okay, plain UNION is dead to me.
Mochi: You'll be back the day you mail a coupon to both carts' customers and every regular gets two.
```

About 215 words, so about 75 seconds with the pauses.

## On screen

- The code card, typed at a person's pace while Pip reads it:

  ```sql
  -- daily_report.sql
  SELECT flavor, price FROM pip_cart
  UNION
  SELECT flavor, price FROM mochi_cart;
  ```

- The status pill under it: `8 rows · $27`, against the jar's `$33`.
- The checkable moment, the largest thing in the frame while Mochi explains: the ten rows, both carts stacked, with `vanilla 3` and `chocolate 3` lit twice in orange. The second copy of each is struck out and the count drops from 10 to 8.
- The fix on the card: `UNION` becomes `UNION ALL`, and the pill reads `10 rows · $33`.
- On the boardwalk, each sale is a paper slip on the cart's spike. On "stacks" all ten fly into one pile on the tray. The two copies rise out of it, and under UNION the second of each blows away over the rail. Under UNION ALL they blow back.
- The faces act through every line, speaking and listening: brows, lids, gaze, ears and mouth shape follow what each one feels.

## Facts that must stay exact

- Pip's cart: vanilla 3, chocolate 3, mango 4, strawberry 3, lemon 3. Mochi's cart: vanilla 3, pistachio 4, chocolate 3, coffee 4, cherry 3.
- UNION returns 8 rows totalling $27. UNION ALL returns 10 rows totalling $33. The $6 is one vanilla and one chocolate.
- UNION compares the selected columns, not the sale. With the sale id selected, UNION keeps all 10 rows (`with_id`).
- UNION drops copies inside one list too, not only across the two (`within_one`: 6 rows in, 5 out).
- UNION ALL is cheaper because it skips the step that finds copies: a million distinct rows a side took 357 ms with UNION and 120 ms with UNION ALL, best of five, on PostgreSQL 15.13 on this Mac. The script says "faster" and shows no time.
- The coupon case: two regulars on both lists, UNION mails 4 coupons, UNION ALL mails 6.
