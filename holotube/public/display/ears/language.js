// Arabic or English? Both recognizers write down the same sound, and the one whose writing makes sense is right.
import { buildMatcher } from '../match.js';
const LEAN = 0.8, FITS = -1.2;

/** arabic, english: [{ id, q: [phrasings] }]. Returns { questions, tell }.
 *  tell({ text, seconds, last, listen }) resolves to { language, text, best: { id, s } }. `text` is the Arabic writing, `last` the language
 *  this guest spoke before, and listen() the English recognizer on the same sound, which is only asked when it could matter. */
export function languages(arabic, english) {
  const inArabic = buildMatcher(arabic), inEnglish = buildMatcher(english);
  const list = english.flatMap(({ id, q }) => q.map((text) => ({ id, text })));
  return {
    questions: list.map((x) => x.text),
    async tell({ text, seconds, last, listen }) {
      const a = inArabic(text)[0], asArabic = { language: 'ar', text, best: a };
      if (!listen) return asArabic;
      // The Arabic recognizer writes little or nothing when it hears English. The weights were fitted on 560 recordings:
      // English with 24 accents, and Arabic. Above zero means English.
      const letters = text.replace(/[^\p{L}\p{N}]/gu, '').length / seconds;
      const sofar = 3.97 - 0.35 * Math.min(letters, 14) - 7.94 * (a?.s ?? 0) + (last === 'en' ? LEAN : last === 'ar' ? -LEAN : 0);
      if (sofar + 5.66 < 0) return asArabic;
      const heard = await listen(), w = inEnglish(heard.text)[0], words = sofar + 5.66 * (w?.s ?? 0) + 0.33 * Math.max(heard.sure, -3);
      if (words < 0) return asArabic;
      const [fit] = await heard.best(), s = fit?.s ?? -9, id = list[fit?.i]?.id;
      if (words + 0.33 * Math.max(-3, Math.min(0, s)) < 0) return asArabic;
      return { language: 'en', text: heard.text, best: { id: s > FITS || (w?.s > 0.6 && w.id === id) ? id : undefined, s: Math.exp(Math.min(0, s)) } };
    },
  };
}
