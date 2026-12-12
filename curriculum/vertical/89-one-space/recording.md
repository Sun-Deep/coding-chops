# Recording

ElevenLabs API, 12 Dec 2026, `scripts/elevenlabs-dialogue.mjs`, Eleven v4, tags in `audio/tags.json`; Callum for Moose, Liam for Bean. One take, 77.6 s, every line as written. No other take.

`audio/take-map.json` splits it into 19 lines on the silences silencedetect found (-38 dB, 0.18 s; line 10 to 11 at -30 dB). Whisper's captions needed no corrections. Then `scripts/retime-take-captions.mjs` and `scripts/voice-short.mjs 89-one-space vr89 0.1 78.9`.
