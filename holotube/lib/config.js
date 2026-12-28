import fs from 'node:fs';
import path from 'node:path';

export const VOICES = ['Aoede', 'Charon', 'Fenrir', 'Kore', 'Leda', 'Orus', 'Puck', 'Zephyr'];

// The avatars that come with the app. Choosing one in the admin page also sets its name, voice and manner.
export const AVATARS = [
  { id: 'qatari', label: 'Qatari man, white thobe', body: 'M', name: 'Hamad', voice: 'Charon' },
  { id: 'qatari-sand', label: 'Qatari man, sand thobe', body: 'M', name: 'Hamad', voice: 'Charon' },
  { id: 'businessman', label: 'Businessman', body: 'M', name: 'Adam', voice: 'Orus' },
  { id: 'businesswoman', label: 'Businesswoman, navy suit', body: 'F', name: 'Maya', voice: 'Kore' },
  { id: 'businesswoman-white', label: 'Businesswoman, white suit', body: 'F', name: 'Maya', voice: 'Kore' },
].map((a) => ({
  ...a,
  url: `/avatars/${a.id}.glb`,
  picture: `/avatars/${a.id}.webp`,
  manner: a.id.startsWith('qatari')
    ? 'You are a gracious Qatari host. Greet guests with "As-salamu alaykum" and a short welcome. When you speak Arabic, use polite Gulf Arabic as spoken in Qatar, clear enough for any Arabic speaker.'
    : '',
}));

export const DEFAULTS = {
  rev: 1,
  host: {
    name: AVATARS[0].name,
    voice: AVATARS[0].voice,
    avatarUrl: AVATARS[0].url,
    avatarBody: AVATARS[0].body,
    manner: AVATARS[0].manner,
    greeting: 'Welcome the guest to our stand and ask what they would like to know.',
    languages: 'Arabic, English',
  },
  company: '',
  knowledge: '',
  media: [],
  display: {
    background: '#ffffff',
    rotation: 0,
    captions: true,
    allowInterrupt: false,
    startDistance: 1.8,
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
const rot = (v) => ([0, 90, 180, 270].includes(Number(v)) ? Number(v) : 0);

/** Turn anything the admin page (or a hand-edited file) sends into a valid config. */
export function cleanConfig(input = {}) {
  let h = input.host ?? {};
  const d = input.display ?? {}, D = DEFAULTS;
  if (h.avatarUrl === '/avatars/host.glb') h = { ...h, avatarUrl: '/avatars/businesswoman.glb' }; // its name in the first version
  const avatarUrl = /^\/media\/[\w.-]+\.glb$/.test(h.avatarUrl) || AVATARS.some((a) => a.url === h.avatarUrl) ? h.avatarUrl : D.host.avatarUrl;
  const preset = AVATARS.find((a) => a.url === avatarUrl);
  const media = (Array.isArray(input.media) ? input.media : [])
    .filter((m) => m && /^[a-z0-9-]{1,40}$/.test(m.id) && /^[a-z0-9-]+\.[a-z0-9]+$/.test(m.file))
    .slice(0, 100)
    .map((m) => ({
      id: m.id,
      file: m.file,
      kind: m.kind === 'image' ? 'image' : 'video',
      title: str(m.title, 120) || m.id,
      when: str(m.when, 500),
    }));
  return {
    rev: num(input.rev, 1, 1e9, 1),
    host: {
      name: str(h.name, 40) || (preset ?? D.host).name,
      voice: str(h.voice, 60) || (preset ?? D.host).voice,
      avatarUrl,
      avatarBody: preset?.body ?? (h.avatarBody === 'M' ? 'M' : 'F'),
      manner: typeof h.manner === 'string' ? str(h.manner, 1000) : preset?.manner ?? '',
      greeting: str(h.greeting, 600) || D.host.greeting,
      languages: str(h.languages, 200) || D.host.languages,
    },
    company: str(input.company, 120),
    knowledge: str(input.knowledge, 200_000),
    media,
    display: {
      background: /^#[0-9a-f]{6}$/i.test(d.background) ? d.background : D.display.background,
      rotation: rot(d.rotation),
      captions: d.captions ?? D.display.captions ? true : false,
      allowInterrupt: Boolean(d.allowInterrupt),
      startDistance: num(d.startDistance, 0.5, 5, D.display.startDistance),
      cameraRotation: rot(d.cameraRotation),
      leaveSeconds: num(d.leaveSeconds, 3, 60, D.display.leaveSeconds),
      silentSeconds: num(d.silentSeconds, 20, 600, D.display.silentSeconds),
      maxMinutes: num(d.maxMinutes, 1, 60, D.display.maxMinutes),
      attractMediaId: media.some((m) => m.id === d.attractMediaId && m.kind === 'video') ? d.attractMediaId : '',
    },
  };
}

export function openStore(dir) {
  const file = path.join(dir, 'config.json');
  const mediaDir = path.join(dir, 'media');
  fs.mkdirSync(mediaDir, { recursive: true });
  let config = cleanConfig(fs.existsSync(file) ? JSON.parse(fs.readFileSync(file, 'utf8')) : DEFAULTS);
  return {
    mediaDir,
    get: () => config,
    save(next) {
      config = { ...cleanConfig(next), rev: config.rev + 1 };
      // Write then rename, so a power cut cannot leave half a file.
      fs.writeFileSync(file + '.tmp', JSON.stringify(config, null, 2));
      fs.renameSync(file + '.tmp', file);
      return config;
    },
  };
}
