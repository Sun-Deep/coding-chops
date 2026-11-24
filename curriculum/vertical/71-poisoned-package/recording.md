# Recording

Generated through the ElevenLabs API on 22 Nov 2026 by `scripts/elevenlabs-dialogue.mjs`, Eleven v4, stability 0, with the tags in `audio/tags.json`: Jessica (Playful, Bright, Warm) for Tara, Chris Anthony for Ravi, the same voices as VR64 to VR70.

Take 3 is used, kept as delivered in `audio/ElevenLabs_2026-11-22T03_59_05_take-3_eleven_v4.mp3`: 63.6 s, every line as approved. Takes 1 and 2 (Eleven v3, about 72 s) and takes 4 and 5 (a trimmed script) are in `audio/unused/` and are not used. Making five takes spent credits for nothing; from now on an episode gets one take, and a few seconds over a minute is fine.

## Timing files

- `audio/master/take.wav`: take 3 at 48 kHz mono, not edited.
- `audio/take-map.json`: the 14 lines, cut at the silences between speakers (ffmpeg silencedetect at -40 dB, 0.18 s).
- `audio/captions/take.json`: whisper's transcription with `audio/caption-corrections.json` ("hit" heard for "hid", the numbers spelled out, "lock file" as one word), then `scripts/retime-take-captions.mjs`.
- `public/vr71/voice.mp3`: the take at 192 kbps, played at 1.12 as VR67 to VR70 are.
