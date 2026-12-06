# Review

6 Dec 2026. `out/vertical/vr80-event-loop.mp4`, 1080 x 1920, 30 fps, 1:46.8. Loudness -22.8 LUFS, peak -4.1 dBFS.

## Checked

- A frame every half second, start to end, then 27 frames at full size. No text overlaps; each snippet's longest line fits its panel; nothing below y 1000 crosses x 930.
- Frame 0 is round 1's snippet over the empty queues and console, under "What does this print?".
- The three stops: the snippet stays visible above the answers; the count runs 3, 2, 1; Egg's pick is marked with her face; the right answer lights at the reveal, and her wrong pick in round 1 stays outlined in orange.
- Round 1 prints A, D, C, B in step with Potato saying them; C and B leave their queues in that order, and "Egg said A D B C" is struck through under the real output.
- Every output and time traced to `runs/loop-01.json` (`measurements.md`).
- Orange is what goes wrong: Egg's wrong guess, the timer kept waiting.
- Captions on the baseline at 1460 with the speaker's face.
- Both covers: the 9:16 inside the square, the Bilibili card.

## Fixed before sending

- Round 1's third line ran past the code panel at 30 px; each snippet now sets its size from its longest line.
- The queues, chips and console were too small to read on a phone; all enlarged.
- Round 3's microtask counter reached ten million before the timer finished waiting; both now finish together.
- The cover's second headline wrapped onto the code panel; shortened to "Most say B before C."
- The creator's note: the stops covered the snippet, so the viewer guessed and Egg explained with the code hidden. The stop now sits below the snippet, over the queues, and the code stays sharp the whole time.

## Not checked

- The chips against the voice by ear, and the ticks on the count.
- Phone speaker, muted watch on a phone, the Chinese on the Bilibili cover.
