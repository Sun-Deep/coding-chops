# Vertical 75: I put Nike on half price and every shoe in the store went half price

Status: rendered and checked frame by frame on 27 Nov 2026; waiting on the creator's watch and understanding check. Nothing is committed.

A new cast, asked for by the creator: Egg (she) and Potato (he), built in Blender for this episode, on a kitchen counter at night. On Black Friday morning Egg puts Nike shoes and Nike bags on half price with `WHERE category = 'shoes' OR category = 'bags' AND brand = 'Nike'`. AND binds before OR, so every shoe of every brand goes half price: 2,250 prices instead of 360. People start buying. Her fix, add brackets and run it again, would halve every Nike item a second time. Potato has her put the prices back from last night's backup and run the sale once, with brackets. 41 orders went through at half price, and the shop keeps them.

## Files

`script.md` holds the lines, direction and staging. `sources.md` says what the mechanism rests on. `measurements.md` traces every number on screen to `runs/sale-01.json`, made by `scripts/measure-half-price.mjs`. The voice is from `scripts/elevenlabs-dialogue.mjs`; `recording.md` says how. The cast and the set are `scripts/blender/cast/pantry.py`. The tablet's picture is the `VR75-Screen` composition in `src/vertical/75-half-price/Screen.tsx`, rendered to frames and mapped onto the tablet by `scripts/blender/half-price/film.py`. The reel is `src/vertical/75-half-price/`.
