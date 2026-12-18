# Recording

ElevenLabs API, 17 Dec 2026, `scripts/elevenlabs-dialogue.mjs`, Eleven v4, tags in `audio/tags.json`. Callum is Mochi and Liam is Pip, as in VR91 and VR92. One take, 49.0 s, every line as written. There is no other take.

The copy spells todo as "to-do" so the voice says it as one English word. Whisper heard it as "To do", and heard "riders" as "writers"; `audio/caption-corrections.json` sets both back, and shows "orders dot copy" as `orders.copy()`.

`audio/take-map.json` splits the take into 11 lines at the silences between speakers (silencedetect at -38 dB, 0.18 s; the gap after line 1 is 0.17 s and was read at 0.08 s). Then `scripts/retime-take-captions.mjs` and `scripts/voice-short.mjs 94-list-copy vr94 0.1 50.5`.

## Score

ElevenLabs Music (`music_v1`), one take, 18 Dec 2026, 50.6 s, from the six-section plan in `audio/score/plan.json` with `scripts/elevenlabs-music.mjs`. Whisper heard no words in it.

`audio/score/build.sh` cuts it out for Pip's "And the twelve pizzas?" and brings it back 1.25 s late, so the closing button lands after "pepperoni". In the reel it sits 8 to 13 dB under the voices and comes up for the button.
