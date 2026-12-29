// Arabic speech recognition on the device itself: Nawah-ASR-60M-Max (a transducer) with ONNX Runtime.
import { features } from './sound.js';

/** ort: the ONNX Runtime module. load(name) returns the bytes of a model file.
 *  Listening returns { text, sure }: `sure` is near 0 when each piece was clear, and negative when the model guessed. */
export async function openRecognizer(ort, load) {
  const vocab = JSON.parse(new TextDecoder().decode(await load('config.json'))).id_to_token;
  const open = async (name) => ort.InferenceSession.create(await load(name));
  const encoder = await open('encoder.int8.onnx'), decoder = await open('decoder.onnx'), joiner = await open('joiner.onnx');
  const T = (type, data, dims) => new ort.Tensor(type, data, dims);
  const zero = () => T('float32', new Float32Array(2 * 320), [2, 1, 320]);
  const listenTo = (token, h, c) => decoder.run({ token: T('int64', BigInt64Array.of(BigInt(token)), [1, 1]), h, c });

  return async (sound) => {
    const { data, frames } = features(sound);
    const { encoded } = await encoder.run({ features: T('float32', data, [1, 128, frames]) });
    const [, steps, size] = encoded.dims;
    let state = await listenTo(0, zero(), zero()), text = '', here = 0, sum = 0, n = 0;
    for (let t = 0; t < steps;) {
      const { logits } = await joiner.run({ enc: T('float32', encoded.data.slice(t * size, (t + 1) * size), [1, size]), pred: state.pred });
      const v = logits.data;
      let token = 0, wait = 1024;
      for (let i = 1; i < 1024; i++) if (v[i] > v[token]) token = i;
      for (let i = 1025; i < v.length; i++) if (v[i] > v[wait]) wait = i;
      wait -= 1024;
      if (token === 0) { t += Math.max(wait, 1); here = 0; continue; }
      let all = 0;
      for (let i = 0; i < 1024; i++) all += Math.exp(v[i] - v[token]);
      sum -= Math.log(all);
      n++;
      text += vocab[token];
      state = await listenTo(token, state.h_out, state.c_out);
      t += wait;
      here = wait ? 0 : here + 1;
      if (here >= 10) { t++; here = 0; }
    }
    return { text: text.replaceAll('▁', ' ').trim(), sure: n ? sum / n : 0 };
  };
}
