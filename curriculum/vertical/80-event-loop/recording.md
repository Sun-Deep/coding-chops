# Recording

ElevenLabs API, 6 Dec 2026, `scripts/elevenlabs-dialogue.mjs`, Eleven v4, stability 0, tags in `audio/tags.json`; Roger for Potato (interviewer), Laura for Egg (candidate). One take, `audio/ElevenLabs_2026-12-06T04_28_44_take-1_eleven_v4.mp3`, 97.2 s, every line as written. No other take.

`audio/take-map.json` cuts the take into its 12 lines at the silences between them (silencedetect, -40 dB, 0.18 s). `audio/captions/take.json` is whisper (medium.en), retimed by `scripts/retime-take-captions.mjs`. Whisper put a "-" token at the start of each speaker's line; those were taken out of `take.json`. It heard "queuing" and "memorized" where the script says "queueing" and "memorise"; the captions follow whisper's spelling.

`scripts/vr80-pace.mjs` lays the take out again: the first line starts at 0.4 s, gaps between lines longer than 0.3 s are cut to 0.3 s, and a stop of 2.9 s follows each of the interviewer's three questions (stems 1, 8 and 10). It writes `audio/edit-map.json`, `audio/captions/edit.json`, `audio/master/edit.wav`, `audio/envelope.json`, `public/vr80/voice.mp3` and `src/vertical/80-event-loop/paced.json`. The reel is 106.7 s.
