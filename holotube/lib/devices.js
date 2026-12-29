import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';

// Licence keys and the devices that run the app.
// Keys and device passes are signed, so they stay valid when free hosting forgets its files; the list then fills itself again
// as devices report. What only this file knows (a stopped key, a deleted device) needs hosting with a disk to survive a restart.
const DAY = 86_400_000;
const ABC = '0123456789ABCDEFGHJKMNPQRSTVWXYZ'; // no I, L, O or U: they are misread
const DEVICE = /^[a-z0-9-]{8,64}$/i;

const encode = (bytes) => { let bits = 0n, out = ''; for (const b of bytes) bits = (bits << 8n) | BigInt(b); for (let i = 0; i < (bytes.length * 8) / 5; i++) { out = ABC[Number(bits & 31n)] + out; bits >>= 5n; } return out; };
const decode = (text) => { let bits = 0n; for (const c of text) bits = (bits << 5n) | BigInt(ABC.indexOf(c)); const out = Buffer.alloc((text.length * 5) / 8); for (let i = out.length - 1; i >= 0; i--) { out[i] = Number(bits & 255n); bits >>= 8n; } return out; };

export class Refused extends Error { constructor(status, code) { super(code); this.status = status; this.code = code; } }

export function openDevices(dir, secret, now = Date.now, ledger = null) {
  const file = path.join(dir, 'devices.json');
  const mac = (kind, data) => crypto.createHmac('sha256', secret).update(`${kind}:`).update(data).digest();
  const equal = (a, b) => a.length === b.length && crypto.timingSafeEqual(a, b);
  let kept = {}, late = null;
  try { kept = JSON.parse(fs.readFileSync(file, 'utf8')); } catch { /* the first start */ }
  // Without a prototype, so a device cannot call itself "constructor".
  const state = Object.fromEntries(['keys', 'devices', 'removed'].map((k) => [k, Object.assign(Object.create(null), kept[k])]));
  let changes = 0, sent = 0, met = false; // met: this server has read the ledger since it started
  const write = () => {
    clearTimeout(late); late = null;
    fs.writeFileSync(file + '.tmp', JSON.stringify(state));
    fs.renameSync(file + '.tmp', file);
  };
  const tell = () => { if (!met) return; const at = changes; ledger?.set(JSON.stringify(state)).then(() => { sent = Math.max(sent, at); }, (e) => console.error('[ledger]', e.message)); };
  const save = () => { changes++; write(); tell(); };
  /** Takes over what the ledger knows. False: it could not be asked, so nobody can say whether a key is free. */
  async function refresh() {
    if (!ledger) return true;
    const before = changes;
    try {
      const text = await ledger.get();
      const known = JSON.parse(text || '{}'), first = !met;
      met = true;
      if (first) { // what it knows counts more than what this server guessed meanwhile
        for (const k in state) Object.assign(state[k], known[k]);
        for (const id in state.removed) delete state.devices[id];
        if (!text || changes) tell();
      } else if (!text || sent < changes) tell(); // the ledger was restarted, or missed something
      else if (before === changes) for (const k in state) state[k] = Object.assign(Object.create(null), known[k]);
      return true;
    } catch (e) { console.error('[ledger]', e.message); return false; }
  }
  const saveSoon = () => { late ??= setTimeout(write, 60_000).unref(); }; // "last seen" is not worth a write each time

  function readKey(text) {
    const clean = String(text ?? '').toUpperCase().replace(/[IL]/g, '1').replace(/O/g, '0').replace(/[^0-9A-Z]/g, '');
    if (clean.length !== 24 || [...clean].some((c) => !ABC.includes(c))) return null;
    const b = decode(clean), body = b.subarray(0, 7);
    if (!equal(b.subarray(7), mac('key', body).subarray(0, 8))) return null;
    return { id: body.subarray(0, 4).toString('hex'), until: body.readUInt16BE(4) * DAY };
  }

  // The key's text follows from its number and end date, so the admin can share it again at any time.
  const keyText = (id, until) => {
    const body = Buffer.alloc(7, 1); // the last byte is a count of devices that is always one
    body.write(id, 'hex'); body.writeUInt16BE(until / DAY, 4);
    return encode(Buffer.concat([body, mac('key', body).subarray(0, 8)])).match(/.{4}/g).join('-');
  };

  const pass = ({ id, key, until, first }) => { const body = Buffer.from(JSON.stringify([id, key, until, first])).toString('base64url'); return `t.${body}.${mac('pass', body).toString('base64url')}`; };
  function readPass(text) {
    const [t, body = '', sign = ''] = String(text ?? '').split('.');
    if (t !== 't' || !equal(Buffer.from(sign, 'base64url'), mac('pass', body))) return null;
    const [id, key, until, first = 0] = JSON.parse(Buffer.from(body, 'base64url'));
    return { id, key, until, first };
  }
  const using = (key, except) => Object.entries(state.devices).filter(([id, d]) => d.key === key && id !== except).map(([id, d]) => ({ id, ...d }));
  const nameOf = (v) => String(v ?? '').replace(/[\u0000-\u001f]/g, ' ').trim().slice(0, 60);

  function check(d, me) {
    if (d.on === false) throw new Refused(403, 'stopped');
    if (d.key && state.keys[d.key]?.on === false) throw new Refused(403, 'stopped');
    if (d.until && d.until <= now()) throw new Refused(403, 'expired');
    // One key, one device. If free hosting forgot the first device and a second one used the key meanwhile, the first keeps it.
    if (d.key && using(d.key, me).some((o) => o.on !== false && (o.first < d.first || (o.first === d.first && o.id < me)))) throw new Refused(403, 'full');
    return d;
  }

  return {
    refresh,
    knows: (text, id) => Boolean(state.devices[readPass(text)?.id ?? id]),
    createKey({ name, days }) {
      const until = Math.floor(now() / DAY) + 1 + Math.min(3650, Math.max(1, Math.round(Number(days)) || 30)), id = crypto.randomBytes(4).toString('hex');
      state.keys[id] = { name: nameOf(name), until: until * DAY, on: true, made: now() };
      save();
      return { id, key: keyText(id, until * DAY), ...state.keys[id] };
    },
    /** A guest device types its key once and gets its own pass. */
    activate({ key, device, name }) {
      const k = readKey(key);
      if (!k || !DEVICE.test(device ?? '')) throw new Refused(403, 'wrong');
      state.keys[k.id] ??= { name: '', until: k.until, on: true, made: now() };
      const known = state.keys[k.id], before = state.devices[device];
      if (known.on === false) throw new Refused(403, 'stopped');
      if (k.until <= now()) throw new Refused(403, 'expired');
      if (before?.on === false) throw new Refused(403, 'stopped');
      if (using(k.id, device).length) throw new Refused(403, 'full');
      const until = before?.key === k.id ? Math.max(before.until, k.until) : k.until;
      delete state.removed[device];
      state.devices[device] = { name: nameOf(name) || before?.name || '', key: k.id, until, on: true, first: before?.key === k.id ? before.first : now(), seen: now() };
      save();
      return pass({ id: device, ...state.devices[device] });
    },
    /** Who shows this pass? Throws Refused when it may not run. */
    byPass(text, { stopped } = {}) {
      const p = readPass(text);
      if (!p) throw new Refused(401, 'wrong');
      if (state.removed[p.id] >= 1) throw new Refused(401, 'removed');
      let d = state.devices[p.id];
      if (!d) { d = state.devices[p.id] = { name: '', key: p.key, until: p.until, on: !stopped, first: p.first, seen: now() }; save(); }
      return { id: p.id, pass: d.until !== p.until || d.key !== p.key ? pass({ id: p.id, ...d }) : undefined, until: d.until, device: check(d, p.id) };
    },
    /** A device that opens the owner's own display link: no end date, but it can be stopped and deleted like the others. */
    byOwnerLink(id, { stopped } = {}) {
      if (!DEVICE.test(id ?? '')) return { until: 0 };
      if (state.removed[id]) throw new Refused(401, 'removed');
      if (!state.devices[id] && Object.keys(state.devices).length < 500) { state.devices[id] = { name: '', key: '', until: 0, on: !stopped, first: now(), seen: now() }; save(); }
      return { id, until: 0, device: check(state.devices[id] ?? {}) };
    },
    seen(id, status) { const d = state.devices[id]; if (d) { d.seen = now(); if (status) d.status = status; saveSoon(); } },
    list: () => ({
      now: now(),
      devices: Object.entries(state.devices).map(([id, d]) => ({ id, ...d, on: d.on !== false, keyName: state.keys[d.key]?.name ?? '' })).sort((a, b) => b.seen - a.seen),
      keys: Object.entries(state.keys).map(([id, k]) => ({ id, ...k, text: keyText(id, k.until), device: using(id).map((d) => d.name || 'a device without a name')[0] ?? '' })).sort((a, b) => b.made - a.made),
    }),
    changeDevices(ids, { action, days, name }) {
      for (const id of ids) {
        const d = state.devices[id];
        if (!d) continue;
        if (action === 'start') d.on = true;
        else if (action === 'stop') d.on = false;
        else if (action === 'rename') d.name = nameOf(name);
        else if (action === 'extend' && d.until) d.until = Math.max(d.until, now()) + Math.min(3650, Math.max(1, Math.round(Number(days)) || 30)) * DAY;
        else if (action === 'delete') { delete state.devices[id]; state.removed[id] = now(); }
      }
      save();
    },
    changeKey(id, action) {
      const k = state.keys[id];
      if (k && ['start', 'stop'].includes(action)) { k.on = action === 'start'; save(); }
    },
  };
}
