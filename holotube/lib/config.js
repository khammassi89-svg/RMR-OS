import fs from 'node:fs';
import path from 'node:path';
import { partsIn, unpack } from './pack.js';

export const VOICES = ['Aoede', 'Charon', 'Fenrir', 'Kore', 'Leda', 'Orus', 'Puck', 'Zephyr'];

// The hosts that come with the app: footage in public/avatars/<id>/. Choosing one in the admin page also sets its name, voice and manner.
export const AVATARS = [
  {
    id: 'qatari', label: 'Qatari man', name: 'Hamad', voice: 'Charon',
    manner: 'You are a gracious Qatari man. Greet guests with "As-salamu alaykum" and a short welcome. When you speak Arabic, use polite Gulf Arabic as spoken in Qatar, clear enough for any Arabic speaker.',
  },
].map((a) => ({ ...a, picture: `/avatars/${a.id}/picture.webp` }));

export const DEFAULTS = {
  rev: 1,
  host: {
    name: AVATARS[0].name,
    voice: AVATARS[0].voice,
    avatar: AVATARS[0].id,
    manner: AVATARS[0].manner,
    greeting: 'Welcome the guest to our stand and ask what they would like to know.',
    languages: 'Arabic, English',
  },
  company: '',
  knowledge: '',
  media: [],
  // Recorded answers: with `on`, the host understands and answers on the device and never calls an AI service.
  // Categories can be switched off; their questions then get the polite apology.
  answers: { on: false, categories: [], items: [], offTopic: [], offTopicEnglish: [], welcome: [], sorry: [] },
  display: {
    background: '#ffffff',
    look: 'person',
    invite: 'مساعدك الذكي في خدمتك\nتفضّل اطرح سؤالك، ونجاوبك بإذن الله\nYour AI assistant. Ask me in Arabic or English.',
    rotation: 0,
    captions: true,
    allowInterrupt: false,
    startDistance: 1.5,
    listenDistance: 1.3,
    noise: 'hall',
    arabic: 'qatari',
    cameraRotation: 0,
    leaveSeconds: 8,
    silentSeconds: 60,
    maxMinutes: 10,
    attractMediaId: '',
  },
};

const str = (v, max, fallback = '') => (typeof v === 'string' ? v.trim().slice(0, max) : fallback);
const num = (v, min, max, fallback) =>
  Number.isFinite(Number(v)) && v !== '' && v !== null ? Math.min(max, Math.max(min, Number(v))) : fallback;
const NOISE = ['quiet', 'hall', 'loud'];
const LOOKS = ['person', 'orb']; // the filmed host, or a living circle of light
const ARABIC = ['qatari', 'standard'];
const rot = (v) => ([0, 90, 180, 270].includes(Number(v)) ? Number(v) : 0);

/** Turn anything the admin page (or a hand-edited file) sends into a valid config. */
export function cleanConfig(input = {}) {
  const h = input.host ?? {}, d = input.display ?? {}, D = DEFAULTS;
  const preset = AVATARS.find((a) => a.id === h.avatar) ?? AVATARS[0];
  const media = (Array.isArray(input.media) ? input.media : [])
    .filter((m) => m && /^[a-z0-9-]{1,40}$/.test(m.id) && /^[a-z0-9-]+\.[a-z0-9]+$/.test(m.file))
    .slice(0, 300)
    .map((m) => ({
      id: m.id,
      file: m.file,
      kind: m.kind === 'image' ? 'image' : 'video',
      title: str(m.title, 120) || m.id,
      when: str(m.when, 500),
    }));
  const answers = cleanAnswers(input.answers, media);
  return {
    rev: num(input.rev, 1, 1e9, 1),
    host: {
      name: str(h.name, 40) || preset.name,
      voice: str(h.voice, 60) || preset.voice,
      avatar: preset.id,
      manner: typeof h.manner === 'string' ? str(h.manner, 1000) : preset.manner,
      greeting: str(h.greeting, 600) || D.host.greeting,
      languages: str(h.languages, 200) || D.host.languages,
    },
    company: str(input.company, 120),
    knowledge: str(input.knowledge, 200_000),
    media,
    answers,
    display: {
      background: /^#[0-9a-f]{6}$/i.test(d.background) ? d.background : D.display.background,
      look: LOOKS.includes(d.look) ? d.look : D.display.look,
      invite: str(d.invite, 300, D.display.invite),
      rotation: rot(d.rotation),
      captions: d.captions ?? D.display.captions ? true : false,
      allowInterrupt: Boolean(d.allowInterrupt),
      startDistance: num(d.startDistance, 0.5, 5, D.display.startDistance),
      listenDistance: num(d.listenDistance, 0.5, 5, D.display.listenDistance),
      noise: NOISE.includes(d.noise) ? d.noise : D.display.noise,
      arabic: ARABIC.includes(d.arabic) ? d.arabic : D.display.arabic,
      cameraRotation: rot(d.cameraRotation),
      leaveSeconds: num(d.leaveSeconds, 3, 60, D.display.leaveSeconds),
      silentSeconds: num(d.silentSeconds, 20, 600, D.display.silentSeconds),
      maxMinutes: num(d.maxMinutes, 1, 60, D.display.maxMinutes),
      attractMediaId: media.some((m) => m.id === d.attractMediaId && m.kind === 'video') ? d.attractMediaId : '',
    },
  };
}

const spoken = (v) => Boolean(v && /^[a-z0-9-]+\.(mp3|m4a|wav)$/.test(v.file) && str(v.say, 1000));

function cleanAnswers(input, media) {
  const a = input ?? {}, list = (v) => (Array.isArray(v) ? v : []);
  const categories = list(a.categories).filter((c) => c && /^[a-z0-9-]{1,40}$/.test(c.id)).slice(0, 50)
    .map((c) => ({ id: c.id, title: str(c.title, 80) || c.id, on: c.on !== false }));
  const texts = (v, most) => list(v).map((q) => str(q, 200)).filter(Boolean).slice(0, most);
  const items = list(a.items)
    .filter((i) => i && /^[a-z0-9-]{1,40}$/.test(i.id) && spoken(i))
    .slice(0, 500)
    .map((i) => ({
      id: i.id,
      file: i.file,
      say: str(i.say, 1000),
      ...(spoken(i.standard) && { standard: { file: i.standard.file, say: str(i.standard.say, 1000) } }), // the same answer in standard Arabic
      ...(spoken(i.english) && { english: { file: i.english.file, say: str(i.english.say, 1000), q: texts(i.english.q, 60) } }), // for guests who ask in English
      category: categories.some((c) => c.id === i.category) ? i.category : '',
      media: media.some((m) => m.id === i.media) ? i.media : '',
      q: texts(i.q, 60),
    }));
  const known = (v) => list(v).filter((id) => items.some((i) => i.id === id));
  const welcome = known(a.welcome), sorry = known(a.sorry);
  return { on: Boolean(a.on && welcome.length && sorry.length), categories, items, offTopic: texts(a.offTopic, 800), offTopicEnglish: texts(a.offTopicEnglish, 800), welcome, sorry };
}

/** `seed` is a folder with a config.json and media, or encrypted content*.pack files, copied in while the data folder is still empty. */
export function openStore(dir, seed, key) {
  const file = path.join(dir, 'config.json');
  const mediaDir = path.join(dir, 'media');
  fs.mkdirSync(mediaDir, { recursive: true });
  if (seed && !fs.existsSync(file)) {
    const packed = path.join(seed, 'content.pack');
    if (fs.existsSync(path.join(seed, 'config.json'))) fs.cpSync(seed, dir, { recursive: true });
    else if (fs.existsSync(packed) && key) {
      // A wrong key must not keep the server, and with it the admin page, from starting.
      try { for (const part of partsIn(seed)) unpack(part, key, dir); } catch (e) { console.error('[content] content.pack could not be opened:', e.message); }
    } else if (fs.existsSync(packed)) console.error('[content] CONTENT_KEY is not set, so content.pack stays closed');
  }
  let config = cleanConfig(fs.existsSync(file) ? JSON.parse(fs.readFileSync(file, 'utf8')) : DEFAULTS);
  return {
    mediaDir,
    get: () => config,
    /** Free hosting forgets changes when it restarts. The tube remembers the switches and gives them back here. */
    restore({ rev, display, categories }) {
      if (!(Number(rev) > config.rev)) return config;
      const on = new Map((Array.isArray(categories) ? categories : []).map((c) => [c?.id, c?.on !== false]));
      const answers = { ...config.answers, categories: config.answers.categories.map((c) => ({ ...c, on: on.get(c.id) ?? c.on })) };
      config = { ...config, rev: Number(rev) - 1 };
      return this.save({ ...config, answers, display: { ...config.display, ...display } });
    },
    save(next) {
      config = { ...cleanConfig(next), rev: config.rev + 1 };
      // Write then rename, so a power cut cannot leave half a file.
      fs.writeFileSync(file + '.tmp', JSON.stringify(config, null, 2));
      fs.renameSync(file + '.tmp', file);
      return config;
    },
  };
}
