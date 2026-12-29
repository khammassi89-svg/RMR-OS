import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { pipeline } from 'node:stream/promises';
import { fileURLToPath } from 'node:url';
import express from 'express';
import { WebSocketServer } from 'ws';
import { openStore, AVATARS, VOICES } from './lib/config.js';
import { bridge } from './lib/live.js';
import { rehearse, readBrochure } from './lib/gemini.js';

const root = path.dirname(fileURLToPath(import.meta.url));
const TYPES = { mp4: 'video', webm: 'video', jpg: 'image', jpeg: 'image', png: 'image', webp: 'image' };
const MAX_UPLOAD = 1024 ** 3; // 1 GB

const same = (a, b) => {
  const h = (s) => crypto.createHash('sha256').update(String(s)).digest();
  return crypto.timingSafeEqual(h(a), h(b));
};

export function createServer(env = process.env) {
  if (!env.DISPLAY_KEY) throw new Error('DISPLAY_KEY is not set. Copy .env.example to .env and fill it in.');
  // The two secrets only the owner knows may follow later: until then the admin page stays shut and the host cannot talk.
  for (const k of ['GEMINI_API_KEY', 'ADMIN_PASSWORD']) if (!env[k]) console.warn(`${k} is not set yet.`);
  const store = openStore(path.resolve(root, env.DATA_DIR || 'data'), env.CONTENT_DIR || path.join(root, 'content'), env.CONTENT_KEY);
  const apiKey = env.GEMINI_API_KEY || '';
  const textModel = env.TEXT_MODEL || 'gemini-3.8-flash';
  const liveModel = env.LIVE_MODEL || 'gemini-4-live';
  const app = express();
  app.disable('x-powered-by');

  const lib = (p) => express.static(path.join(root, 'node_modules', p), { maxAge: '1d' });
  app.use('/lib/headaudio', lib('@met4citizen/headaudio/dist'));
  app.use('/lib/ort', lib('onnxruntime-web/dist'));
  app.use('/lib/face', lib('@mediapipe/face_detection'));
  app.use('/avatars', express.static(path.join(root, 'public/avatars'), { maxAge: '1d' }));
  app.use('/media', express.static(store.mediaDir, { maxAge: '7d' }));
  app.use('/display', express.static(path.join(root, 'public/display')));
  app.get('/', (_q, r) => r.redirect('/admin/'));
  app.get('/healthz', (_q, r) => r.send('ok'));

  app.get('/api/display', (req, res) => {
    if (!same(req.query.key ?? '', env.DISPLAY_KEY)) return res.status(401).json({ error: 'Wrong display key' });
    const { knowledge, ...rest } = store.get(); // the tube does not need the knowledge text
    res.set('cache-control', 'no-store').json({ ...rest, version: env.RENDER_GIT_COMMIT ?? '' }); // a new version makes the tube load the page again
  });

  app.post('/api/display/restore', express.json({ limit: '32kb' }), (req, res) => {
    if (!same(req.query.key ?? '', env.DISPLAY_KEY)) return res.status(401).json({ error: 'Wrong display key' });
    res.json({ rev: store.restore(req.body ?? {}).rev });
  });

  // How the tube is doing: kept in memory only, and without what guests say.
  let tube = null;
  app.route('/api/display/status').all((req, res, next) => (same(req.query.key ?? '', env.DISPLAY_KEY) ? next() : res.status(401).json({ error: 'Wrong display key' })))
    .get((_q, res) => res.set('cache-control', 'no-store').json(tube))
    .post(express.json({ limit: '4kb' }), (req, res) => {
      const b = req.body ?? {}, short = (v) => String(v ?? '').slice(0, 200);
      tube = { at: Date.now(), english: b.english === true, trouble: short(b.trouble), language: short(b.language), answer: short(b.answer), ms: Number(b.ms) || 0, problem: short(b.problem) };
      res.json({ ok: true });
    });

  const admin = express.Router();
  admin.use((req, res, next) => {
    if (!env.ADMIN_PASSWORD) return res.status(503).send('Set ADMIN_PASSWORD in the settings of your hosting service first.');
    const [, b64 = ''] = (req.headers.authorization ?? '').split(' ');
    const pass = Buffer.from(b64, 'base64').toString().split(':').slice(1).join(':');
    if (same(pass, env.ADMIN_PASSWORD)) return next();
    res.set('www-authenticate', 'Basic realm="Holotube admin", charset="UTF-8"').status(401).send('Password needed');
  });
  // Browsers resend the admin password by themselves, so refuse requests started by other sites.
  admin.use((req, res, next) => {
    const from = req.headers['sec-fetch-site'];
    if (req.method !== 'GET' && from && from !== 'same-origin') return res.status(403).json({ error: 'Cross-site request refused' });
    next();
  });
  admin.use('/admin', express.static(path.join(root, 'public/admin')));

  admin.get('/api/admin/config', (_q, res) =>
    res.json({ config: store.get(), voices: VOICES, avatars: AVATARS, temporary: env.TEMPORARY_STORAGE === '1', noKey: !apiKey, displayPath: `/display/?key=${encodeURIComponent(env.DISPLAY_KEY)}` }));

  admin.get('/api/admin/tube', (_q, res) => res.set('cache-control', 'no-store').json(tube));
  admin.get('/api/admin/config.json', (_q, res) => res.attachment('config.json').send(JSON.stringify(store.get(), null, 2)));

  admin.put('/api/admin/config', express.json({ limit: '2mb' }), (req, res) => {
    if (req.body?.rev && req.body.rev !== store.get().rev) {
      return res.status(409).json({ error: 'Someone saved changes on another screen. Copy what you just typed, then reload this page.' });
    }
    res.json({ config: store.save(req.body) });
  });

  admin.put('/api/admin/media/:name', async (req, res) => {
    const ext = path.extname(req.params.name).slice(1).toLowerCase();
    if (!TYPES[ext]) return res.status(400).json({ error: 'Use MP4 or WebM video, or JPG, PNG or WebP pictures' });
    const base = path.basename(req.params.name, path.extname(req.params.name)).toLowerCase()
      .replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 30) || TYPES[ext];
    const id = `${base}-${crypto.randomBytes(3).toString('hex')}`;
    const file = path.join(store.mediaDir, `${id}.${ext}`);
    let size = 0;
    try {
      await pipeline(req, async function* (src) {
        for await (const chunk of src) {
          if ((size += chunk.length) > MAX_UPLOAD) throw new Error('File is larger than 1 GB');
          yield chunk;
        }
      }, fs.createWriteStream(file));
      res.json({ id, file: `${id}.${ext}`, kind: TYPES[ext] });
    } catch (e) {
      fs.rmSync(file, { force: true });
      if (!res.destroyed) res.status(400).json({ error: e.message });
    }
  });

  const wrap = (fn) => (req, res) => fn(req, res).catch((e) => res.status(502).json({ error: e.message }));

  admin.post('/api/admin/rehearse', express.json({ limit: '1mb' }), wrap(async (req, res) => {
    if (store.get().answers.on) return res.status(409).json({ error: 'Rehearsing uses Google. It is off while the host answers from recordings only.' });
    const history = (Array.isArray(req.body?.history) ? req.body.history : []).slice(-20)
      .map((h) => ({ role: h.role, text: String(h.text ?? '').slice(0, 2000) })).filter((h) => h.text);
    if (!history.length) return res.status(400).json({ error: 'Type a question first' });
    res.json(await rehearse({ apiKey, model: textModel, config: store.get(), history }));
  }));

  admin.post('/api/admin/brochure', express.raw({ type: ['application/pdf', 'image/*'], limit: '18mb' }), wrap(async (req, res) => {
    if (!Buffer.isBuffer(req.body)) return res.status(400).json({ error: 'Choose a PDF or a picture' });
    res.json({ text: await readBrochure({ apiKey, model: textModel, mimeType: req.headers['content-type'], data: req.body }) });
  }));

  app.use(admin);
  app.use((err, _q, res, _n) => res.status(err.status || 500).json({ error: err.type === 'entity.too.large' ? 'File is too large (18 MB maximum)' : 'Something went wrong' }));

  const server = http.createServer({ requestTimeout: 3_600_000 }, app); // a large video may take a while to upload
  const wss = new WebSocketServer({ noServer: true, maxPayload: 256 * 1024 });
  const maxSessions = Number(env.MAX_TUBES || 3);

  server.on('upgrade', (req, socket, head) => {
    socket.on('error', () => socket.destroy()); // a dropped connection must not stop the server
    const refuse = (line) => socket.end(`HTTP/1.1 ${line}\r\nConnection: close\r\n\r\n`);
    if (!URL.canParse(req.url, 'http://x')) return refuse('400 Bad Request');
    const url = new URL(req.url, 'http://x');
    if (url.pathname !== '/live') return refuse('404 Not Found');
    if (!same(url.searchParams.get('key') ?? '', env.DISPLAY_KEY)) return refuse('401 Unauthorized');
    if (store.get().answers.on) return refuse('403 Forbidden'); // recorded answers must never cost anything
    if (wss.clients.size >= maxSessions) return refuse('503 Busy');
    const rate = Number(url.searchParams.get('rate'));
    wss.handleUpgrade(req, socket, head, (tube) => {
      tube.alive = true;
      tube.on('pong', () => (tube.alive = true));
      bridge(tube, {
        config: store.get(), apiKey, model: liveModel, url: env.GEMINI_LIVE_URL || undefined,
        sampleRate: rate >= 8000 && rate <= 48000 ? rate : 24000,
      });
    });
  });
  // Drop tubes that lost Wi-Fi, so an abandoned conversation does not keep costing money.
  const beat = setInterval(() => wss.clients.forEach((t) => {
    if (!t.alive) return t.terminate();
    t.alive = false;
    t.ping();
  }), 15_000);
  server.on('close', () => clearInterval(beat));
  return server;
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  try { process.loadEnvFile(path.join(root, '.env')); } catch { /* settings come from the environment */ }
  try {
    const port = Number(process.env.PORT || 8080);
    createServer().listen(port, () => console.log(`Admin page: http://localhost:${port}/admin/`));
  } catch (e) {
    console.error(e.message);
    process.exit(1);
  }
}
