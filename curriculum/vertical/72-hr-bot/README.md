# Vertical 72: my HR bot told the intern his manager's salary

Status: rendered; waiting on the creator's watch and understanding check.

Episode 9 of Days Since Last Incident. Tara's internal chatbot answers from every shared file, the standard RAG design: search for the closest pieces, hand them to the model. The intern asks what his manager earns and gets the number. Her prompt rule does nothing, a stricter prompt refuses and the sources box shows the row anyway, because the search never checks who is asking. The fix filters the search by the asker's login, and the last hook is the cost of copying permissions into an index: they go stale.

## Files

`script.md` holds the lines, direction and staging. `sources.md` says what the mechanism rests on. `measurements.md` traces every score on screen to `runs/rag-01.json`, made by `scripts/measure-rag-leak.mjs` from the made-up files in `runs/corpus.json`. The voice is from `scripts/elevenlabs-dialogue.mjs`; `recording.md` says how. The wall screen is the `VR72-Screen` composition in `src/vertical/72-hr-bot/Screen.tsx`, rendered to frames and mapped onto the screen by `scripts/blender/hr-bot/film.py`, which is built on VR70's room. The reel is `src/vertical/72-hr-bot/`.
