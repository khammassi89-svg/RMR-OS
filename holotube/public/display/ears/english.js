// English speech recognition on the device itself: Moonshine (an encoder and a decoder, MIT licence) with ONNX Runtime.
// It writes down what it hears freely, and it also asks the model which of the prepared questions fits the sound best.
// The second is far better with accents, noise and names such as Lusail.
const FIRST = 1, LAST = 2, BEAM = 8, FAR = 9;

/** Text to the model's pieces: the usual merging of the most frequent pairs. */
export function pieces(model) {
  const rank = new Map(model.merges.map((m, i) => [Array.isArray(m) ? m.join(' ') : m, i]));
  return (text) => {
    const p = [...`▁${text.replaceAll(' ', '▁')}`];
    for (;;) {
      let best = Infinity, at = -1;
      for (let i = 0; i + 1 < p.length; i++) { const r = rank.get(`${p[i]} ${p[i + 1]}`) ?? Infinity; if (r < best) { best = r; at = i; } }
      if (at < 0) return p.map((x) => model.vocab[x]).filter((id) => id !== undefined);
      p.splice(at, 2, p[at] + p[at + 1]);
    }
  };
}

/** ort: the ONNX Runtime module. load(name) returns the bytes of a model file. questions: [text, ...].
 *  Listening returns { text, sure, best }: `sure` is 0 for a clear text and negative for a doubtful one. best() resolves to the
 *  questions that fit, [{ i, s }]: s is near 0 when question i explains the sound as well as the text does, and negative when it does not. */
export async function openEnglish(ort, load, questions = []) {
  const read = async (name) => JSON.parse(new TextDecoder().decode(await load(name)));
  const { model, added_tokens: added } = await read('tokenizer.json'), shape = await read('config.json');
  const layers = shape.decoder_num_hidden_layers, heads = shape.decoder_num_key_value_heads, width = shape.hidden_size / shape.decoder_num_attention_heads;
  const vocab = [];
  for (const [piece, id] of Object.entries(model.vocab)) vocab[id] = piece;
  for (const { id } of added) vocab[id] = '';
  const encoder = await ort.InferenceSession.create(await load('onnx/encoder_model_int8.onnx'));
  const decoder = await ort.InferenceSession.create(await load('onnx/decoder_model_merged_int8.onnx'));
  const names = (side) => Array.from({ length: layers }, (_, i) => [`${i}.${side}.key`, `${i}.${side}.value`]).flat();
  const own = names('decoder'), heard = names('encoder');

  // The questions as a tree of pieces: those that begin alike share the work.
  const split = pieces(model), tree = { next: new Map(), ends: [] };
  questions.forEach((q, i) => {
    let node = tree;
    for (const id of split(q[0].toUpperCase() + q.slice(1))) {
      if (!node.next.has(id)) node.next.set(id, { next: new Map(), ends: [] });
      node = node.next.get(id);
    }
    node.ends.push(i);
  });
  const stops = [LAST, ...['?', '.', ',', '!'].map((c) => model.vocab[c])];

  /** One step for several beginnings at once. Returns a function that gives the log chance of a piece after beginning b. */
  async function step(tokens, sound, past, first) {
    const out = await decoder.run({
      input_ids: new ort.Tensor('int64', BigInt64Array.from(tokens, BigInt), [tokens.length, 1]), encoder_hidden_states: sound,
      use_cache_branch: new ort.Tensor('bool', Uint8Array.of(first ? 0 : 1), [1]), ...past,
    });
    const { data } = out.logits, size = data.length / tokens.length;
    const rows = tokens.map((_, b) => {
      const v = data.subarray(b * size, (b + 1) * size);
      let top = 0, all = 0;
      for (let i = 1; i < size; i++) if (v[i] > v[top]) top = i;
      for (let i = 0; i < size; i++) all += Math.exp(v[i] - v[top]);
      return { v, top, all: v[top] + Math.log(all) };
    });
    const now = { ...past };
    for (const n of first ? [...own, ...heard] : own) now[`past_key_values.${n}`] = out[`present.${n}`];
    return { chance: (b, id) => rows[b].v[id] - rows[b].all, top: rows[0].top, past: now };
  }
  /** The memories of the beginnings that go on, in their new order. */
  const pick = (past, from) => {
    const now = { ...past };
    for (const n of own) {
      const { data, dims } = past[`past_key_values.${n}`], one = data.length / dims[0], d = new Float32Array(one * from.length);
      from.forEach((b, i) => d.set(data.subarray(b * one, (b + 1) * one), i * one));
      now[`past_key_values.${n}`] = new ort.Tensor('float32', d, [from.length, ...dims.slice(1)]);
    }
    return now;
  };

  return async (wave) => {
    const { last_hidden_state: sound } = await encoder.run({ input_values: new ort.Tensor('float32', wave, [1, wave.length]) });
    const none = Object.fromEntries([...own, ...heard].map((n) => [`past_key_values.${n}`, new ort.Tensor('float32', new Float32Array(0), [1, heads, 0, width])]));
    const start = await step([FIRST], sound, none, true);

    const most = Math.ceil((wave.length / 16000) * 6.5) + 2; // nobody speaks faster; without a limit noise can make it repeat itself
    let text = '', free = 0, now = start, n = 0;
    while (n++ < most) {
      free += now.chance(0, now.top);
      if (now.top === LAST) break;
      text += vocab[now.top] ?? '';
      now = await step([now.top], sound, now.past, false);
    }

    const best = async () => {
      let paths = [{ node: tree, s: 0 }], now = start;
      const found = [];
      while (paths.length) {
        const more = [];
        paths.forEach(({ node, s, length = 0 }, b) => {
          if (node.ends.length) { const end = s + Math.max(...stops.map((id) => now.chance(b, id))); for (const i of node.ends) found.push({ i, s: (end - free) / (length + 1) }); }
          for (const [id, next] of node.next) more.push({ node: next, s: s + now.chance(b, id), length: length + 1, id, b });
        });
        more.sort((x, y) => y.s - x.s);
        paths = more.slice(0, BEAM).filter((p) => p.s > more[0].s - FAR);
        if (paths.length) now = await step(paths.map((p) => p.id), sound, pick(now.past, paths.map((p) => p.b)), false);
      }
      return found.sort((x, y) => y.s - x.s).slice(0, 5);
    };
    return { text: text.replaceAll('▁', ' ').replace(/<0x[0-9A-F]{2}>/g, '').trim(), sure: free / n, best };
  };
}
