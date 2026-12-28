// Turns sound into what the speech recognizer reads: 128-band Kaldi-style log-mel features at 16 kHz.
export const RATE = 16000;
const FRAME = 400, SHIFT = 160, FFT = 512, BANDS = 128;

/** Changes a stream of 16-bit PCM blocks to 16 kHz, keeping what it needs between blocks. */
export function resampler(from) {
  const step = from / RATE, reach = Math.ceil(16 * Math.max(1, step)), cut = Math.min(1, 1 / step) * 0.94;
  let past = new Float32Array(reach * 2), at = reach;
  return (pcm) => {
    const x = new Float32Array(past.length + pcm.length);
    x.set(past);
    for (let i = 0; i < pcm.length; i++) x[past.length + i] = pcm[i] / 32768;
    const out = [];
    for (; at + reach < x.length; at += step) {
      const mid = Math.floor(at);
      let sum = 0;
      for (let i = mid - reach + 1; i <= mid + reach; i++) {
        const d = i - at, w = 0.5 + 0.5 * Math.cos((Math.PI * d) / (reach + 1)), p = Math.PI * d * cut;
        sum += x[i] * w * cut * (Math.abs(p) < 1e-9 ? 1 : Math.sin(p) / p);
      }
      out.push(sum);
    }
    const drop = Math.max(0, Math.floor(at) - reach);
    past = x.slice(drop);
    at -= drop;
    return Float32Array.from(out);
  };
}

const window = Float64Array.from({ length: FRAME }, (_, i) => (0.5 - 0.5 * Math.cos((2 * Math.PI * i) / (FRAME - 1))) ** 0.85);
const mel = (f) => 1127 * Math.log(1 + f / 700);
const bands = (() => {
  const low = mel(20), width = (mel(RATE / 2) - low) / (BANDS + 1);
  return Array.from({ length: BANDS }, (_, b) => {
    const left = low + b * width, mid = left + width, right = mid + width, w = [];
    for (let k = 0; k < FFT / 2; k++) {
      const m = mel((k * RATE) / FFT);
      if (m > left && m < right) w.push([k, m <= mid ? (m - left) / (mid - left) : (right - m) / (right - mid)]);
    }
    return w;
  });
})();

function fft(re, im) {
  const n = re.length;
  for (let i = 1, j = 0; i < n; i++) {
    let bit = n >> 1;
    for (; j & bit; bit >>= 1) j ^= bit;
    j ^= bit;
    if (i < j) { [re[i], re[j]] = [re[j], re[i]]; [im[i], im[j]] = [im[j], im[i]]; }
  }
  for (let len = 2; len <= n; len <<= 1) {
    const a = (-2 * Math.PI) / len;
    for (let k = 0; k < len / 2; k++) {
      const c = Math.cos(a * k), s = Math.sin(a * k);
      for (let i = k; i < n; i += len) {
        const j = i + len / 2, r = re[j] * c - im[j] * s, q = re[j] * s + im[j] * c;
        re[j] = re[i] - r; im[j] = im[i] - q; re[i] += r; im[i] += q;
      }
    }
  }
}

/** Returns { data, frames }: BANDS rows of `frames` values. */
export function features(x) {
  const frames = Math.floor((x.length + SHIFT / 2) / SHIFT), data = new Float32Array(BANDS * frames);
  const re = new Float64Array(FFT), im = new Float64Array(FFT);
  for (let f = 0; f < frames; f++) {
    const start = f * SHIFT + SHIFT / 2 - FRAME / 2;
    re.fill(0); im.fill(0);
    let mean = 0;
    for (let i = 0; i < FRAME; i++) {
      let p = start + i;
      while (p < 0 || p >= x.length) p = p < 0 ? -p - 1 : 2 * x.length - 1 - p; // mirrored at both ends
      mean += re[i] = x[p] * 32768;
    }
    mean /= FRAME;
    for (let i = 0; i < FRAME; i++) re[i] -= mean;
    for (let i = FRAME - 1; i > 0; i--) re[i] = (re[i] - 0.97 * re[i - 1]) * window[i];
    re[0] = re[0] * 0.03 * window[0];
    fft(re, im);
    for (let b = 0; b < BANDS; b++) {
      let e = 0;
      for (const [k, w] of bands[b]) e += w * (re[k] * re[k] + im[k] * im[k]);
      data[b * frames + f] = Math.log(Math.max(e, 1.1920929e-7));
    }
  }
  return { data, frames };
}
