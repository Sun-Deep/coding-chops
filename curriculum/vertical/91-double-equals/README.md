# Vertical 91: two equals signs gave away a keyboard

Status: posted Tuesday 15 Dec 2026, Facebook 8:01 AM and Instagram 8:45 PM Kathmandu time.

Pip (a ginger bear cub, eager) and Mochi (a silver bunny, dry) on the shop floor of a small online store at dusk, rigged by Mixamo so they walk, run and jump. Pip made free items skip the payment page with one line, `if (order.price == 0)`. The price service went down, the price came through as empty text, and `"" == 0` is `true`, so a mechanical keyboard shipped without payment: it rides the conveyor out of the door while Pip runs after it. Mochi explains that two equals signs convert both sides to numbers first, and three never convert, then asks for the real fix: a missing price should stop the order. The keyboard has already gone.

The checkable moment, at the largest size on screen while Mochi explains it: `"" == 0` → `true`, then `"" === 0` → `false`.

## Files

- `script.md`: the lines as recorded, and the facts that must stay exact.
- `runs/node-01.json`: from `scripts/measure-double-equals.mjs`, Node 22.14.0.
- `audio/`: the take, the line map, the captions, the edit map, the mouth envelope.
- `scripts/blender/double-equals/floor.py`, `film.py` and `render.sh`: the set (packing table, printer, conveyor, roll-up door) and the film, timed to the take.
- `scripts/blender/cast/toys.py`, `rigged.py`: the cast and how they are dressed and moved; rigs and moves in `third_party/mixamo/`.
- `src/vertical/91-double-equals/`: the reel, the cover, the Bilibili cover.
