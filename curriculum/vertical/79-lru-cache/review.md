# Review

5 Dec 2026. `out/vertical/vr79-lru-cache.mp4`, 1080 x 1920, 30 fps, 2:59.8. Loudness -22.8 LUFS, peak -4.8 dBFS.

## Checked

- A frame every half second, start to end, then 31 frames at full size. No text overlaps; code lines fit the editor; nothing below y 1000 crosses x 930.
- Frame 0 is the failing test: the six calls, the shelf with key 1 gone, and `get(1) → -1` at the biggest size on screen.
- The three stops: the count runs 3, 2, 1 over 2.7 s, the right chip lights on the candidate's first word of the answer, and the board behind is blurred and darkened.
- Both test runs step through `runs/lru-01.json` call by call; the shelf is the Map's key order after each call. The replay in stem 11 shows key 1 not moving and then pushed out.
- Every number traced to `runs/lru-01.json` (`measurements.md`).
- Orange is what breaks: the evicted key, the wrong results, the array's cost, the single link's walk, the tail being evicted.
- Captions on the baseline at 1460 with the speaker's face; the last line large.
- Both covers: the 9:16 inside the square, the Bilibili card.

## Fixed before sending

- The first layout sat in the top half of the frame with small boxes; the shelf, chips, list and chart were enlarged and moved down to fill 420 to 1230.
- The board was empty while Egg read the test calls and while she asked the follow-up; keys now go in as she reads them, and a plain hash map scatters the keys out of order.
- The shelf's reset before the first run used the eviction style and looked like a failure; it now fades.
- `put(1, 1)` rendered as `put(1,1)` in the chips: a flex container dropped the spaces.
- The two bypass arrows in the linked list crossed each other; both now arc over the gap.
- Key 3 from the board showed through the second stop's panel; the panel is darker. It is still faintly visible at full brightness.

## Not checked

- The voice and the typing together by ear: that each line is typed while it is said, and that the stops' ticks sit on the count.
- Phone speaker, muted watch on a phone, the Chinese on the Bilibili cover.
