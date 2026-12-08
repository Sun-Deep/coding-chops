# Recording

ElevenLabs API, 8 Dec 2026, `scripts/elevenlabs-dialogue.mjs`, Eleven v4, tags in `audio/tags.json`; Laura for Egg, Roger for Potato. One take, `audio/ElevenLabs_2026-12-08T07_59_00_take-1_eleven_v4.mp3`, 50.2 s, every line as written. No other take.

`audio/take-map.json` splits the take into its 14 lines at the silences (ffmpeg silencedetect at -38 dB, 0.18 s; the gap between lines 7 and 8 found at -32 dB, 0.08 s). `audio/captions/take.json` is whisper (medium.en), retimed by `scripts/retime-take-captions.mjs`. Whisper writes the numbers as digits ("50,000", "10 billion", "40 milliseconds", "12"), so the subtitles do too. `scripts/voice-short.mjs` moves the whole take 0.3 s in and writes `audio/edit-map.json`, `audio/captions/edit.json`, `audio/envelope.json` and the reel's `voice.mp3`. The film and the reel both time from the edit files.
