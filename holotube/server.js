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
import { openDevices, Refused } from './lib/devices.js';
import { openLedger } from './lib/ledger.js';
import { cookies, limiter, openLogin, same } from './lib/login.js';

const root = path.dirname(fileURLToPath(import.meta.url));
const TYPES = { mp4: 'video', webm: 'video', jpg: 'image', jpeg: 'image', png: 'image', webp: 'image' };
const MAX_UPLOAD = 1024 ** 3; // 1 GB

// The first bytes of the files that may be uploaded. A name alone proves nothing.
const LOOKS_LIKE = {
  mp4: (b) => b.toString('latin1', 4, 8) === 'ftyp', webm: (b) => b.readUInt32BE(0) === 0x1a45dfa3,
  jpg: (b) => b.readUIntBE(0, 3) === 0xffd8ff, png: (b) => b.readUInt32BE(0) === 0x89504e47,
  webp: (b) => b.toString('latin1', 0, 4) === 'RIFF' && b.toString('latin1', 8, 12) === 'WEBP',
};
LOOKS_LIKE.jpeg = LOOKS_LIKE.jpg;

// Everything comes from this server, except the speech models, which the tube downloads from Hugging Face.
const RULES = [
  "default-src 'self'", "script-src 'self' 'wasm-unsafe-eval' 'unsafe-eval' blob:", "worker-src 'self' blob:", "style-src 'self' 'unsafe-inline'",
  "img-src 'self' blob: data:", "media-src 'self' blob:", "connect-src 'self' blob: data: https://huggingface.co https://*.huggingface.co https://*.hf.co",
  "object-src 'none'", "base-uri 'none'", "form-action 'self'", "frame-ancestors 'none'",
];
const ADMIN_RULES = RULES.map((r) => (r.startsWith('script-src') ? "script-src 'self'" : r.startsWith('connect-src') ? "connect-src 'self'" : r)).join('; ');

export function createServer(env = process.env, ledger = env.LEDGER_URL ? openLedger(env.LEDGER_URL) : null) {
  if (!env.DISPLAY_KEY) throw new Error('DISPLAY_KEY is not set. Copy .env.example to .env and fill it in.');
  // The two secrets only the owner knows may follow later: until then the admin page stays shut and the host cannot talk.
  for (const k of ['GEMINI_API_KEY', 'ADMIN_PASSWORD']) if (!env[k]) console.warn(`${k} is not set yet.`);
  const store = openStore(path.resolve(root, env.DATA_DIR || 'data'), env.CONTENT_DIR || path.join(root, 'content'), env.CONTENT_KEY);
  const apiKey = env.GEMINI_API_KEY || '';
  const textModel = env.TEXT_MODEL || 'gemini-3.8-flash';
  const liveModel = env.LIVE_MODEL || 'gemini-4-live';
  const app = express();
  app.disable('x-powered-by');

  // One secret signs licence keys, device passes and sessions. Changing it ends all of them.
  const secret = crypto.createHmac('sha256', env.LICENCE_SECRET || env.CONTENT_KEY || env.DISPLAY_KEY).update('licences').digest();
  const devices = openDevices(path.resolve(root, env.DATA_DIR || 'data'), secret, Date.now, ledger);
  const login = openLogin({ password: env.ADMIN_PASSWORD || crypto.randomUUID(), secret, twoStep: env.ADMIN_2FA === '1' });
  const online = env.RENDER === 'true'; // behind Render's proxy: always https, and the proxy names the visitor
  const visitor = (req) => (online && req.headers['cf-connecting-ip']) || req.socket.remoteAddress;
  const isAdmin = (req) => Boolean(env.ADMIN_PASSWORD) && login.inside(cookies(req).admin);
  const setCookie = (res, name, value, seconds) => res.append('set-cookie', `${name}=${value}; Path=/; HttpOnly; SameSite=Strict; Max-Age=${seconds}${online ? '; Secure' : ''}`);

  // The display page has one inline script, its import map.
  const map = fs.readFileSync(path.join(root, 'public/display/index.html'), 'utf8').match(/<script type="importmap">([^]*?)<\/script>/)[1];
  const displayRules = RULES.join('; ').replace("script-src 'self'", `script-src 'self' 'sha256-${crypto.createHash('sha256').update(map).digest('base64')}'`);

  app.use((req, res, next) => {
    res.set({
      'content-security-policy': req.path.startsWith('/admin') ? ADMIN_RULES : displayRules, 'x-content-type-options': 'nosniff', 'x-frame-options': 'DENY', 'referrer-policy': 'no-referrer',
      'permissions-policy': 'camera=(self), microphone=(self), geolocation=(), payment=(), usb=()', 'cross-origin-opener-policy': 'same-origin', 'cross-origin-resource-policy': 'same-origin',
      ...(online && { 'strict-transport-security': 'max-age=31536000; includeSubDomains' }),
    });
    next();
  });

  /** The device behind a request: its pass or the owner's display link, in a header or (older pages, sockets) in the address. Throws Refused. */
  const ownerPass = () => crypto.createHmac('sha256', secret).update(`media:${env.DISPLAY_KEY}`).digest('base64url');
  const deviceOf = (req, url = new URL(req.url, 'http://x')) => {
    const shown = (req.headers.authorization ?? '').replace(/^Bearer /, '') || url.searchParams.get('key') || '', how = { stopped: req.headers['x-stopped'] === '1' };
    if (shown.startsWith('t.')) return { ...devices.byPass(shown, how), cookie: shown };
    if (!same(shown, env.DISPLAY_KEY)) throw new Refused(401, 'wrong');
    const d = devices.byOwnerLink(req.headers['x-device'], how);
    return { ...d, cookie: `o.${d.id ?? ''}.${ownerPass()}` };
  };
  const guessing = limiter(30);
  const deviceOnly = async (req, res, next) => {
    const who = visitor(req);
    if (guessing.blocked(who)) return res.status(429).json({ error: 'Too many attempts', code: 'wait' });
    // After a restart, ask the ledger about this device. Without an answer it may run: its pass is signed, and an exhibition must go on.
    if (!devices.knows((req.headers.authorization ?? '').slice(7), req.headers['x-device'])) await devices.refresh();
    try { req.device = deviceOf(req); } catch (e) {
      if (!(e instanceof Refused)) throw e;
      if (e.code === 'wrong') guessing.fail(who);
      res.set('cache-control', 'no-store').status(e.status).json({ error: e.code === 'wrong' ? 'Wrong display key' : 'This device may not run', code: e.code });
    }
    next();
  };
  // Voices, films and pictures only for the admin and for devices that may run.
  const mayWatch = (req) => {
    const { tube = '' } = cookies(req);
    if (isAdmin(req)) return true;
    try {
      if (tube.startsWith('t.')) return Boolean(devices.byPass(tube));
      const [o, id, mac = ''] = tube.split('.');
      return o === 'o' && same(mac, ownerPass()) && Boolean(devices.byOwnerLink(id));
    } catch { return false; }
  };

  const lib = (p) => express.static(path.join(root, 'node_modules', p), { maxAge: '1d' });
  app.use('/lib/headaudio', lib('@met4citizen/headaudio/dist'));
  app.use('/lib/ort', lib('onnxruntime-web/dist'));
  app.use('/lib/face', lib('@mediapipe/face_detection'));
  app.use('/avatars', express.static(path.join(root, 'public/avatars'), { maxAge: '1d' }));
  app.use('/media', (req, res, next) => (mayWatch(req) ? next() : res.status(403).json({ error: 'Not for you' })),
    express.static(store.mediaDir, { setHeaders: (res) => res.set('cache-control', 'private, max-age=604800') }));
  app.use('/display', express.static(path.join(root, 'public/display')));
  app.get('/', (_q, r) => r.redirect('/admin/'));
  app.get('/healthz', (_q, r) => r.send('ok'));

  // Only settings this server wrote itself come back from a device. Otherwise any device could change them for all.
  const seal = ({ rev, display, categories }) => crypto.createHmac('sha256', secret).update(JSON.stringify(['settings', rev, display, categories])).digest('base64url');

  app.get('/api/display', deviceOnly, (req, res) => {
    const { knowledge, ...rest } = store.get(), { id, pass, until, cookie } = req.device; // the tube does not need the knowledge text
    if (id) devices.seen(id);
    setCookie(res, 'tube', pass ?? cookie, 400 * 86_400);
    const categories = rest.answers.categories.map(({ id, on }) => ({ id, on }));
    res.set('cache-control', 'no-store').json({
      ...rest, version: env.RENDER_GIT_COMMIT ?? '', // a new version makes the tube load the page again
      licence: { until, ...(pass && { pass }) }, seal: seal({ rev: rest.rev, display: rest.display, categories }),
    });
  });

  app.post('/api/display/restore', deviceOnly, express.json({ limit: '32kb' }), (req, res) => {
    const b = req.body ?? {}, owner = !req.device.device?.key;
    if (!(b.seal ? same(b.seal, seal(b)) : owner)) return res.status(403).json({ error: 'These settings are not from this server' });
    res.json({ rev: store.restore(b).rev });
  });

  // How a device is doing, without what guests say.
  app.post('/api/display/status', deviceOnly, express.json({ limit: '4kb' }), (req, res) => {
    const b = req.body ?? {}, short = (v) => String(v ?? '').slice(0, 200);
    if (req.device.id) devices.seen(req.device.id, { english: b.english === true, trouble: short(b.trouble), language: short(b.language), answer: short(b.answer), ms: Number(b.ms) || 0, problem: short(b.problem) });
    res.json({ ok: true });
  });

  // Whom to ask for a key. It is shown on the key screen, so it is public.
  app.get('/api/contact', (_q, res) => res.json({ email: env.CONTACT_EMAIL ?? '' }));

  const activating = limiter(10);
  app.post('/api/activate', express.json({ limit: '4kb' }), async (req, res) => {
    const who = visitor(req);
    if (activating.blocked(who)) return res.status(429).json({ error: 'Too many attempts', code: 'wait' });
    if (!await devices.refresh()) return res.status(503).json({ error: 'Try again in a minute', code: 'later' });
    try { res.set('cache-control', 'no-store').json({ pass: devices.activate(req.body ?? {}) }); } catch (e) {
      if (!(e instanceof Refused)) throw e;
      activating.fail(who);
      res.status(e.status).json({ error: 'This key does not work here', code: e.code });
    }
  });

  const admin = express.Router();
  admin.use((req, res, next) => (env.ADMIN_PASSWORD ? next() : res.status(503).send('Set ADMIN_PASSWORD in the settings of your hosting service first.')));
  // Browsers resend the session by themselves, so refuse requests started by other sites.
  admin.use((req, res, next) => {
    const from = req.headers['sec-fetch-site'];
    if (req.method !== 'GET' && from && from !== 'same-origin') return res.status(403).json({ error: 'Cross-site request refused' });
    next();
  });
  // The sign-in page itself is open; it holds nothing.
  for (const f of ['login.html', 'login.js', 'admin.css']) admin.get(`/admin/${f}`, (_q, res) => res.sendFile(path.join(root, 'public/admin', f)));
  admin.get('/api/admin/login', (_q, res) => res.json({ twoStep: login.twoStep }));
  admin.post('/api/admin/login', express.json({ limit: '4kb' }), (req, res) => {
    const r = login.enter(visitor(req), req.body ?? {});
    if (r.error) return res.status(r.status).json({ error: r.error });
    setCookie(res, 'admin', r.session, r.seconds);
    res.json({ ok: true });
  });
  admin.use((req, res, next) => {
    if (isAdmin(req)) return res.set('cache-control', 'no-store') && next();
    if (req.path.startsWith('/api/')) return res.status(401).json({ error: 'Sign in again. (سجّل الدخول من جديد)' });
    if (req.path.startsWith('/admin')) return res.redirect('/admin/login.html');
    res.status(404).json({ error: 'Not found' });
  });
  admin.post('/api/admin/logout', (_q, res) => { setCookie(res, 'admin', '', 0); res.json({ ok: true }); });

  const list = (v) => (Array.isArray(v) ? v : []).filter((x) => typeof x === 'string').slice(0, 500);
  admin.use(['/api/admin/devices', '/api/admin/keys'], async (_q, res, next) => (await devices.refresh() ? next() : res.status(503).json({ error: 'The device list is not reachable. Try again in a minute. (حاول بعد دقيقة)' })));
  admin.get('/api/admin/devices', (_q, res) => res.json({ ...devices.list(), temporary: env.TEMPORARY_STORAGE === '1' && !ledger, twoStep: login.twoStep, phoneKey: login.twoStep ? undefined : login.phoneKey() }));
  admin.post('/api/admin/devices', express.json({ limit: '64kb' }), (req, res) => { devices.changeDevices(list(req.body?.ids), req.body ?? {}); res.json(devices.list()); });
  admin.post('/api/admin/keys', express.json({ limit: '4kb' }), (req, res) => res.json(devices.createKey(req.body ?? {})));
  admin.post('/api/admin/keys/:id', express.json({ limit: '4kb' }), (req, res) => { devices.changeKey(req.params.id, req.body?.action); res.json(devices.list()); });
  admin.post('/api/admin/try-code', express.json({ limit: '4kb' }), (req, res) => res.json({ fits: login.codeFits(req.body?.code, false) }));
  admin.use('/admin', express.static(path.join(root, 'public/admin')));

  admin.get('/api/admin/config', (_q, res) =>
    res.json({ config: store.get(), voices: VOICES, avatars: AVATARS, temporary: env.TEMPORARY_STORAGE === '1', noKey: !apiKey, displayPath: `/display/?key=${encodeURIComponent(env.DISPLAY_KEY)}` }));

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
        let head = Buffer.alloc(0);
        for await (const chunk of src) {
          if (head.length < 12) {
            head = Buffer.concat([head, chunk.subarray(0, 12)]);
            if (head.length >= 12 && !LOOKS_LIKE[ext](head)) throw new Error('This file is not what its name says');
          }
          if ((size += chunk.length) > MAX_UPLOAD) throw new Error('File is larger than 1 GB');
          yield chunk;
        }
        if (head.length < 12) throw new Error('This file is empty');
      }, fs.createWriteStream(file));
      res.json({ id, file: `${id}.${ext}`, kind: TYPES[ext] });
    } catch (e) {
      fs.rmSync(file, { force: true });
      if (!res.destroyed) res.status(400).json({ error: /^(File|This file)/.test(e.message) ? e.message : 'Upload failed' });
    }
  });

  // Both of these cost money at Google, so there is a limit for each day.
  const paid = limiter(Number(env.AI_CALLS_PER_DAY || 100), 86_400_000);
  const wrap = (fn) => (req, res) => {
    if (paid.blocked('day')) return res.status(429).json({ error: 'The daily limit for Google is reached' });
    paid.fail('day');
    return fn(req, res).catch((e) => { console.error('[google]', e.message); res.status(502).json({ error: 'Google did not answer. The reason is in the server log.' }); });
  };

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
    try { deviceOf(req, url); } catch { return refuse('401 Unauthorized'); }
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
  server.on('close', () => { clearInterval(beat); ledger?.close?.(); });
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
