# Recording

Generated through the ElevenLabs API on 22 Nov 2026 by `scripts/elevenlabs-dialogue.mjs`, Eleven v4, stability 0, with the tags in `audio/tags.json`: Jessica (Playful, Bright, Warm) for Tara, Chris Anthony for Ravi, the same voices as VR64 to VR71.

One take, used as delivered: `audio/ElevenLabs_2026-11-22T10_32_16_take-1_eleven_v4.mp3`, 61.4 s, every line as approved. No other take was made.

## Timing files

- `audio/master/take.wav`: the take at 48 kHz mono, not edited.
- `audio/take-map.json`: the 14 lines, cut at the silences between speakers (ffmpeg silencedetect at -40 dB, 0.18 s).
- `audio/captions/take.json`: whisper's transcription with `audio/caption-corrections.json` ("400" spelled out as said, "OK" as "Okay"), then `scripts/retime-take-captions.mjs`. Whisper heard every word right.
- `public/vr72/voice.mp3`: the take as delivered, played at 1.12 as VR67 to VR71 are.
