# Recording

Generated through the ElevenLabs API on 24 Nov 2026 by `scripts/elevenlabs-dialogue.mjs`, Eleven v4, stability 0, with the tags in `audio/tags.json`: Jessica (Playful, Bright, Warm) for Tara, Chris Anthony for Ravi, the same voices as VR64 to VR72.

One take: `audio/ElevenLabs_2026-11-24T04_12_38_take-1_eleven_v4.mp3`, 75.4 s, every line as approved. No other take was made. The voices ran at about 2.7 words a second, slower than VR72's 3.0, so the 203 words came out 8 s longer than the estimate.

In the voice copy, code names were written as they are said: "the banned users table", "user ID", "b dot ID". Whisper wrote `orders.user_id`, `o.user_id` and `b.id` as code on its own.

## Timing files

- `audio/master/take.wav`: the take at 48 kHz mono, not edited.
- `audio/take-map.json`: the 14 lines, cut at the silences between speakers (ffmpeg silencedetect at -40 dB, 0.18 s). Lines 11 and 12 have no gap that long; their cut is the 0.19 s gap at 59.06 s found at -32 dB, 0.05 s.
- `audio/captions/take.json`: whisper's transcription with `audio/caption-corrections.json` (`banned_users` as one code word where it names the table, "banned users'" where it doesn't, twelve and two spelled out, BEGIN in capitals), then `scripts/retime-take-captions.mjs`. Whisper heard every word right.
