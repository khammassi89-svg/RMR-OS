import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import net from 'node:net';
import os from 'node:os';
import path from 'node:path';
import { once } from 'node:events';
import WebSocket from 'ws';
import { createServer } from '../server.js';
import { AVATARS, cleanConfig } from '../lib/config.js';
import { mockLive } from './mock-live.js';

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
  const c = cleanConfig({ host: { avatarUrl: 'https://evil/x.glb' }, display: { startDistance: 'abc', rotation: 45, attractMediaId: 'gone' }, media: [{ id: '../x', file: '../x' }] });
  assert.equal(c.host.avatarUrl, '/avatars/qatari.glb');
  assert.equal(c.display.startDistance, 1.8);
  assert.equal(c.display.rotation, 0);
  assert.equal(c.display.attractMediaId, '');
  assert.deepEqual(c.media, []);
});

test('every avatar on offer has its files, and choosing one sets the right body', async (t) => {
  const { base, put } = await start(t);
  for (const a of AVATARS) {
    for (const url of [a.url, a.picture]) assert.equal((await fetch(base + url, { method: 'HEAD' })).status, 200, url);
    const { config } = await (await put({ host: { avatarUrl: a.url, avatarBody: 'nonsense' } })).json();
    assert.deepEqual([config.host.avatarUrl, config.host.avatarBody], [a.url, a.body]);
  }
  const { config } = await (await put({ host: { avatarUrl: '/media/own-1.glb', avatarBody: 'F', manner: '' } })).json();
  assert.deepEqual([config.host.avatarUrl, config.host.avatarBody, config.host.manner], ['/media/own-1.glb', 'F', '']);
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

test('settings from the first version keep their host', () => {
  const old = cleanConfig({ host: { name: 'Maya', voice: 'Kore', avatarUrl: '/avatars/host.glb' } }).host;
  assert.deepEqual([old.name, old.avatarUrl, old.avatarBody, old.manner], ['Maya', '/avatars/businesswoman.glb', 'F', '']);
  const own = cleanConfig({ host: { avatarUrl: '/media/own-1.glb' } }).host;
  assert.deepEqual([own.avatarBody, own.manner], ['F', '']);
  assert.equal(cleanConfig({ host: { name: '', avatarUrl: '/avatars/businesswoman.glb' } }).host.name, 'Maya');
  assert.equal(cleanConfig().host.name, 'Hamad');
  assert.match(cleanConfig().host.manner, /Qatari/);
});

test('an old admin tab cannot overwrite newer changes', async (t) => {
  const { base, put } = await start(t);
  const { config } = await (await fetch(`${base}/api/admin/config`, { headers: auth })).json();
  assert.equal((await put({ ...config, knowledge: 'new' })).status, 200);
  assert.equal((await put({ ...config, company: 'Acme' })).status, 409);
  assert.equal((await (await fetch(`${base}/api/admin/config`, { headers: auth })).json()).config.knowledge, 'new');
});
