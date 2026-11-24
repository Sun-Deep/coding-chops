# Review

Full cut, 76.8 seconds, all 14 stems. Composition `VR73-BannedOrders`, render `out/vertical/vr73-banned-orders.mp4`, built from 2,303 Blender frames at 30 fps in `out/vr73/office/` encoded to `public/vr73/office.mp4`. The screen inside the film is `VR73-Screen`, rendered as 2,303 frames and swapped onto the monitor one frame at a time. Not publish-ready until the creator has watched it end to end and passed the understanding check.

## Checked

- Every sixth frame of the finished reel with captions, start to end, then every sixth frame again from 50 s to the end after the fixes below.
- Frame 0: both of them, the typed DELETE on the monitor and the rack of slips. `DELETE 1000000` prints at 0.45 s and the slips go over left to right in the first second.
- Captions sit at y 272 to about 430. In every shot with faces, both pairs of eyes sit below them. Every pane shot's window starts below the caption and ends above y 1500.
- The checkable moment: `Output: orders.user_id` under `Seq Scan on public.banned_users`, larger than the plan lines around it, turning orange on "reading".
- What the screen claims from our run: `DELETE 0` while nobody is banned, `DELETE 1000000` with twelve banned, the plan line, the error and hint for `b.user_id`, `DELETE 1000000` for `o.user_id`, `DELETE 240` for `b.id`, and the inner query failing alone. All from `runs/subquery-01.json`, Postgres 15.13 on this Mac, made-up tables, every DELETE rolled back.
- Orange means the borrowed column and what it does: the subquery's `user_id`, `orders.` sliding in front of it, the plan's output line, `DELETE 1000000`, and the hint's `"o.user_id"`. `DELETE 240` is white.
- The slips follow the line: all 16 topple on `DELETE 1000000`, stand back up on her ROLLBACK, and only the two stamped slips fall after `DELETE 240`.
- Peak -3.7 dBTP, loudness -22.6 LUFS, loudness range 5.7 LU. VR72 measured -22.5.

## Fixed in this pass

- The lower left-pane camera put the top rows of her session behind the caption in four shots. It is aimed higher with a slightly wider lens, so the whole window sits between the caption and y 1500.
- `DELETE 240` printed while the rack shot was up, behind the caption and cut off at the edge. The pane shot now holds until it has printed, and the stamped slips fall 0.75 s later in the rack shot, with their sound moved to match.
- The rack shot showed old screen lines beside the caption. It aims lower, so only a strip of the monitor shows above the caption.

## Cover

`VR73-Cover` and `VR73-Bilibili-Cover`. The Chinese text has not been read by a native speaker.

## Not checked

- Nobody has listened to the mix on a phone speaker.
- The film has not been watched as moving video by a person.
- The overlay was not run through a safe-area check inside the Facebook or Instagram apps.

## Known

- In the rack and two-shots, a cut-off strip of the monitor shows above the caption and beside the channel mark. It is out of the reading area and nothing there needs reading.
- `DELETE 240` is on screen for 0.6 s in the pane before the cut to the rack. Tara reads it out straight after.
- Frame 0's screen text is small at feed size. The orange `DELETE 1000000` and the slips going over carry the hook.

## Still to do before posting

- The creator watches the full render.
- The creator's understanding check.
