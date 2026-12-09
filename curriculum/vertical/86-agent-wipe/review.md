# Review

8 Dec 2026. `out/vertical/vr86-agent-wipe.mp4`, 1080 x 1920, 30 fps, 61.7 s, voiced. Loudness -21.2 LUFS, peak -4.5 dBFS (through a limiter at -1.4 dB). Film: 1,849 Blender frames, every PNG checked complete.

## Checked

- The film every 10 frames and the reel every 45, end to end.
- Frame 15 at a quarter size: the headline, the command and the three characters read; the cards are visibly flying into the bin.
- The card moves with the story: the agent's chat, the `.env` with `prod-db` lit on "production", the counts dropping to 0 on "emptied" and "every order", the restore, the read-only role with `permission denied` on "denied", the apology, and "1,834 orders not in backup" on "today's orders".
- The days sign flips to 0 on "Zero", the glass lid comes down on "only read", the robot bonks it on "permission denied", and its eyes turn sad on the apology.
- Every number traced to `runs/wipe-01.json`.
- Both covers.

## Fixed before sending

- Proof stills rendered black: the eyelid caps sit at a 2 m rest size until `set_face` sizes them; the stills now call it.
- The opening wide shot left the box and bin out of frame, so the sweep wasn't seen; frame 0 now has its own wider camera, and the cards fly in a low arc so they stay under the card.
- The robot reached at the camera instead of the box; it now looks at the box and reaches sideways onto the glass.
- The "pleased" eyes were too thin to see, and the "sorry" eyes sloped like anger; both redrawn.
- The robot close-ups put its face under the card; that camera's picture moved down.
- The card was empty for four seconds around line 9; it now shows the restore and what came back.
- The bin's open lid read as a black ball; it was removed.

## Not checked

- Phone speaker, a muted watch on a phone, the Chinese on the Bilibili cover.
