// Arabic or English? Both recognizers write down the same sound, and the one whose writing makes sense is right.
import { buildMatcher } from '../match.js';
const FITS = -1.6; // how badly the best prepared question may fit the sound

/** arabic, english: [{ id, q: [phrasings] }]. Returns { questions, tell }.
 *  tell({ text, sure, seconds, listen }) resolves to { language, text, best: { id, s } }. `text` and `sure` come from the Arabic recognizer.
 *  listen() is the English recognizer on the same sound; it is only asked when it could matter, and is missing while it still loads.
 *  An id of '' means a clear sentence that is not on the list; no id means a noise. */
export function languages(arabic, english) {
  const inArabic = buildMatcher(arabic), inEnglish = buildMatcher(english);
  const list = english.flatMap(({ id, q }) => q.map((text) => ({ id, text })));
  return {
    questions: list.map((x) => x.text),
    async tell({ text, sure, seconds, listen }) {
      const a = inArabic(text)[0], asArabic = { language: 'ar', text, best: a };
      // When the Arabic recognizer hears English it writes little or nothing, and it is unsure of what it writes.
      // The weights were fitted on 400 recordings, half of them real people: Arabs and others speaking English, and Arabic.
      // Above zero means English. What the guest spoke before does not count: people change language to try him.
      const written = text.replace(/[^\p{L}\p{N}]/gu, ''), rate = Math.min(written.length / seconds, 14), doubt = -Math.max(sure, -2), nothing = written ? 0 : 1;
      const first = -1.11 - 0.26 * rate - 2.08 * (a?.s ?? 0) + 13.5 * doubt + 4.96 * nothing;
      if (!listen) return first < 0 ? asArabic : { language: 'en', text, best: { id: written ? '' : undefined, s: 0 } };
      if (first < -3.5) return asArabic;
      const heard = await listen(), w = inEnglish(heard.text)[0];
      if (-1.28 - 0.25 * rate - 1.65 * (a?.s ?? 0) + 12.2 * doubt + 4.4 * nothing + 3.75 * (w?.s ?? 0) + 1.2 * Math.max(heard.sure, -3) < 0) return asArabic;
      const [fit] = await heard.best(), s = fit?.s ?? -9, id = list[fit?.i]?.id;
      const known = s > FITS || (w?.s > 0.5 && w.id === id);
      const clear = heard.sure > -0.7 && heard.text.split(/\s+/).length >= 3; // a sentence, not a noise
      return { language: 'en', text: heard.text, best: { id: known ? id : clear ? '' : undefined, s: Math.exp(Math.min(0, s)) } };
    },
  };
}
