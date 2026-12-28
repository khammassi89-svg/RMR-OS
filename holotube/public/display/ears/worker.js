// The ears: finds where a guest speaks, then writes down what was said. Nothing leaves the device.
import * as ort from '/lib/ort/ort.wasm.min.mjs';
import { keep } from './keep.js';
import { RATE, resampler } from './sound.js';
import { openRecognizer } from './recognize.js';

const MODEL = 'https://huggingface.co/oddadmix/Nawah-ASR-60M-Max-Arabic-ONNX/resolve/1fefe017350e857c7d2449f9c9b4547a0e49f72c/';
const BLOCK = 512;                 // 32 ms
const START = 0.5, STOP = 0.35;    // how sure the detector must be that someone speaks
const QUIET = 20, SHORTEST = 9;    // blocks: 0.64 s of silence ends a question; less than 0.3 s of speech is a noise
const LONGEST = 12 * RATE, BEFORE = 10;

ort.env.wasm.numThreads = 1;
ort.env.logLevel = 'error';

let toRate, detector, recognize, state, context, rest, before, said, speech, silence, turn = 0;
let queue = Promise.resolve();

function reset() {
  state = new ort.Tensor('float32', new Float32Array(256), [2, 1, 128]);
  context = new Float32Array(64);
  rest = new Float32Array(0);
  before = [];
  said = null;
  speech = silence = 0;
}

async function hear(block) {
  const input = new Float32Array(64 + BLOCK);
  input.set(context);
  input.set(block, 64);
  context = block.slice(-64);
  const out = await detector.run({ input: new ort.Tensor('float32', input, [1, input.length]), state, sr: new ort.Tensor('int64', BigInt64Array.of(BigInt(RATE)), []) });
  state = out.stateN;
  const sure = out.output.data[0];
  if (!said) {
    before.push(block);
    if (before.length > BEFORE) before.shift();
    if (sure < START) return;
    said = before;
    before = [];
    speech = silence = 0;
  } else said.push(block);
  if (sure >= START) speech++;
  silence = sure < STOP ? silence + 1 : 0;
  if (silence < QUIET && said.length * BLOCK < LONGEST) return;
  const blocks = said, enough = speech >= SHORTEST;
  reset();
  if (!enough) return;
  const sound = new Float32Array(blocks.length * BLOCK);
  blocks.forEach((b, i) => sound.set(b, i * BLOCK));
  const t = performance.now(), mine = turn;
  const text = await recognize(sound);
  if (mine === turn) postMessage({ type: 'heard', text, seconds: sound.length / RATE, ms: Math.round(performance.now() - t) });
}

async function start(rate) {
  toRate = resampler(rate);
  const wasm = await keep('/lib/ort/ort-wasm-simd-threaded.wasm');
  ort.env.wasm.wasmBinary = await wasm.arrayBuffer();
  ort.env.wasm.wasmPaths = '/lib/ort/';
  detector = await ort.InferenceSession.create(new Uint8Array(await (await keep('/display/ears/silero_vad.onnx')).arrayBuffer()));
  recognize = await openRecognizer(ort, async (name) => new Uint8Array(await (await keep(MODEL + name)).arrayBuffer()));
  await recognize(new Float32Array(RATE)); // the first run is slow
  reset();
  postMessage({ type: 'ready' });
}

onmessage = ({ data }) => {
  if (data.rate) return start(data.rate).catch((e) => postMessage({ type: 'failed', text: e.message }));
  if (data.reset) turn++;
  const mine = turn;
  queue = queue.then(async () => {
    if (mine !== turn) return;
    if (data.reset) return reset();
    const x = toRate(new Int16Array(data.pcm)), all = new Float32Array(rest.length + x.length);
    all.set(rest);
    all.set(x, rest.length);
    let i = 0;
    for (; i + BLOCK <= all.length && mine === turn; i += BLOCK) { rest = new Float32Array(0); await hear(all.slice(i, i + BLOCK)); }
    if (mine === turn) rest = all.slice(i);
  }).catch((e) => console.error('[ears]', e));
};
