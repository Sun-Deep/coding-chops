# Measurements

Every number on screen is from `runs/sale-01.json`, made by `scripts/measure-half-price.mjs` on 26 Nov 2026 on an Apple M5 Pro, PostgreSQL 15.13 (Homebrew), on a fresh throwaway cluster. The catalogue is made up and seeded: 6,000 products over eight brands and five categories; product 1000 is set to a $130.00 Nike shoe. `products_backup` is a copy taken before anything runs, last night's backup in the story.

| Case | Result | On screen |
| --- | --- | --- |
| The catalogue | 2,160 shoes, 270 Nike shoes, 90 Nike bags, 1,890 shoes of other brands | the backup pane, stems 8 and 9 |
| `EXPLAIN` of the typed UPDATE | `Filter: ((category = 'shoes'::text) OR ((category = 'bags'::text) AND (brand = 'Nike'::text)))` | stem 4 |
| The UPDATE as typed | `UPDATE 2250`; product 1000 goes to $65.00 | frame 0, the price pane |
| Nine changed rows, one per brand | `runs/sale-01.json` `wrong.sample` | the price pane, stems 1 to 3 |
| 41 orders for half-price shoes that were never on sale | paid $2,195.00, list $4,389.59, lost $2,194.59; each order's brand, list price and price paid | the order feed and the orders pane |
| The bracketed UPDATE on top, rolled back | `UPDATE 360`; product 1000 goes to $32.50 | "running it again", stems 6 and 7 |
| Restore from the backup | `UPDATE 2250`; 0 prices differ after it | stem 8 |
| The bracketed UPDATE, once | `UPDATE 360`; product 1000 is $65.00; 0 prices off the sale changed | stem 9 |

`2 + 3 × 4 = 14` is arithmetic, not a measurement. The order times, one every 0.45 s, and "Fri 06:02" are the story; the orders' contents and sums are measured.
