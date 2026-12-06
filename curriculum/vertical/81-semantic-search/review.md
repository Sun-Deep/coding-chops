# Review

6 Dec 2026. `out/vertical/vr81-semantic-search.mp4`, 1080 x 1920, 30 fps, 1:43.4. Loudness -22.7 LUFS, peak -4.0 dBFS.

## Checked

- A frame every half second, start to end, then 24 frames at full size. No text overlaps; nothing below y 1000 crosses x 930.
- Frame 0 is the problem: the complaint in the search box, "0 results" in orange, and the article it missed.
- The three stops sit below the search box; the query, the struck words, the million-vector field and "E1042" stay readable through each stop and each answer.
- Every score, token and time traced to `runs/search-01.json` (`measurements.md`); the two strips are the real 384 values.
- Orange is what goes wrong: no results, the words the article never uses, 244 ms, the wrong top result, each miss in the table.
- Captions on the baseline at 1460 with the speaker's face.
- Both covers: the 9:16 inside the square, the Bilibili card.

## Fixed before sending

- The first four seconds were an empty search box; the complaint, "0 results" and the article are there from frame 0.

## Not checked

- The picture against the voice by ear, and the ticks on the count.
- Phone speaker, muted watch on a phone, the Chinese on the Bilibili cover.
