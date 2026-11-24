# Review

Full cut, 62.8 seconds, all 14 stems. Composition `VR72-HrBot`, render `out/vertical/vr72-hr-bot.mp4`, built from 1,884 Blender frames at 30 fps in `out/vr72/office/` encoded to `public/vr72/office.mp4`. The screen inside the film is `VR72-Screen`, rendered as 1,884 frames and swapped onto the monitor one frame at a time. Not publish-ready until the creator has watched it end to end and passed the understanding check.

## Checked

- One frame a second of the film as it came off, and every sixth frame of the finished reel with captions, start to end.
- No paw flicker. VR71's typing tap was a sine at 24 fps that jumped 7 px for a single frame. Here the film is 30 fps and each key press is an eased sin² over 0.22 s. A pixel probe of her paws found no single-frame spikes.
- Captions sit at y 272 to about 430. In every shot with faces, both pairs of eyes sit below them. The provenance line shows only over the three panel inserts that carry our own scores.
- Every closed eye in the sheets is a blink. Tara's half-lidded look on "Right away" is held for about a second and a half, and her eyes stay open.
- Ravi's paw rests under his chin when he points at the tray. His mouth stays visible.
- What the screen claims from our run: the salary sheet ranks first at 0.581, and its pieces take 3 of the top 4. With Sam's login filtered inside the search, the top 5 are handbook, org chart and benefits, led by 0.352. Filtering the top 3 afterwards leaves nothing. Priya on the copied permissions still gets the sheet, and on today's permissions she doesn't. All from `runs/rag-01.json`, all-MiniLM-L6-v2 on this Mac, made-up files.
- Orange means the salary: $148,000 in the answer and the sources card, the salary rows in the ranking, the salary cards in the tray, and Priya's name on the stale permission list.
- Green is the asker's bubble only, the iMessage look the creator asked for. It is recorded in `experiment.md`.
- The tray follows the line: the five closest cards stand up on each search, clips land on the cards Sam can't open, and the salary cards drop when the index syncs.
- Peak -7.0 dBTP, loudness -22.5 LUFS, loudness range 3.9 LU.

## Fixed in this pass

- The card shot cut off the salary cards and left the bottom half empty. The lens is wider, it aims higher and the tray is tighter.
- Ravi's open paw covered his mouth in the card shot. It sits lower and further forward.
- The card rises happened while a screen insert was up. They are retimed into the card shots and the film was rendered again.
- Bubbles wrapped awkwardly and the admin panel was empty at the bottom. The bubbles are wider and the panel is larger.
- The Bilibili cover's English line ran into the picture. It is shorter.

## Cover

`VR72-Cover` and `VR72-Bilibili-Cover`. The Chinese text has not been read by a native speaker.

## Not checked

- Nobody has listened to the mix on a phone speaker.
- The film has not been watched as moving video by a person.
- The overlay was not run through a safe-area check inside the Facebook or Instagram apps.

## Known

- In the shots over both of them, a cut-off strip of the monitor shows above the channel mark. It is out of the reading area and nothing there needs reading.
- The card labels are small at feed size. The orange strip, the clips and the cards standing up carry the meaning.
- In the last chat insert, Priya's question shows typing dots and the "couldn't find that" answer lands in the wide shot after it.

## Still to do before posting

- The creator watches the full render.
- The creator's understanding check.
