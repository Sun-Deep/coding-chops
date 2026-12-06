# Recording

ElevenLabs API, 6 Dec 2026, `scripts/elevenlabs-dialogue.mjs`, Eleven v4, stability 0, tags in `audio/tags.json`; Laura for Egg (interviewer), Roger for Potato (candidate). One take, `audio/ElevenLabs_2026-12-06T05_11_56_take-1_eleven_v4.mp3`, 93.8 s, every line as written. No other take.

`audio/take-map.json` cuts the take into its 10 lines at the silences between them (silencedetect, -40 dB, 0.18 s). `audio/captions/take.json` is whisper (medium.en) with `audio/caption-corrections.json` (whisper heard "Close how?" as "So, how?"), retimed by `scripts/retime-take-captions.mjs`. Whisper wrote the codes as "E1042" and "E1024" and the pieces as "E10 and 42"; the captions show "E, 10 and 42", which is what is said.

`scripts/vr81-pace.mjs` lays the take out again: the first line at 0.4 s, gaps over 0.3 s cut to 0.3 s, and a 2.9 s stop after each of Egg's three questions (stems 1, 5 and 7). It writes `audio/edit-map.json`, `audio/captions/edit.json`, `audio/master/edit.wav`, `audio/envelope.json`, `public/vr81/voice.mp3` and `src/vertical/81-semantic-search/paced.json`. The reel is 103.3 s.
