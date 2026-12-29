// The host's voice: sound arrives in pieces and is played without gaps. Every kind of host uses it.
export function openVoice({ audio, sampleRate, onVoiceEnd }) {
  const out = audio.createGain(), playing = new Set();
  let speaking = false, turnOver = false, playUntil = 0, lastChunk = 0;
  return {
    out,
    get speaking() { return speaking; },
    get sounding() { return speaking || playing.size > 0; },
    /** Call it for every picture: the sound ended, or the network stopped halfway through a sentence. */
    check(now) {
      if (!speaking || playing.size || (!turnOver && now - lastChunk <= 1200)) return;
      speaking = false;
      onVoiceEnd();
    },
    /** 16-bit mono PCM */
    say(buffer) {
      if (!speaking) { speaking = true; turnOver = false; playUntil = 0; }
      lastChunk = performance.now();
      const pcm = new Int16Array(buffer);
      if (!pcm.length) return;
      const sound = audio.createBuffer(1, pcm.length, sampleRate), x = sound.getChannelData(0);
      for (let i = 0; i < pcm.length; i++) x[i] = pcm[i] / 32768;
      const source = new AudioBufferSourceNode(audio, { buffer: sound });
      source.connect(out);
      playUntil = Math.max(playUntil, audio.currentTime + 0.05);
      source.start(playUntil);
      playUntil += sound.duration;
      playing.add(source);
      source.onended = () => { playing.delete(source); lastChunk = performance.now(); };
    },
    endOfTurn() { turnOver = true; },
    stop() {
      playing.forEach((s) => { s.onended = null; s.stop(); });
      playing.clear();
      speaking = false;
    },
  };
}
