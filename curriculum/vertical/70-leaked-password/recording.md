# Recording

One ElevenLabs take, 20 Nov 2026, kept as delivered in `audio/ElevenLabs_2026-11-20T11_40_14_take-1_v4.mp3` (58.36 s, the voice stops at 58.08 s). The creator downloaded it, because the browser pane had stopped saving downloads.

Made in Text to Speech as a 14-block dialogue: Jessica (Playful, Bright, Warm) for Tara, Chris Anthony for Ravi, Eleven v4, stability at its lowest, similarity 75%, the same as VR67 to VR69. The audio tags were:

| Stem | Tag |
| ---: | --- |
| 01 | [panicked] |
| 02 | [calmly] |
| 03 | [hopeful] |
| 04 | [matter-of-fact] |
| 05 | [rushed] |
| 06 | [grimly] |
| 07 | [scared] |
| 08 | [seriously] |
| 09 | [close to tears] |
| 10 | [firmly] |
| 11 | [relieved] |
| 12 | [patiently] |
| 13 | [worried] |
| 14 | [warmly] |

The generation made two versions; the first was used. Every line came out as written. Nothing was cut or added: `audio/master/take.wav` is the take at 48 kHz mono.

## Timing files

- `audio/take-map.json`: the 14 lines, cut at the silences between speakers (ffmpeg silencedetect at -40 dB, 0.18 s).
- `audio/captions/take.json`: whisper's transcription, with `audio/caption-corrections.json` applied ("300,000" spelled out as said, one token), then `scripts/retime-take-captions.mjs`.
- `public/vr70/voice.mp3`: the take at 192 kbps. The reel plays it at 1.12, as VR67 to VR69 do.
