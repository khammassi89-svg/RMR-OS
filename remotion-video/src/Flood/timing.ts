import WORDS from "./words.json";

// Narration parts play back to back; scripts/gen_flood_audio.py uses the same rule.
export const FPS = 30;
const FIRST = 0.4;
const GAP = 0.45;
const TAIL = 2.6;

export const VO_START: number[] = [];
WORDS.forEach((p, i) => VO_START.push(i === 0 ? FIRST : VO_START[i - 1] + WORDS[i - 1].duration + GAP));
export const END = VO_START[VO_START.length - 1] + WORDS[WORDS.length - 1].duration + TAIL;
export const TOTAL = Math.round(END * FPS);

/** Global seconds of the first word in part `part` (1-based) that starts with `w`. */
export const at = (part: number, w: string, n = 1): number => {
  const p = WORDS[part - 1];
  let seen = 0;
  for (const x of p.words) {
    if (x.w.replace(/[،.؟?!]/g, "").startsWith(w) && ++seen === n) return VO_START[part - 1] + x.s;
  }
  throw new Error(`word ${w} not in part ${part}`);
};

export type Word = { w: string; s: number; e: number };
/** Every word with global times, for the captions. */
export const ALL_WORDS: (Word & { part: number })[] = WORDS.flatMap((p, i) => p.words.map((x) => ({ ...x, s: x.s + VO_START[i], e: x.e + VO_START[i], part: i + 1 })));
