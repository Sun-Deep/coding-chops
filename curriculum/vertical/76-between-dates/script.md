# Script

Status: written and finalized 1 Dec 2026 without a review round; the creator asked for a voiced cut a little over a minute, built in Remotion without Blender, for posting the same day. In the voice copy, code is written the way it is said; the captions spell it as code through `audio/caption-corrections.json`.

Working title: Our November report says Cyber Monday made $0.

Egg and Potato, the cast from VR75, as voices with small flat drawings of their faces beside the captions.

## The mistake

```sql
SELECT count(*), sum(total) FROM orders
WHERE created_at BETWEEN '2026-11-01' AND '2026-11-30';
```

`created_at` is a timestamp. `'2026-11-30'` is read as 2026-11-30 00:00:00, so BETWEEN ends at the first instant of 30 November. Cyber Monday was 30 November 2026. Every one of its 4,100 orders is left out, $366,642.92.

## Why this topic

Today is 1 December, the day November reports get run. BETWEEN on dates is a line almost everyone has typed, and the cost fits in one plain sentence: the biggest sales day of the year is missing. It is the series' shape that works (a line the viewer types, a huge plain consequence) with a cause most people never check.

## Why this shape

- **0:00.** Cyber Monday made $0, on the report.
- **The rule, checkable.** '2026-11-30' means midnight. The month's bars with the range drawn over them, ending at the left edge of the 30th; then the 30th opened up as a day, the end flag at 00:00:00, and everything after it out.
- **Worse.** 4,100 orders, and the report already went to the investors.
- **The trap.** Her fix, end at 23:59:59, still loses the last second: 12 orders with microseconds in their timestamps.
- **The save.** `>= '2026-11-01' AND < '2026-12-01'`: no last second to guess, and an order at 00:00:00.000412 on 1 December is outside.
- **The habit.**

Checked against VR74 and VR75: no interview, no double-run trap, no orders kept. The danger moves on every line.

## Copy for ElevenLabs

```text
Egg: Potato, our November report says Cyber Monday made zero dollars!
Potato: Zero? Cyber Monday was our biggest day of the whole year.
Egg: I wrote created at between November first and November thirtieth, so the thirtieth is in there.
Potato: Only its first instant. November thirtieth means midnight, so every order after twelve AM is left out.
Egg: That's four thousand one hundred orders, and the boss already sent this report to the investors!
Potato: Then fix it before they read it.
Egg: Easy, I'll end it at eleven fifty nine and fifty nine seconds.
Potato: That still loses the last second. Our timestamps keep microseconds, and twelve orders landed in it.
Egg: Then how do I ask for all of November?
Potato: Greater than or equal to November first, and less than December first. December first at midnight is never a November order.
Egg: One point three three million, Cyber Monday included. Sending it to the boss now.
Potato: Good. For any time range, start with greater than or equal, and end with less than the next day.
```

Each line is one stem, `stem-01` to `stem-12`. 167 words, about 62 seconds at VR75's pace.

## How it should sound

Tags are in `audio/tags.json`. Egg is Laura, Potato is Roger, as in VR75.

## On screen

The dark canvas. The headline in frame zero, the query under it in editor colours, the month as thirty bars of revenue with the range drawn over them, the total as the readout, the receipt under it, the captions on the narration baseline with the speaker's face beside them.

Orange marks what the range leaves out and why: the 30th's bar, the end flag, the missing orders, the 12 dots in the last second.

## Facts that must stay exact

- A date literal compared to a timestamp is cast to that date at 00:00:00. PostgreSQL 15 returns `2026-11-30 00:00:00` for `'2026-11-30'::timestamp`.
- `BETWEEN a AND b` includes both ends, so it includes 2026-11-30 00:00:00 itself and nothing after it.
- The run: BETWEEN returns 10,800 orders, $968,692.42. Cyber Monday is 4,100 orders, $366,642.92. Ending at 23:59:59 returns 14,888 and misses 12 orders, $1,043.36. The half-open range returns 14,900, $1,335,335.34, and leaves out the two orders on 1 December.

The shop, Egg, Potato, the boss and the investors are the story. The orders are made up and seeded. Every number on screen comes from `runs/report-01.json`.
