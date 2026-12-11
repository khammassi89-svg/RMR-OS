// One place for the film's timing, in seconds. scripts/gen_groundstop_audio.py repeats these numbers.
export const FPS = 30;
export const SCENES = [0, 4, 19, 34, 49.5, 64.5, 79.5, 94] as const; // scene starts, last value is the end
export const VO_OFFSET = 0.3; // each narration part starts this long after its scene starts (scenes 1 to 6)
export const TOTAL = Math.round(SCENES[SCENES.length - 1] * FPS);
export const f = (s: number) => Math.round(s * FPS);
