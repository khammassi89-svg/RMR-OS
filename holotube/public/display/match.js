// Finds which prepared question a guest meant. Works on imperfect speech recognition: every word is compared by its letters.
export const norm = (s) => s.toLowerCase().normalize('NFKC').replace(/[\u064b-\u065f\u0670\u0640]/g, '').replace(/[أإآٱ]/g, 'ا').replace(/ى/g, 'ي').replace(/ة/g, 'ه').replace(/ؤ/g, 'و').replace(/ئ/g, 'ي')
  .replace(/colour/g, 'color').replace(/[^\p{L}\p{N}]+/gu, ' ').trim();
// Words that say nothing about the topic.
const FILL = new Set(norm('لو سمحت من فضلك ممكن يا اخوي طيب زين والله بس اللي هاي هذي هذا هذه هني عندكم مالكم مال في هل ان انا انتو يعني الحين اقدر نقدر ابي ابغي نبي اريد عن على the a an is are do does you your it of to can i please could would me in for have this that').split(' '));
// Question words: weak alone, but they separate "where" from "how much".
const ASK = new Set(norm('شنو ايش ما ماذا وش منو من مين وين اين كم شكثر بكم متى ليش لماذا شلون كيف what who where how when why much many which').split(' '));
const SAME = [['زهره', 'ورده', 'ورد', 'زهور', 'ازهار', 'زهر', 'ورود', 'هالزهره', 'هالورده'], ['يديد', 'جديد'], ['شكثر', 'كم'], ['شنو', 'ايش', 'وش', 'ماذا'], ['منو', 'مين'], ['وين', 'اين'], ['ليش', 'لماذا'], ['شلون', 'كيف'],
  ['سعر', 'بكم', 'اسعار', 'تكلف'], ['ماي', 'ماء', 'مياه'], ['خضار', 'خضروات', 'خضره'], ['عيال', 'اطفال', 'عوايل', 'اولاد'], ['حديقه', 'حدايق'], ['تلفون', 'تليفون', 'هاتف', 'جوال'], ['راوني', 'ورني', 'وريني', 'تراويني', 'فرجيني', 'اشوف', 'تشوف', 'نشوف', 'شوف', 'ارني', 'صوره', 'صور'],
  ['دياي', 'دجاج'], ['ازور', 'نزور', 'زياره', 'زيارات'], ['تصمم', 'تصممون', 'اصمم', 'تصميم'], ['اسقي', 'اسقيها', 'سقي'], ['اسم', 'سمي', 'سميت', 'سميتوها', 'مسمينها', 'تسميه'], ['اشتري', 'شراء', 'اشتريها'], ['flower', 'flowers'], ['price', 'cost']];
const strip = (w) => {
  if (w.length > 4) w = w.replace(/^(وال|بال|هال|لل|ال)/, '');
  if (w.length > 5) w = w.replace(/(كم|ها|هم)$/, '');
  return w;
};
const same = new Map(SAME.flatMap((g) => g.map((w) => [strip(norm(w)), strip(norm(g[0]))])));
const words = (s) => norm(s).split(' ').filter(Boolean).map((raw) => { const w = strip(raw); return { w: same.get(w) ?? w, soft: FILL.has(raw) || FILL.has(w) ? 0.1 : ASK.has(raw) ? 0.45 : 1 }; });
const seen = new Map();
const grams = (w) => {
  if (!seen.has(w)) { const p = `^${w}$`, g = new Set(); for (let i = 0; i < p.length - 1; i++) { g.add(p.slice(i, i + 2)); if (i < p.length - 2) g.add(p.slice(i, i + 3)); } seen.set(w, g); }
  return seen.get(w);
};
const alike = (a, b) => { if (a === b) return 1; const A = grams(a), B = grams(b); let n = 0; for (const x of A) if (B.has(x)) n++; const d = (2 * n) / (A.size + B.size); return d > 0.38 ? d : 0; };

/** topics: [{ id, q: [phrasings] }]. Returns heard text -> the best topics, each with a score from 0 to 1. */
export function buildMatcher(topics) {
  const phrases = topics.flatMap((t) => t.q.map((q) => ({ id: t.id, q, w: words(q) })));
  const df = new Map();
  for (const t of topics) for (const w of new Set(t.q.flatMap((q) => words(q).map((x) => x.w)))) df.set(w, (df.get(w) ?? 0) + 1);
  const N = Math.log(1 + topics.length), rare = (w) => Math.log(1 + topics.length / (df.get(w) ?? 1)) / N;
  const known = [...df.keys()];
  return (heard) => {
    const h = words(heard).map((x) => { // how much each heard word matters, judged by the known word it is nearest to
      let best = 0, near = x.w; for (const k of known) { const d = alike(x.w, k); if (d > best) { best = d; near = k; } }
      return { ...x, v: x.soft * (best > 0.5 ? rare(near) : 0.55) };
    });
    const top = new Map();
    for (const p of phrases) {
      let hit = 0, all = 0, used = 0, said = 0;
      for (const k of p.w) { const v = k.soft * rare(k.w); let m = 0; for (const x of h) m = Math.max(m, alike(x.w, k.w)); all += v; hit += v * m; }
      for (const x of h) { let m = 0; for (const k of p.w) m = Math.max(m, alike(x.w, k.w)); said += x.v; used += x.v * m; }
      const r = hit / (all || 1), c = used / (said || 1), s = r + c ? (2 * r * c) / (r + c) : 0;
      if (s > (top.get(p.id)?.s ?? 0)) top.set(p.id, { id: p.id, s, q: p.q });
    }
    return [...top.values()].sort((a, b) => b.s - a.s).slice(0, 3);
  };
}

const SURE = 0.42;
/** What to do with the best matches: { id } to answer, id '' to apologize, no id to stay quiet. */
export function choose([best], heard) {
  if (best && best.s >= SURE) return best;
  return { id: norm(heard).split(' ').filter((w) => w.length > 1).length >= 3 ? '' : undefined, s: best?.s ?? 0 };
}
