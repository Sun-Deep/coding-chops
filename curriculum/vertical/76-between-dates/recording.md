# Recording

Generated through the ElevenLabs API on 1 Dec 2026 by `scripts/elevenlabs-dialogue.mjs`, Eleven v4, stability 0, tags in `audio/tags.json`. Laura for Egg, Roger for Potato, as in VR75.

One take: `audio/ElevenLabs_2026-12-01T11_55_03_take-1_eleven_v4.mp3`, 59.2 s, every line as written. No other take was made.

- `audio/master/take.wav`: the take at 48 kHz mono.
- `audio/take-map.json`: the 12 lines, cut at silences between speakers (-40 dB, 0.18 s); lines 9 and 10 at a 0.22 s gap at 40.15 s found at -32 dB, 0.05 s.
- `audio/captions/take.json`: whisper with `audio/caption-corrections.json` (created_at as one word, 11:59, whisper's quotes around "greater than" and "less than" removed), then `scripts/retime-take-captions.mjs`.
- `audio/envelope.json`: each speaker's loudness per frame, which opens the mouths of the two faces beside the captions.
