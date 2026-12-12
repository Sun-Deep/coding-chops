# Recording

ElevenLabs API, 11 Dec 2026, `scripts/elevenlabs-dialogue.mjs`, Eleven v4, tags in `audio/tags.json`; Callum for Moose, Liam for Bean. One take, `audio/ElevenLabs_2026-12-11T10_39_59_take-1_eleven_v4.mp3`, 72.8 s, every line as written. No other take.

`audio/take-map.json` splits the take into its 16 lines: each line's first word found in whisper's captions, then the boundary snapped to the nearest silence (silencedetect at -38 dB, 0.18 s). `audio/captions/take.json` is whisper (medium.en) with `audio/caption-corrections.json` applied: "Adlay" to "Adlai", "Lynn" to "Lin" twice, "Have" to "Halve". Then `scripts/retime-take-captions.mjs`, and `scripts/voice-short.mjs 88-phone-book vr88 0.3 74.4`, which moves the take 0.3 s in and writes the edit files, the envelope and `public/vr88/voice.mp3`. `voice-short.mjs` now builds one mouth track per speaker in the take, so it works for any cast.
