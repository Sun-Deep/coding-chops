# Recording

ElevenLabs API, 5 Dec 2026, `scripts/elevenlabs-dialogue.mjs`, Eleven v4, stability 0, tags in `audio/tags.json`; Laura for Egg (interviewer), Roger for Potato (candidate). One take, `audio/ElevenLabs_2026-12-05T14_02_08_take-1_eleven_v4.mp3`, 152.7 s, every line as written. No other take.

`audio/take-map.json` cuts the take into its 22 lines at the silences between them (silencedetect, -40 dB, 0.18 s). `audio/captions/take.json` is whisper (medium.en) with `audio/caption-corrections.json` ("Ok" to "Okay"), retimed by `scripts/retime-take-captions.mjs`. Whisper dropped the last word, "round.", which is in the take from 152.10 to 152.45 s; it was added to `take.json` by hand at those times.

## The edited timeline

`scripts/vr79-pace.mjs` (run with `node --experimental-strip-types --no-warnings`) lays the take out again from `pace` in `src/vertical/79-lru-cache/typing.ts`:

- a cold open: stem 10, "Then why does get one come back as minus one?", plays at 0.25 s over the failing test, then a 0.5 s rewind, and stem 1 starts at 3.86 s;
- gaps between lines longer than 0.27 s are cut to 0.27 s;
- Potato types into the stub at 10 characters a second, each line starting on the word that names it; where his words run out first the voice waits (+2.7 s after stem 5, +0.9 after 6, +4.2 after 7, +4.1 after 12);
- the two test runs, six calls 0.4 s apart, after stems 9 and 13; Egg's next line starts as the run's result lands;
- three stops of 2.9 s after stems 8, 16 and 20, for the count.

It writes `audio/edit-map.json`, `audio/captions/edit.json`, `audio/master/edit.wav`, `audio/envelope.json` (mouth openness a frame, per speaker), `public/vr79/voice.mp3`, `public/vr79/keys.wav` (one Kenney click per key, louder where nobody talks) and `src/vertical/79-lru-cache/paced.json`. The reel is 179.7 s.
