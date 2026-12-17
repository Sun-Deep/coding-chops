# Recording

ElevenLabs API, 14 Dec 2026, `scripts/elevenlabs-dialogue.mjs`, Eleven v4, tags in `audio/tags.json`; Callum for Mochi, Liam for Pip (recorded under the speaker names moose and bean; the cast was changed after the take, and no name is spoken). One take, 55.1 s, every line as written. No other take.

`audio/take-map.json` splits it into 12 lines at the silences between speakers (silencedetect at -38 dB, 0.18 s). Whisper heard "equal signs" where the script says "equals signs"; the captions show what was said. Then `scripts/retime-take-captions.mjs` and `scripts/voice-short.mjs 91-double-equals vr91 0.1 56.7`.
