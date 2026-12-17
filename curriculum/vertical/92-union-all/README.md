# VR92, UNION threw away two ice creams

Status: posted Wednesday 16 Dec 2026, Facebook 8:01 AM and Instagram 8:45 PM Kathmandu time.

Beginner SQL, voiced, Pip and Mochi, 77 seconds. The calendar row (`docs/research/2026-12-13-growth-strategy.md`) asked for "UNION gives 8 rows. UNION ALL gives 10", and the run gives exactly that.

## Files

- `script.md`: the dialogue, what is on screen, and the facts that must stay exact.
- `runs/union-01.json`: from `scripts/measure-union.mjs`, PostgreSQL 15.13 (Homebrew), on a fresh cluster.
- `audio/tags.json`: one ElevenLabs tag per line, for `scripts/elevenlabs-dialogue.mjs`.
- The set: `scripts/blender/union-all/boardwalk.py`. The look still: `scripts/blender/union-all/look.py`, written to `out/vr92/look.png`.

## The set

A boardwalk at sunset. Mochi's butter-yellow cart is on the left and Pip's mint cart on the right, each with a striped umbrella, three tubs and a spike of five paper sale slips. Between them is a crate with the money jar and a counting tray. Behind them are the rail, the sea and a low sun, with string lights and lamp posts coming on. A seagull stands on the rail post to the right: it is Pip's excuse.

Each cart gets the opposite temperature to its owner, so the four colours stay apart: the ginger bear against mint, the silver bunny against yellow.

## Shots, against the take

1. Wide, frame 0, with the headline over the card. Mochi points at the jar and Pip stands by his cart. Line 1.
2. Pip turns and points up. A close-up shows the seagull on the rail flapping. Line 2.
3. Mochi, sarcastic and then cross. Pip walks over to the crate. Line 3.
4. Pip reads the query while the card lights each part. On "stacks", the ten slips fly off the two spikes into one pile, Pip's five and then Mochi's five. Line 4.
5. Mochi explains the bouncer. The card shows both carts side by side. Line 5.
6. On "Wait", Pip gasps in close-up. The two vanilla slips rise out of the pile, and the card lights both vanilla rows. Line 6.
7. The chocolate slips join them. On "kept one of each", Mochi's two copies blow away over the rail, the card strikes them out, and Pip runs after them. Line 7.
8. Pip protests at the rail. Line 8.
9. Pip walks back. On "UNION ALL", the two slips blow back onto the pile and the pill reads 10 sales · $33. Line 9.
10. Pip jumps. Line 10.
11. The coupon query. Mochi, smug, walks back to her cart, and Pip's face falls on "two". Line 11.

The moves come from the shared Mixamo set: idle, talk, walk, run, point, jump and celebrate. Each plays once and then settles into idle, so no gesture repeats.

## Faces

From this episode the faces act, both while speaking and while listening (`scripts/blender/cast/face.py`):
- upper and lower lids, rebuilt every frame so they can drop, squint and slant;
- brows that raise and tilt one side at a time;
- eyes that look at whoever is talking, at the jar, the gull or the slips, with pupils that widen;
- a mouth line that bends from smile to frown, with a smirk.

Each character has an expression track in `film.py`, blended over 0.3 s, with blinks every few seconds and on most changes of expression.

The iris and pupil are now painted on the eyeball's surface instead of being separate discs in front of it. The creator's first look showed the eyes poking out over the lids, because no lid can close over a disc that stands proud of the ball.
