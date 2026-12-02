# Recording

Generated through the ElevenLabs API on 26 Nov 2026 by `scripts/elevenlabs-dialogue.mjs`, Eleven v4, stability 0, with the tags in `audio/tags.json`. New voices for the new cast, both ElevenLabs premade voices: Laura (Enthusiast, Quirky Attitude) for Egg and Roger (Laid-Back, Casual, Resonant) for Potato.

One take: `audio/ElevenLabs_2026-11-26T17_15_14_take-1_eleven_v4.mp3`, 68.0 s, every line as written. No other take was made.

## Timing files

- `audio/master/take.wav`: the take at 48 kHz mono, not edited.
- `audio/take-map.json`: the 12 lines, cut at the silences between speakers (ffmpeg silencedetect at -40 dB, 0.18 s). Lines 5 and 6 have no gap that long; their cut is the 0.11 s gap at 29.45 s found at -32 dB, 0.05 s.
- `audio/captions/take.json`: whisper's transcription with `audio/caption-corrections.json` (the speaker dashes dropped, AND and OR in capitals, "anywhere" as "any WHERE", "$3,250" as "$32.50", "2,000" as "two thousand"), then `scripts/retime-take-captions.mjs`. Whisper heard every word right.
