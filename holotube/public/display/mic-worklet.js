// Collects the microphone into ~40 ms blocks of 16-bit mono PCM.
class Mic extends AudioWorkletProcessor {
  constructor() {
    super();
    this.size = Math.round(sampleRate * 0.04);
    this.reset();
  }
  reset() { this.out = new Int16Array(this.size); this.n = 0; this.sum = 0; }
  process([input]) {
    for (const s of input[0] ?? []) {
      const v = Math.max(-1, Math.min(1, s));
      this.out[this.n++] = v * 32767;
      this.sum += v * v;
      if (this.n === this.size) {
        this.port.postMessage({ pcm: this.out.buffer, level: Math.sqrt(this.sum / this.size) }, [this.out.buffer]);
        this.reset();
      }
    }
    return true;
  }
}
registerProcessor('mic', Mic);
