// The ears: finds where a guest speaks, then writes down what was said. Nothing leaves the device.
import * as ort from '/lib/ort/ort.wasm.min.mjs';
import { keep } from './keep.js';
import { RATE, resampler } from './sound.js';
import { openRecognizer } from './recognize.js';
import { openEnglish } from './english.js';
import { languages } from './language.js';

const MODEL = 'https://huggingface.co/oddadmix/Nawah-ASR-60M-Max-Arabic-ONNX/resolve/1fefe017350e857c7d2449f9c9b4547a0e49f72c/';
const ENGLISH = 'https://huggingface.co/onnx-community/moonshine-base-ONNX/resolve/b1e9b6aae3c3c7298f10c3798393fdf38e8fbbad/';
const BLOCK = 512;                 // 32 ms
const START = 0.5, STOP = 0.35;    // how sure the detector must be that someone speaks
const QUIET = 20, SHORTEST = 9;    // blocks: 0.64 s of silence ends a question; less than 0.3 s of speech is a noise
const LONGEST = 12 * RATE, BEFORE = 10;

ort.env.wasm.numThreads = 1;
ort.env.logLevel = 'error';

let loud = 0; // a voice must be at least this strong to count as the guest's; quieter voices are the hall
let peak = 0, levels = [];
let toRate, detector, recognize, state, context, rest, before, said, speech, silence, turn = 0;
let inEnglish = null, guide, last; // English is ready later than Arabic; the guest's language, once known
let queue = Promise.resolve();

function reset() {
  state = new ort.Tensor('float32', new Float32Array(256), [2, 1, 128]);
  context = new Float32Array(64);
  rest = new Float32Array(0);
  before = [];
  said = null;
  speech = silence = 0;
  levels = [];
}

const strength = (block) => { let sum = 0; for (const v of block) sum += v * v; return Math.sqrt(sum / block.length); };

async function hear(block) {
  const level = strength(block);
  // A quiet microphone is made louder for the detector only; `loud` is compared with the real strength.
  peak = Math.max(level, peak * 0.998);
  const gain = Math.min(8, Math.max(1, 0.1 / (peak || 1)));
  const input = new Float32Array(64 + BLOCK);
  input.set(context);
  const louder = block.map((v) => v * gain);
  input.set(louder, 64);
  context = louder.slice(-64);
  const out = await detector.run({ input: new ort.Tensor('float32', input, [1, input.length]), state, sr: new ort.Tensor('int64', BigInt64Array.of(BigInt(RATE)), []) });
  state = out.stateN;
  levels.push(level);
  if (levels.length > 6) levels.shift();
  // Speech dips between syllables, so the strongest of the last blocks decides whether this voice is near.
  const near = Math.max(...levels) >= loud, sure = near ? out.output.data[0] : 0;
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
  const level95 = blocks.map(strength).sort((a, b) => a - b)[Math.floor(blocks.length * 0.95)];
  const t = performance.now(), mine = turn;
  // The silence around the words says nothing about how fast somebody speaks.
  const seconds = Math.max(0.3, ((blocks.length - BEFORE - QUIET) * BLOCK) / RATE);
  const { language, text, best } = await guide.tell({ text: await recognize(sound), seconds, last, listen: inEnglish && (() => inEnglish(sound)) });
  if (mine !== turn) return;
  if (best?.id) last = language;
  postMessage({ type: 'heard', language, text, best, level: level95, seconds: sound.length / RATE, ms: Math.round(performance.now() - t) });
}

const model = (from) => async (name) => new Uint8Array(await (await keep(from + name)).arrayBuffer());

async function start({ rate, arabic, english }) {
  guide = languages(arabic, english);
  toRate = resampler(rate);
  const wasm = await keep('/lib/ort/ort-wasm-simd-threaded.wasm');
  ort.env.wasm.wasmBinary = await wasm.arrayBuffer();
  ort.env.wasm.wasmPaths = '/lib/ort/';
  detector = await ort.InferenceSession.create(new Uint8Array(await (await keep('/display/ears/silero_vad.onnx')).arrayBuffer()));
  recognize = await openRecognizer(ort, model(MODEL));
  await recognize(new Float32Array(RATE)); // the first run is slow
  reset();
  postMessage({ type: 'ready' });
}

// English comes after everything else, so a slow or missing download never keeps the host from speaking Arabic.
async function addEnglish() {
  const listen = await openEnglish(ort, model(ENGLISH), guide.questions);
  await (await listen(new Float32Array(RATE))).best();
  inEnglish = listen;
  postMessage({ type: 'english' });
}

onmessage = ({ data }) => {
  if (data.rate) return start(data).catch((e) => postMessage({ type: 'failed', text: e.message }));
  if (data.loud !== undefined) { loud = data.loud; return; }
  if (data.english) return addEnglish().catch((e) => console.warn('[ears] no English:', e.message));
  if (data.newGuest) last = undefined;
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
