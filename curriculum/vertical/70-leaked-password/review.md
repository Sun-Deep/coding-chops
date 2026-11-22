# Review

Full cut, 59.7 seconds, all 14 stems. Composition `VR70-LeakedPassword`, render `out/vertical/vr70-leaked-password.mp4`, built from 1,433 Blender frames in `out/vr70/office/` encoded to `public/vr70/office.mp4`. Not publish-ready until the creator has watched it end to end and passed the understanding check.

## Checked

- A motion test of every fourth frame at 40% on the real take, every sixth frame of the full render as it came off, and every sixth frame of the finished reel with captions, start to end. Each re-rendered stretch was checked again.
- Every closed eye in the sheets is a single blink of two or three frames.
- Captions sit at y 272 to about 430. In every shot with faces, both pairs of eyes are below that. Screen text never sits behind a caption. The provenance line shows only over the search insert, our one measurement on screen; Toyota's figures are credited on the screen itself.
- Every hash, command and output line is from `runs/leak-01.json`: `f7862bf` adds `.env`, `348a8f6` removes it, `923df24` is the squash, `fef278a` ignores `.env`; the push and forced-update lines are the run's own. The search prints the run's two commits and the "deleted" password, and "Searched 10,000 commits in 0.12 s" is the measured 117 to 118 ms.
- Orange means the password. It is on the `.env` line in the editor, the search result and the `.env` card in each commit block, and it greys out on every copy when the password is changed. Toyota's "public for 4 years 9 months" is white.
- The desk follows the run: her fix lands on her track and then GitHub's; the force push knocks GitHub's two old blocks off the track, grey, still holding the card; Sam's track never changes.
- The opening frame shrunk to a quarter still reads: the editor with the orange password, Tara panicking, the first caption.
- Peak -6.2 dBFS, loudness -22.7 LUFS, loudness range 3.6 LU. VR69 measured -23.1.

## Fixed in this pass

- Low desk shots put the faces in the caption band. The tracks are now shot steeply from above with nobody in frame, and faces only appear in shots where they sit below the captions.
- The wide shots put terminal text under the captions. The end uses the editor and then the high desk shot instead.
- Tara's close-ups had the terminal behind her head; they are now shot from Ravi's side.
- The opening held one desk shot from 1.7 to 9.6 s, where VR64 and VR65 lost the most viewers. It is now three shots: her commit landing, both faces for Ravi's "No", and a push in on `f7862bf` with its orange card.
- The Toyota insert sat nearly empty for four seconds. It fills in as Ravi speaks, and 296,019 is the largest thing on the screen.
- The terminal's eighth row sat below the bottom edge of the screen. It has seven rows now, and every frame that shows it was rendered again.
- The first caption wrapped onto three lines with "GitHub." alone. It is broken in three phrases now.
- Two inserts rendered blank because the background and the text fought for depth; the text sits further forward.

## Cover

`VR70-Cover` and `VR70-Bilibili-Cover`, from `COVER=1 FRAMES=30` in `scripts/blender/leaked-password/film.py`, with `public/vr70/cover.png` as the image: the orange password line just under the title band, Tara panicking, Ravi beside her, the three tracks below. The Bilibili cover's Chinese text has not been read by a native speaker.

## Not checked

- Nobody has listened to the mix on a phone speaker. The cues were set by level.
- The film has not been watched as moving video by a person. That is the publish gate.
- The overlay was not run through a safe-area check inside the Facebook or Instagram apps.

## Known

- Lip sync follows loudness and each word's vowels, without detailed mouth shapes.
- The track labels on the desk are small and soft at feed size; the hashes on the blocks and the orange cards carry the meaning.
- The search's "10,000 commits in 0.12 s" is a separate measured history, said on screen as such, not the story's repository.
- GitHub keeping a force-pushed commit reachable by hash is from GitHub's documentation; the run shows the same on a local bare repository until garbage collection.

## Still to do before posting

- The creator watches the full render.
- The creator's understanding check.
