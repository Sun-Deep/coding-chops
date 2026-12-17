# Recording

ElevenLabs API, 15 Dec 2026, `scripts/elevenlabs-dialogue.mjs`, Eleven v4, tags in `audio/tags.json`. Callum is Mochi and Liam is Pip, the same two voices VR91 used. One take, 75.7 s, every line as written. There is no other take.

`audio/take-map.json` splits the take into 11 lines at the silences between speakers (silencedetect at -38 dB, 0.18 s), checked against whisper's speaker-change marks. Whisper heard every word as written. `audio/caption-corrections.json` sets UNION and ALL in capitals.

Line 4 ends on "UNION" and line 5 starts with it, which made `scripts/retime-take-captions.mjs` hand line 4's last word to line 5. A word that starts before the previous line ends now stays with that line. Then `scripts/voice-short.mjs 92-union-all vr92 0.1 77.0`.
