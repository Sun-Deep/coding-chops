# Recording

ElevenLabs API, 8 Dec 2026, `scripts/elevenlabs-dialogue.mjs`, Eleven v4, tags in `audio/tags.json`; Laura for Egg, Roger for Potato. One take, `audio/ElevenLabs_2026-12-08T14_06_37_take-1_eleven_v4.mp3`, 60.0 s, every line as written (the last word ends at 59.88 s and is followed by silence, so nothing was clipped). No other take.

`audio/take-map.json` splits the take into its 12 lines at the silences (silencedetect at -38 dB, 0.18 s). `audio/captions/take.json` is whisper (medium.en), retimed by `scripts/retime-take-captions.mjs`; whisper writes "37", "50,000", "200,000", "1,834" and "ENV", and the subtitles follow it. `scripts/voice-short.mjs` moves the take 0.3 s in and writes the edit files, the envelope and `public/vr86/voice.mp3`. The film and the reel both time from the edit files.
