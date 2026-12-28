import { HeadAudio } from 'headaudio';

// The host is filmed footage. Every clip starts and ends in the same pose, so clips join without a visible cut.
// While a clip plays, the mouth is drawn live on top: the shape that fits the sound, moved with the head.
// Files in /avatars/<id>/: host.json (head position per frame, mouth shapes), mouths.webp, and the clips.

const FOOTAGE = 2; // raise it when the clips change, or a tube shows the old ones for a day
const REST = [0.004, 0.64]; // lips closed: [how open, how wide]
const VISEMES = {
  aa: [0.21, 0.67], E: [0.15, 0.71], I: [0.09, 0.73], O: [0.16, 0.54], U: [0.07, 0.5],
  PP: [0, 0.6], FF: [0.03, 0.64], TH: [0.07, 0.64], DD: [0.07, 0.66], kk: [0.11, 0.66],
  CH: [0.07, 0.55], SS: [0.04, 0.7], nn: [0.07, 0.66], RR: [0.07, 0.57],
};
const LIP_DELAY = 0.1; // seconds the lip detection needs; the sound waits for it
const pick = (list) => list[Math.floor(Math.random() * list.length)];
const ease = (from, to, ms, tau) => from + (to - from) * (1 - Math.exp(-ms / tau));

export async function openHost({ canvas, audio, url, sampleRate, onVoiceEnd }) {
  const file = async (name, as) => {
    const r = await fetch(`${url}/${name}?v=${FOOTAGE}`);
    if (!r.ok) throw new Error('The host could not be loaded.');
    return r[as]();
  };
  const [data, mouths] = await Promise.all([file('host.json', 'json'), file('mouths.webp', 'blob').then(createImageBitmap)]);
  const { mouth } = data;
  const g = canvas.getContext('2d', { alpha: false });
  canvas.width = data.width;
  canvas.height = data.height;

  // ---------- clips ----------

  const clips = {};
  await Promise.all(Object.entries(data.clips).map(async ([name, track]) => {
    // Kept in memory, so a weak network cannot make the host stutter.
    const video = Object.assign(document.createElement('video'), { muted: true, playsInline: true, preload: 'auto' });
    video.src = URL.createObjectURL(await file(`${name}.mp4`, 'blob'));
    await new Promise((ok, bad) => { video.oncanplaythrough = ok; video.onerror = () => bad(new Error('The host footage cannot be played.')); });
    const clip = (clips[name] = { name, video, track, frame: 0 });
    const seen = (_t, { mediaTime }) => { clip.frame = Math.round(mediaTime * data.fps); clip.fresh = true; video.requestVideoFrameCallback(seen); };
    video.requestVideoFrameCallback(seen);
  }));
  const talkClips = Object.keys(clips).filter((n) => n.startsWith('talk'));
  let current = clips.idle, next = null, fade = 0, fadeMs = 0;

  function change(name, ms) {
    if (next) { next.video.pause(); }
    next = clips[name];
    if (next === current) { next = null; current.video.currentTime = 0; return current.video.play().catch(() => {}); }
    fade = 0;
    fadeMs = ms;
    next.fresh = false;
    next.frame = 0;
    next.video.currentTime = 0;
    next.video.play().catch(() => {});
  }
  const following = () => (speaking ? pick(talkClips.filter((n) => n !== current.name)) : 'idle');

  // ---------- voice ----------

  let speaking = false, turnOver = false, playUntil = 0, lastChunk = 0;
  const playing = new Set();
  const voice = audio.createGain();
  const delay = new DelayNode(audio, { delayTime: LIP_DELAY });
  voice.connect(delay).connect(audio.destination);
  await audio.audioWorklet.addModule('/lib/headaudio/headworklet.min.mjs');
  const lips = new HeadAudio(audio, { parameterData: { vadGateActiveDb: -40, vadGateInactiveDb: -60 } });
  await lips.loadModel('/lib/headaudio/model-en-mixed.bin');
  voice.connect(lips);
  const heard = {};
  lips.onvalue = (name, value) => { heard[name.replace('viseme_', '')] = value; };

  function finish() {
    if (!speaking) return;
    speaking = false;
    onVoiceEnd();
  }

  // ---------- drawing ----------

  let open = REST[0], wide = REST[1], strength = 0, shape = 0, oldShape = 0, shapeFade = 1, last = performance.now();

  function moveMouth(ms) {
    lips.update(ms);
    let sum = 0, o = 0, w = 0;
    for (const [name, value] of Object.entries(heard)) {
      if (!VISEMES[name]) continue;
      sum += value;
      o += value * VISEMES[name][0];
      w += value * VISEMES[name][1];
    }
    const amount = speaking || playing.size ? Math.min(1, sum / 0.4) : 0;
    open = ease(open, REST[0] + amount * ((sum ? o / sum : 0) - REST[0]), ms, 35);
    wide = ease(wide, REST[1] + amount * ((sum ? w / sum : 0) - REST[1]), ms, 45);
    shapeFade = Math.min(1, shapeFade + ms / 70);
    if (shapeFade < 1) return;
    const off = ([a, b]) => Math.hypot((a - open) / 0.2, ((b - wide) / 0.24) * 0.7);
    let best = shape;
    if (open < 0.015 && amount < 0.1) best = 0;
    else mouth.shapes.forEach((s, i) => { if (off(s) < off(mouth.shapes[best]) - 0.04) best = i; });
    if (best !== shape) { oldShape = shape; shape = best; shapeFade = 0; }
  }

  function drawMouth(clip, alpha) {
    const t = clip.track[Math.min(clip.frame, clip.track.length - 1)];
    const part = (i, a) => {
      if (a <= 0) return;
      g.globalAlpha = a;
      g.drawImage(mouths, (i % mouth.cols) * mouth.cellW, Math.floor(i / mouth.cols) * mouth.cellH, mouth.cellW, mouth.cellH, mouth.x, mouth.y, mouth.w, mouth.h);
    };
    g.setTransform(...t.slice(0, 6));
    if (shapeFade < 1) part(oldShape, alpha * t[6]);
    part(shape, alpha * t[6] * shapeFade);
    g.resetTransform();
    g.globalAlpha = 1;
  }

  function draw(now) {
    const ms = Math.min(100, now - last);
    last = now;
    moveMouth(ms);

    const { video } = current;
    if (!next && (video.ended || video.duration - video.currentTime < 0.05)) change(following(), 120);
    else if (!next && speaking && current.name === 'idle') change(following(), 200);
    if (next?.fresh) fade = Math.min(1, fade + ms / fadeMs);

    g.drawImage(current.video, 0, 0, canvas.width, canvas.height);
    if (next && fade > 0) {
      g.globalAlpha = fade;
      g.drawImage(next.video, 0, 0, canvas.width, canvas.height);
      g.globalAlpha = 1;
    }
    const face = next && fade > 0.5 ? next : current;
    // At rest his own smile shows; as soon as he talks, or a clip in which he was filmed talking plays, ours does.
    strength = ease(strength, speaking || playing.size || face.name !== 'idle' ? 1 : 0, ms, 60);
    if (strength > 0.02) drawMouth(face, Math.min(1, strength * 1.05));
    if (next && fade >= 1) { current.video.pause(); current = next; next = null; }

    // The sound ended, or the network stopped halfway through a sentence.
    if (speaking && !playing.size && (turnOver || now - lastChunk > 1200)) finish();
  }
  await current.video.play().catch(() => {});
  (function loop(now) { draw(now); requestAnimationFrame(loop); })(last);

  return {
    get speaking() { return speaking; },
    get clip() { return current.name; },
    get mouth() { return shape; },
    /** 16-bit mono PCM */
    say(buffer) {
      if (!speaking) { speaking = true; turnOver = false; playUntil = 0; }
      lastChunk = performance.now();
      const pcm = new Int16Array(buffer);
      if (!pcm.length) return;
      const sound = audio.createBuffer(1, pcm.length, sampleRate);
      const out = sound.getChannelData(0);
      for (let i = 0; i < pcm.length; i++) out[i] = pcm[i] / 32768;
      const source = new AudioBufferSourceNode(audio, { buffer: sound });
      source.connect(voice);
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
    greet() { if (clips.greet) change('greet', 200); },
  };
}
