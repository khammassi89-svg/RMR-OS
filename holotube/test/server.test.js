import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import net from 'node:net';
import os from 'node:os';
import path from 'node:path';
import { once } from 'node:events';
import WebSocket from 'ws';
import { createServer } from '../server.js';
import { AVATARS, cleanConfig, openStore } from '../lib/config.js';
import { pack } from '../lib/pack.js';
import { mockLive } from './mock-live.js';
import { facesUs } from '../public/display/presence.js';
import { buildMatcher, choose } from '../public/display/match.js';
import { features, resampler } from '../public/display/ears/sound.js';
import { pieces } from '../public/display/ears/english.js';
import { languages } from '../public/display/ears/language.js';

const auth = { authorization: 'Basic ' + Buffer.from('admin:pw').toString('base64') };

async function start(t, mockOptions) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'holo-'));
  const seen = [], tubes = [];
  const mock = mockLive({ onMessage: (m, ws, req) => seen.push({ m, ws, req }), ...mockOptions });
  const server = createServer({ GEMINI_API_KEY: 'secret-key', ADMIN_PASSWORD: 'pw', DISPLAY_KEY: 'dk', DATA_DIR: dir, GEMINI_LIVE_URL: mock.url });
  server.listen(0);
  await once(server, 'listening');
  const base = `http://127.0.0.1:${server.address().port}`;
  t.after(() => { tubes.forEach((w) => w.terminate()); mock.close(); server.closeAllConnections(); server.close(); fs.rmSync(dir, { recursive: true }); });
  const put = (config) => fetch(`${base}/api/admin/config`, { method: 'PUT', headers: { ...auth, 'content-type': 'application/json' }, body: JSON.stringify(config) });
  const tube = async () => {
    const ws = new WebSocket(`${base.replace('http', 'ws')}/live?key=dk&rate=24000`);
    tubes.push(ws);
    const got = [];
    ws.on('message', (d, bin) => got.push(bin ? d : JSON.parse(d)));
    await once(ws, 'open');
    return { ws, got };
  };
  return { base, put, tube, seen, dir };
}
async function until(fn, ms = 5000) {
  for (const end = Date.now() + ms; Date.now() < end; await new Promise((r) => setTimeout(r, 10))) { const v = fn(); if (v) return v; }
  throw new Error('Timed out waiting for: ' + fn);
}
const media = [{ id: 'demo-1', file: 'demo-1.mp4', kind: 'video', title: 'Demo', when: 'asked for a demo' }];

test('admin and tube need their own secrets, and the knowledge stays on the server', async (t) => {
  const { base, put } = await start(t);
  assert.equal((await fetch(`${base}/admin/`)).status, 401);
  assert.equal((await fetch(`${base}/api/admin/config`)).status, 401);
  assert.equal((await fetch(`${base}/api/display?key=no`)).status, 401);
  assert.equal((await fetch(`${base}/api/admin/config`, { method: 'PUT', headers: { ...auth, 'sec-fetch-site': 'cross-site' } })).status, 403);
  await put({ knowledge: 'internal price notes', media });
  const text = await (await fetch(`${base}/api/display?key=dk`)).text();
  assert.ok(!text.includes('internal price notes') && !text.includes('secret-key'));
  const ws = new WebSocket(`${base.replace('http', 'ws')}/live?key=no`);
  const [err] = await once(ws, 'error');
  assert.match(err.message, /401/);
});

test('greets the guest, passes voice through, and sends what the admin wrote', async (t) => {
  const { put, tube, seen } = await start(t);
  await put({ company: 'Acme', knowledge: 'The X1 weighs 4 kg.', media, host: { greeting: 'Say hi.' } });
  const { got, ws } = await tube();
  await until(() => got.some((m) => m.type === 'turnEnd'));
  const { setup } = seen[0].m;
  assert.equal(seen[0].req.headers['x-goog-api-key'], 'secret-key');
  assert.match(setup.systemInstruction.parts[0].text, /Acme[\s\S]*The X1 weighs 4 kg/);
  assert.match(setup.systemInstruction.parts[0].text, /only source[\s\S]*not for open conversation/);
  assert.deepEqual(setup.tools[0].functionDeclarations[0].parameters.properties.id.enum, ['demo-1']);
  assert.match(seen[1].m.realtimeInput.text, /Say hi/);
  assert.equal(Buffer.concat(got.filter(Buffer.isBuffer)).length, 48000);
  ws.send(Buffer.from([1, 0, 2, 0]));
  const audio = await until(() => seen.find((s) => s.m.realtimeInput?.audio));
  assert.deepEqual(audio.m.realtimeInput.audio, { data: 'AQACAA==', mimeType: 'audio/pcm;rate=24000' });
});

test('shows a known video, refuses an unknown one, and follows up when it ends', async (t) => {
  let n = 0;
  const { put, tube, seen } = await start(t, { reply: (_t, ws) => ws.speak('Look at this.', { name: 'show_media', args: { id: n++ ? 'made-up' : 'demo-1' } }) });
  await put({ media });
  const { got, ws } = await tube();
  await until(() => got.some((m) => m.type === 'showMedia' && m.id === 'demo-1'));
  const answers = () => seen.filter((s) => s.m.toolResponse).map((s) => s.m.toolResponse.functionResponses[0]);
  await until(() => answers().length === 1);
  assert.equal(answers()[0].id, 'c1');
  assert.equal(answers()[0].scheduling, 'SILENT');
  ws.send(JSON.stringify({ type: 'mediaEnded' }));
  await until(() => answers().length === 2);
  assert.match(answers()[1].response.result, /unknown/);
  assert.equal(got.filter((m) => m.type === 'showMedia').length, 1);
});

test('picks the same conversation up again when Google drops the connection', async (t) => {
  const { tube, seen } = await start(t);
  const { got, ws } = await tube();
  await until(() => got.some((m) => m.type === 'turnEnd'));
  seen[0].ws.close(1011, 'limit');
  const second = await until(() => seen.filter((s) => s.m.setup)[1]);
  assert.equal(second.m.setup.sessionResumption.handle, 'h1');
  await until(() => got.filter((m) => m.type === 'ready').length === 2);
  assert.equal(seen.filter((s) => s.m.realtimeInput?.text).length, 1, 'does not greet twice');
  assert.equal(ws.readyState, WebSocket.OPEN);
});

test('closes the paid connection as soon as the guest leaves', async (t) => {
  const { tube, seen } = await start(t);
  const { ws } = await tube();
  await until(() => seen.length);
  ws.close();
  await until(() => seen[0].ws.readyState === WebSocket.CLOSED);
});

test('stores uploads under safe names and refuses other files', async (t) => {
  const { base, dir } = await start(t);
  const up = (name) => fetch(`${base}/api/admin/media/${encodeURIComponent(name)}`, { method: 'PUT', headers: auth, body: 'data' });
  const ok = await (await up('../../My Film.MP4')).json();
  assert.match(ok.file, /^my-film-[0-9a-f]{6}\.mp4$/);
  assert.equal(fs.readFileSync(path.join(dir, 'media', ok.file), 'utf8'), 'data');
  assert.equal((await up('page.html')).status, 400);
  assert.equal((await up('x.svg')).status, 400);
});

test('bad settings fall back to working ones', () => {
  const c = cleanConfig({ host: { avatar: '../x' }, display: { startDistance: 'abc', rotation: 45, attractMediaId: 'gone' }, media: [{ id: '../x', file: '../x' }] });
  assert.equal(c.host.avatar, 'qatari');
  assert.equal(c.host.name, 'Hamad');
  assert.equal(c.display.startDistance, 1.5);
  assert.equal(c.display.rotation, 0);
  assert.equal(c.display.attractMediaId, '');
  assert.deepEqual(c.media, []);
});

test('every avatar on offer has its files, and every clip starts at rest', async (t) => {
  const { base } = await start(t);
  for (const a of AVATARS) {
    const data = await (await fetch(`${base}/avatars/${a.id}/host.json`)).json();
    assert.ok(data.clips.idle && data.clips.greet && Object.keys(data.clips).some((n) => n.startsWith('talk')));
    for (const f of ['picture.webp', 'mouths.webp', ...Object.keys(data.clips).map((n) => `${n}.mp4`)]) {
      assert.equal((await fetch(`${base}/avatars/${a.id}/${f}`, { method: 'HEAD' })).status, 200, f);
    }
  }
});

test('strange or broken connections cannot stop the server', async (t) => {
  const { base } = await start(t);
  const port = Number(new URL(base).port);
  for (const path of ['//', '/live?key=no', '/nothing']) {
    const s = net.connect(port, '127.0.0.1');
    s.on('error', () => {});
    await once(s, 'connect');
    s.write(`GET ${path} HTTP/1.1\r\nHost: x\r\nConnection: Upgrade\r\nUpgrade: websocket\r\n\r\n`);
    s.resetAndDestroy();
  }
  const s = net.connect(port, '127.0.0.1');
  s.write('GET // HTTP/1.1\r\nHost: x\r\nConnection: Upgrade\r\nUpgrade: websocket\r\n\r\n');
  assert.match(String((await once(s, 'data'))[0]), /^HTTP\/1.1 400/);
  s.destroy();
  assert.equal((await fetch(`${base}/healthz`)).status, 200);
});

test('an old admin tab cannot overwrite newer changes', async (t) => {
  const { base, put } = await start(t);
  const { config } = await (await fetch(`${base}/api/admin/config`, { headers: auth })).json();
  assert.equal((await put({ ...config, knowledge: 'new' })).status, 200);
  assert.equal((await put({ ...config, company: 'Acme' })).status, 409);
  assert.equal((await (await fetch(`${base}/api/admin/config`, { headers: auth })).json()).config.knowledge, 'new');
});

test('starts without the owner\'s secrets, and stays shut until they are set', async (t) => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'holo-'));
  const server = createServer({ DISPLAY_KEY: 'dk', DATA_DIR: dir });
  server.listen(0);
  await once(server, 'listening');
  t.after(() => { server.close(); fs.rmSync(dir, { recursive: true }); });
  const base = `http://127.0.0.1:${server.address().port}`;
  assert.equal((await fetch(`${base}/healthz`)).status, 200);
  const empty = { headers: { authorization: 'Basic ' + Buffer.from('admin:').toString('base64') } };
  for (const p of ['/admin/', '/api/admin/config', '/api/admin/config.json']) assert.equal((await fetch(base + p, empty)).status, 503, p);
});

test('content shipped with the app fills an empty data folder, and never replaces saved settings', (t) => {
  const seed = fs.mkdtempSync(path.join(os.tmpdir(), 'seed-')), dir = fs.mkdtempSync(path.join(os.tmpdir(), 'holo-'));
  t.after(() => [seed, dir].forEach((d) => fs.rmSync(d, { recursive: true })));
  fs.mkdirSync(path.join(seed, 'media'));
  fs.writeFileSync(path.join(seed, 'media', 'demo-1.mp4'), 'x');
  fs.writeFileSync(path.join(seed, 'config.json'), JSON.stringify({ company: 'Shipped', media }));
  const store = openStore(dir, seed);
  assert.equal(store.get().company, 'Shipped');
  assert.ok(fs.existsSync(path.join(store.mediaDir, 'demo-1.mp4')));
  store.save({ ...store.get(), company: 'Edited' });
  assert.equal(openStore(dir, seed).get().company, 'Edited');
});

test('encrypted content opens with its key only, and a wrong key does not stop the start', (t) => {
  const [seed, src, a, b, c] = Array.from({ length: 5 }, () => fs.mkdtempSync(path.join(os.tmpdir(), 'pack-')));
  t.after(() => [seed, src, a, b, c].forEach((d) => fs.rmSync(d, { recursive: true })));
  fs.mkdirSync(path.join(src, 'media'));
  fs.writeFileSync(path.join(src, 'media', 'demo-1.mp4'), 'x');
  fs.writeFileSync(path.join(src, 'media', 'demo-2.mp4'), 'y');
  fs.writeFileSync(path.join(src, 'config.json'), JSON.stringify({ company: 'Secret Co', media: [...media, { ...media[0], id: 'demo-2', file: 'demo-2.mp4' }] }));
  const key = 'ab'.repeat(32), parts = [...pack(src, key, 1)];
  assert.deepEqual(parts.map(([name]) => name), ['content.pack', 'content-2.pack']);
  for (const [name, body] of parts) {
    assert.ok(!body.includes('Secret Co'));
    fs.writeFileSync(path.join(seed, name), body);
  }
  const store = openStore(a, seed, key);
  assert.equal(store.get().company, 'Secret Co');
  assert.equal(fs.readFileSync(path.join(store.mediaDir, 'demo-1.mp4'), 'utf8'), 'x');
  assert.equal(fs.readFileSync(path.join(store.mediaDir, 'demo-2.mp4'), 'utf8'), 'y');
  assert.equal(openStore(b, seed, 'cd'.repeat(32)).get().company, '');
  assert.equal(openStore(c, seed).get().company, '');
});

const recorded = {
  on: true, welcome: ['hi'], sorry: ['sorry', 'gone'], offTopic: ['شنو أخبار الطقس'],
  items: [
    { id: 'hi', file: 'voice-hi.mp3', say: 'حياك الله', q: [] },
    { id: 'sorry', file: 'voice-sorry.mp3', say: 'اعذرني', q: [] },
    { id: 'price', file: 'voice-price.mp3', say: 'السعر', media: 'demo-1', q: ['كم سعر الزهرة'] },
    { id: 'bad', file: '../x.mp3', say: 'x', q: [] },
  ],
};

test('with recorded answers on, nothing can reach the paid service', async (t) => {
  const { base, put, seen } = await start(t);
  await put({ media, answers: recorded });
  const ws = new WebSocket(`${base.replace('http', 'ws')}/live?key=dk`);
  const [err] = await once(ws, 'error');
  assert.match(err.message, /403/);
  const r = await fetch(`${base}/api/admin/rehearse`, { method: 'POST', headers: { ...auth, 'content-type': 'application/json' }, body: '{"history":[{"role":"user","text":"hi"}]}' });
  assert.equal(r.status, 409);
  assert.equal(seen.length, 0);
  const { answers } = await (await fetch(`${base}/api/display?key=dk`)).json();
  assert.deepEqual([answers.items.map((i) => i.id), answers.sorry], [['hi', 'sorry', 'price'], ['sorry']]);
  assert.equal(cleanConfig({ answers: { ...recorded, sorry: [] } }).answers.on, false, 'without an apology it cannot be switched on');
});

test('finds the prepared question behind other words and small hearing mistakes', () => {
  const match = buildMatcher([
    { id: 'price', q: ['كم سعر الزهرة'] }, { id: 'colours', q: ['شنو ألوان الزهرة'] }, { id: 'farm', q: ['وين مكان المزرعة'] }, { id: '', q: ['شنو أخبار الطقس'] },
  ]);
  const answer = (heard) => choose(match(heard), heard).id;
  assert.equal(answer('لو سمحت بكم الوردة'), 'price');
  assert.equal(answer('شنو الوانها'), 'colours');
  assert.equal(answer('وين المزرعه مالكم'), 'farm');
  assert.equal(answer('شنو اخبار الطقس اليوم'), '', 'off the list: apologize');
  assert.equal(answer('اه'), undefined, 'a noise: stay quiet');
});

test('microphone sound is brought to 16 kHz without changing its pitch', () => {
  const change = resampler(24000), out = [];
  for (let b = 0; b < 25; b++) out.push(...change(Int16Array.from({ length: 960 }, (_, i) => 16000 * Math.sin((2 * Math.PI * 1000 * (b * 960 + i)) / 24000))));
  assert.ok(Math.abs(out.length - 16000) < 40);
  const { data, frames } = features(Float32Array.from(out)), at = Math.floor(frames / 2);
  let top = 0;
  for (let b = 0; b < 128; b++) if (data[b * frames + at] > data[top * frames + at]) top = b;
  assert.ok(top >= 42 && top <= 47, `1000 Hz landed in band ${top}`);
});

test('categories switch off, and the tube gives the switches back after free hosting forgot them', async (t) => {
  const { base, put } = await start(t);
  const answers = { ...recorded, categories: [{ id: 'flower', title: 'زهرة لوسيل', on: true }, { id: 'Bad id' }], items: recorded.items.map((i) => (i.id === 'price' ? { ...i, category: 'flower' } : { ...i, category: 'none' })) };
  await put({ media, answers });
  const read = async () => (await fetch(`${base}/api/display?key=dk`)).json();
  const first = await read();
  assert.deepEqual(first.answers.categories, [{ id: 'flower', title: 'زهرة لوسيل', on: true }]);
  assert.deepEqual(first.answers.items.map((i) => i.category), ['', '', 'flower']);
  const give = (body, k = 'dk') => fetch(`${base}/api/display/restore?key=${k}`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(body) });
  const kept = { rev: 40, display: { ...first.display, listenDistance: 0.9, noise: 'loud' }, categories: [{ id: 'flower', on: false }, { id: 'gone', on: true }], company: 'Not allowed' };
  assert.equal((await give(kept, 'wrong')).status, 401);
  assert.equal((await give({ ...kept, rev: 1 })).status, 200);
  assert.equal((await read()).answers.categories[0].on, true, 'older settings change nothing');
  assert.equal((await (await give(kept)).json()).rev, 40);
  const back = await read();
  assert.deepEqual([back.answers.categories[0].on, back.display.listenDistance, back.display.noise, back.company], [false, 0.9, 'loud', first.company]);
});

test('the admin chooses the kind of Arabic, and the tube remembers it', async (t) => {
  const { base, put } = await start(t);
  const [hi, sorry, price] = recorded.items;
  const answers = { ...recorded, items: [hi, { ...sorry, standard: { file: '../x.mp3', say: 'x' }, english: { file: 'voice-sorry-en.mp3', say: 'Sorry', q: 'x' } }, { ...price, standard: { file: 'voice-price-msa.mp3', say: 'السعر لدى زملائي', q: 'x' } }] };
  await put({ media, answers });
  const read = async () => (await fetch(`${base}/api/display?key=dk`)).json();
  const first = await read();
  assert.equal(first.display.arabic, 'qatari');
  assert.deepEqual(first.answers.items.map((i) => i.english), [undefined, { file: 'voice-sorry-en.mp3', say: 'Sorry', q: [] }, undefined]);
  assert.deepEqual(first.answers.items.map((i) => i.standard), [undefined, undefined, { file: 'voice-price-msa.mp3', say: 'السعر لدى زملائي' }]);
  await put({ media, answers, display: { arabic: 'klingon' } });
  assert.equal((await read()).display.arabic, 'qatari');
  const kept = { rev: 40, display: { ...first.display, arabic: 'standard' }, categories: [] };
  await fetch(`${base}/api/display/restore?key=dk`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(kept) });
  assert.equal((await read()).display.arabic, 'standard');
});

test('a face from the side is somebody walking past', () => {
  const face = (nose) => [{ x: 0.4, y: 0 }, { x: 0.6, y: 0 }, { x: nose, y: 0 }];
  assert.ok(facesUs(face(0.52)));
  assert.ok(!facesUs(face(0.63)));
  assert.ok(facesUs(undefined));
});

test('the host answers in the language the guest speaks', async () => {
  const { questions, tell } = languages([{ id: 'price', q: ['كم سعر الزهرة'] }, { id: '', q: ['كم سعر السيارة'] }], [{ id: 'price', q: ['what is the price', 'how much is it'] }, { id: '', q: ['how much is a car'] }]);
  assert.deepEqual(questions, ['what is the price', 'how much is it', 'how much is a car']);
  let asked = 0;
  const hears = (text, ...best) => async () => { asked++; return { text, sure: -0.1, best: async () => best }; };
  const arabic = await tell({ text: 'كم سعر الزهره', sure: -0.05, seconds: 1.2, listen: hears('Can see her Zara.') });
  assert.deepEqual([arabic.language, arabic.best.id, asked], ['ar', 'price', 0], 'clear Arabic does not wait for the English recognizer');
  const english = await tell({ text: 'وتيست', sure: -0.4, seconds: 1.2, listen: hears('What is the price?', { i: 0, s: -0.01 }) });
  assert.deepEqual([english.language, english.best.id], ['en', 'price']);
  assert.equal((await tell({ text: '', sure: 0, seconds: 2, listen: hears('How much is a car?', { i: 2, s: 0 }) })).best.id, '', 'a known question that is not ours');
  assert.equal((await tell({ text: '', sure: 0, seconds: 2, listen: hears('Let us go and eat.', { i: 0, s: -3 }) })).best.id, '', 'a clear sentence gets the apology');
  assert.equal((await tell({ text: '', sure: 0, seconds: 2, listen: hears('Hm.', { i: 0, s: -3 }) })).best.id, undefined, 'a noise gets no answer');
  const early = await tell({ text: 'وتيست', sure: -0.4, seconds: 1.2, listen: null });
  assert.deepEqual([early.language, early.best.id], ['en', ''], 'until English is loaded he apologises in English, not in Arabic');
});

test('English questions are split into the pieces the recognizer knows', () => {
  const model = { vocab: { '▁': 1, a: 2, b: 3, ab: 4, '▁ab': 5 }, merges: ['a b', '▁ ab'] };
  assert.deepEqual(pieces(model)('ab a'), [5, 1, 2]);
});

test('the admin chooses the person or the circle, and the words of the invitation', () => {
  const d = cleanConfig({}).display;
  assert.equal(d.look, 'person');
  assert.match(d.invite, /مساعدك الذكي/);
  assert.deepEqual([cleanConfig({ display: { look: 'orb', invite: '' } }).display].map((x) => [x.look, x.invite]), [['orb', '']]);
  assert.equal(cleanConfig({ display: { look: 'ghost' } }).display.look, 'person');
});

test('the tube tells how it is doing, and nobody else can', async (t) => {
  const { base: url } = await start(t), at = `${url}/api/display/status`;
  assert.equal((await fetch(at)).status, 401);
  const send = { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ english: true, ms: 900, text: 'private words' }) };
  assert.equal((await fetch(`${at}?key=wrong`, send)).status, 401);
  assert.equal((await fetch(`${at}?key=dk`, send)).status, 200);
  const status = await (await fetch(`${at}?key=dk`)).json();
  assert.equal(status.english, true);
  assert.equal('text' in status, false);
});
