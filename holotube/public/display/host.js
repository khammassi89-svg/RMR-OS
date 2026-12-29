import { HeadAudio } from 'headaudio';
import { openVoice } from './voice.js';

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
const JOIN = 0.22; // seconds before its end a clip hands over: both still move, so the head never stops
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
  await Promise.all([...Object.entries(data.clips), ['again', data.clips.idle]].map(async ([key, track]) => { // resting twice, so that rest can follow rest
    const name = key === 'again' ? 'idle' : key;
    // Kept in memory, so a weak network cannot make the host stutter.
    const video = Object.assign(document.createElement('video'), { muted: true, playsInline: true, preload: 'auto' });
    video.src = URL.createObjectURL(await file(`${name}.mp4`, 'blob'));
    await new Promise((ok, bad) => { video.oncanplaythrough = ok; video.onerror = () => bad(new Error('The host footage cannot be played.')); });
    const clip = (clips[key] = { name, video, track, frame: 0 });
    const seen = (_t, { mediaTime }) => { clip.frame = Math.round(mediaTime * data.fps); clip.fresh = true; video.requestVideoFrameCallback(seen); };
    video.requestVideoFrameCallback(seen);
  }));
  const talkClips = Object.keys(clips).filter((n) => n.startsWith('talk'));
  let current = clips.idle, next = null, fade = 0, fadeMs = 0;

  // Wound back while nobody sees it, so it starts at once when it is needed.
  const rest = ({ video }) => { video.pause(); video.currentTime = 0; };

  function change(name, ms) {
    if (next) rest(next);
    next = clips[name];
    if (next === current) { next = null; current.video.currentTime = 0; return current.video.play().catch(() => {}); }
    fade = 0;
    fadeMs = ms;
    next.fresh = false;
    next.frame = 0;
    next.video.play().catch(() => {});
  }
  const following = () => (voice.speaking ? pick(talkClips.filter((n) => n !== current.name)) : current === clips.idle ? 'again' : 'idle');

  // ---------- voice ----------

  const voice = openVoice({ audio, sampleRate, onVoiceEnd });
  const delay = new DelayNode(audio, { delayTime: LIP_DELAY });
  voice.out.connect(delay).connect(audio.destination);
  await audio.audioWorklet.addModule('/lib/headaudio/headworklet.min.mjs');
  const lips = new HeadAudio(audio, { parameterData: { vadGateActiveDb: -40, vadGateInactiveDb: -60 } });
  await lips.loadModel('/lib/headaudio/model-en-mixed.bin');
  voice.out.connect(lips);
  const heard = {};
  lips.onvalue = (name, value) => { heard[name.replace('viseme_', '')] = value; };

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
    const amount = voice.sounding ? Math.min(1, sum / 0.4) : 0;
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
    if (!next && (video.ended || video.duration - video.currentTime < JOIN)) change(following(), 160);
    else if (!next && voice.speaking && current.name === 'idle') change(following(), 260);
    if (next?.fresh) fade = Math.min(1, fade + ms / fadeMs);

    g.drawImage(current.video, 0, 0, canvas.width, canvas.height);
    if (next && fade > 0) {
      g.globalAlpha = fade * fade * (3 - 2 * fade);
      g.drawImage(next.video, 0, 0, canvas.width, canvas.height);
      g.globalAlpha = 1;
    }
    const face = next && fade > 0.5 ? next : current;
    // At rest his own smile shows; as soon as he talks, or a clip in which he was filmed talking plays, ours does.
    strength = ease(strength, voice.sounding || face.name !== 'idle' ? 1 : 0, ms, 60);
    if (strength > 0.02) drawMouth(face, Math.min(1, strength * 1.05));
    if (next && fade >= 1) { rest(current); current = next; next = null; }

    voice.check(now);
  }
  await current.video.play().catch(() => {});
  (function loop(now) { draw(now); requestAnimationFrame(loop); })(last);

  return {
    get speaking() { return voice.speaking; },
    get clip() { return current.name; },
    get mouth() { return shape; },
    say: voice.say, endOfTurn: voice.endOfTurn, stop: voice.stop,
    greet() { if (clips.greet) change('greet', 200); },
    hear() {},
  };
}
