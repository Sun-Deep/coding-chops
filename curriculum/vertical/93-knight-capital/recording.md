# Recording

ElevenLabs API, 15 Dec 2026, `scripts/elevenlabs-dialogue.mjs`, Eleven v4. The narrator is Brian; Pip is Liam and Mochi is Callum, as in VR91 and VR92.

- The main take: 17 lines, 140.2 s, every line as written. Tags are in `audio/tags.json`.
- The pickups (`pickups/`): 3 lines, 16.2 s, recorded after the creator asked for a 9.5 version. They add Mochi's question, Pip's "All eight… I think" and the narrator's closing line.
- The score: ElevenLabs Music (`music_v1`), 163.5 s, from a seven-section composition plan in `audio/score/plan.json`.

`audio/edit-plan.json` cuts both takes into 21 clips and lays them out so the backstory plays as flashbacks cut into the crisis. `scripts/assemble-voice-edit.mjs 93-knight-capital vr93` builds the edit, captions and mouth envelope from it. Whisper heard "Night Capital" in the pickup and "Knight systems" in the take; the corrections are in the plan.
