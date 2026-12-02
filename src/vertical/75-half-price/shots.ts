import shots from "./shots.json";

/**
 * Written by `LIST_SHOTS=1` from `scripts/blender/half-price/film.py`, so the
 * reel and the film agree.
 *
 * SCREEN_SHOTS: the film's pane shots that show a number from our run, in
 * seconds. The provenance line shows over these and nowhere else.
 * TAG_FLIPS: every time a price tag on the shelf swings and changes colour.
 */
export const SCREEN_SHOTS = shots.scored as Array<[number, number]>;
export const TAG_FLIPS = shots.flips as Array<{ at: number; mode: string }>;
