# Script

Status: written and finalized 26 Nov 2026 without a review round, at the creator's request ("you dont need to get approval from side for script"). In the voice copy, code is written the way it is said; the captions spell it as code through `audio/caption-corrections.json`.

Working title: I put Nike on half price and every shoe in the store went half price.

New cast, asked for by the creator: Egg (she) and Potato (he), built in Blender for this episode. Egg runs the shop's Black Friday sale; Potato is the one who has seen this before. Black Friday is 27 Nov 2026, the day after this was written.

## The mistake

The sale is for Nike shoes and Nike bags. She writes:

```sql
UPDATE products SET price = price * 0.5
WHERE category = 'shoes' OR category = 'bags' AND brand = 'Nike';
```

AND binds tighter than OR, the way multiplication binds tighter than addition, so Postgres reads `category = 'shoes' OR (category = 'bags' AND brand = 'Nike')`: every shoe of every brand, or Nike bags. 2,250 prices change instead of 360.

## Why this topic

The page's hits are lines a viewer types themselves with a huge plain consequence: DELETE with no WHERE (270K), the login injection (102K), one column (36K). Everyone who writes SQL has written a WHERE with an AND and an OR in it, and most have never thought about which one goes first. The consequence fits in one sentence a non-programmer understands, and Black Friday makes it this week's story.

## Why this shape

Each line makes it worse until the save:

- **0:00.** Every shoe in the store is half price. `UPDATE 2250` on the screen and every shoe box's tag flips orange.
- **The rule, with a check the viewer can do.** AND before OR, like times before plus. The plan Postgres prints puts the brackets in itself, and beside it `2 + 3 × 4 = 14`.
- **Worse.** People are buying them right now.
- **The trap.** Her fix is to add brackets and run it again. Every Nike item is already half price, so the $130 shoe would go to $32.50.
- **The save.** Prices back from last night's backup, then the sale once: `UPDATE 360`.
- **Too late for someone.** 41 orders were placed at half price. They keep them; it cost $2,194.59.
- **The habit:** any WHERE with an OR gets brackets.

Checked against VR73 and VR74: no BEGIN callback, no nightly job, no interview, no "what did you type". The danger moves forward on every line.

## Copy for ElevenLabs

```text
Egg: Potato, every shoe in our store just went half price!
Potato: Every shoe? The Black Friday sale was only for Nike shoes and Nike bags.
Egg: That's what I wrote! Category is shoes or category is bags, and brand is Nike.
Potato: But SQL does AND before OR, the way you multiply before you add, so it read every shoe, or Nike bags.
Egg: It changed over two thousand prices, and people are buying them right now! I'll add brackets and run it again.
Potato: Don't! Every Nike item is already half price, so running it again halves them a second time.
Egg: So that hundred and thirty dollar Nike would sell for thirty two fifty.
Potato: Put every price back from last night's backup first, and then run the sale once, with brackets.
Egg: Okay, every price is back, and the sale changed three hundred and sixty, only Nike shoes and Nike bags.
Potato: And the forty one orders people already placed at half price?
Egg: We keep them. Losing twenty two hundred dollars is better than forty one angry customers on Black Friday.
Potato: Good. From now on, any WHERE with an OR in it gets brackets, even when you're sure.
```

Each line is one stem, `stem-01` to `stem-12`, in this order. 189 words. At VR73's pace, 2.7 words a second, that is about 70 seconds.

## How it should sound

Tags are in `audio/tags.json`, one per line. Egg is Laura (young, quick, a little sassy); Potato is Roger (laid-back, resonant). Neither is Tara's or Ravi's voice.

| Stem | Who | Direction |
| ---: | --- | --------- |
| 01 | Egg | Panicked, reading it off the screen. |
| 02 | Potato | Confused, really asking. |
| 03 | Egg | Defensive, reading her own line back. |
| 04 | Potato | Calm, the rule he learned once. |
| 05 | Egg | Horrified and fast, then already reaching for the keys. |
| 06 | Potato | Sharp on "Don't", then quick. |
| 07 | Egg | Stunned, slow. |
| 08 | Potato | Steady, giving the order. |
| 09 | Egg | Relieved and focused. |
| 10 | Potato | Quiet. |
| 11 | Egg | Resigned, then a little proud of the decision. |
| 12 | Potato | Warm. |

## On screen and in the room

A kitchen counter at night, at the size of an egg and a potato. Behind them, an open laptop as big as a wall; its screen is the `VR75-Screen` Remotion composition mapped onto it frame by frame. Left pane, her SQL session; right pane, whatever the line is about. In front of them on the counter, the store's stock as a shelf of small shoe boxes, each with a white price tag: black boxes are Nike, kraft boxes every other brand. Two tote bags hang at the end, one black (Nike).

Orange means a price the UPDATE halved, on the tags and on the screen. Nothing else is orange.

- **Frame 0:** both of them, the screen with `UPDATE 2250`, the shelf in front. Every tag flips to orange in a wave from the first frames.
- **Stem 03:** her WHERE, large, read word by word.
- **Stem 04, the checkable moment:** the plan's `Filter:` line with Postgres's own brackets around `category = 'bags' AND brand = 'Nike'`, and `2 + 3 × 4 = 14` beside it.
- **Stem 05:** an order feed fills on the right pane; a receipt printer on the counter prints.
- **Stem 06 to 07:** what running it again does: $130.00, $65.00, $32.50 for the one Nike shoe.
- **Stem 08 to 09:** the restore, `UPDATE 2250`, every tag flips back to white; the bracketed sale, `UPDATE 360`, only the black boxes and the black bag flip orange.
- **Stem 10 to 11:** 41 orders, paid $2,195.00 against $4,389.59, lost $2,194.59.
- **Stem 12:** the WHERE with its brackets.

## Facts that must stay exact

- In SQL, AND has higher precedence than OR. `a OR b AND c` is `a OR (b AND c)`. This is in the SQL standard and in every major database; we only measured PostgreSQL 15.13.
- `EXPLAIN` on the typed UPDATE prints `Filter: ((category = 'shoes'::text) OR ((category = 'bags'::text) AND (brand = 'Nike'::text)))`.
- The typed sale changes 2,250 rows: 2,160 shoes of all brands and 90 Nike bags. The sale meant 360: 270 Nike shoes and 90 Nike bags. 1,890 shoes of other brands were halved.
- Running the bracketed sale on top halves every Nike shoe and bag again: the $130.00 shoe goes to $65.00, then $32.50.
- Restoring from the backup changes 2,250 rows back, and after it no price differs from the backup.
- The bracketed sale run once changes 360 rows, all Nike shoes and bags, and the $130.00 shoe is $65.00.
- 41 orders at half price paid $2,195.00 for shoes listed at $4,389.59: $2,194.59 lost.

The shop, Egg, Potato, the 41 orders and the backup are the story. The catalogue is made up and seeded. Every number on screen comes from `runs/sale-01.json`.
