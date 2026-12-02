# Review

27 Nov 2026. `VR75-HalfPrice`, rendered to `out/vertical/vr75-half-price.mp4`: 1080 x 1920, 30 fps, 1:09.4. Built from 2,081 Blender frames in `out/vr75/kitchen/`, encoded to `public/vr75/kitchen.mp4`. The tablet's picture is `VR75-Screen`, rendered as 2,081 frames and swapped onto the screen one frame at a time.

Not publish-ready until the creator has watched it end to end and passed the understanding check.

## Checked

- Contact sheets of every 10th frame of the reel with captions, start to end, twice: after the first full render and after the fixes below.
- Every frame of three one-second stretches: the opening into the shelf cut, the restore wave, and the sale landing on the Nike boxes.
- Captions sit at y 272 to about 430. In every pane shot the pane starts below the caption. In every face shot and the shelf shot the eyes sit below the caption. No tablet text sits at the top edge of a face or shelf shot.
- The tablet's code reads at phone size: 64 px type on the tablet, about 49 px in a pane shot at 1080 wide. No code line passes 33 characters.
- Orange means a halved price and what halved it: UPDATE 2250, the brackets Postgres reads, the halved prices, the lost money, the Nike tags on UPDATE 360. Nothing else in a teaching frame is orange.
- Every number on screen is from `runs/sale-01.json`: UPDATE 2250, 2,160 + 90, 360, the nine sample rows, the plan's Filter line, $130.00 / $65.00 / $32.50, the restore's UPDATE 2250 and 0 left, UPDATE 360 with 0 off the sale, 41 orders, $4,389.59, $2,195.00, $2,194.59, and each order's brand and prices.
- The shelf: every tag turns orange in a wave just after the cut to the shelf, back to white on the restore, and only the black Nike boxes and the black bag turn orange on UPDATE 360.
- Loudness: -21.7 LUFS integrated, loudness range 5.2 LU, peak -3.2 dBFS.

## Fixed before sending

- The first full render had the tablet's code at about 25 px on a 1080-wide frame and the pane shots mostly black. The type went from 52 to 64 px on the tablet (prompt shortened to `shop=#`, lines kept under 33 characters), the right pane's views were enlarged to match, and the pane shots use a 40 mm lens.
- The opening two-shot was too wide and cut the price column. It now uses the cover's framing, and the hook cuts to the shelf at 1.6 s so the orange wave on the tags is seen.
- The shelf shot first put both faces under the caption, then showed the tablet's lowest rows at the top edge. It is now tilted so the eyes clear the caption and the frame top lands on empty screen. Egg's close-up was tilted down for the same reason.
- A printer shot that framed mostly empty screen was cut; the order feed on the tablet carries that beat.
- `<>` rendered as a ligature; ligatures are off on the tablet.

## Covers

`VR75-Cover` (`out/vertical/vr75-half-price-cover.png`) and `VR75-Bilibili-Cover` (`out/vertical/vr75-half-price-bilibili-cover.png`). The Chinese text on the Bilibili cover has not been read by a native speaker.

## Not checked

- Nobody has listened on a phone speaker.
- The film has not been watched as moving video by a person.
- The overlay was not run through a safe-area check inside the Facebook or Instagram apps.

## Known

- In the two-shots the right pane runs off the frame's right edge, as a monitor does when a camera frames the people in front of it. The pane shots show it whole.
- The provenance line is small at feed size. It is there for a viewer who pauses.

## Still to do before posting

- The creator watches it.
- The creator's understanding check.
- Black Friday is 27 Nov 2026; the story is pinned to it.
