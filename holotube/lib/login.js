import crypto from 'node:crypto';

// The admin's sign-in: a password, a code from the phone when that is switched on, and a session that ends.
const HOURS = 12, TRIES = 5, PAUSE = 15 * 60_000;
const B32 = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ234567';
const sha = (s) => crypto.createHash('sha256').update(String(s)).digest();
export const same = (a, b) => crypto.timingSafeEqual(sha(a), sha(b));

export const cookies = (req) => Object.fromEntries((req.headers.cookie ?? '').split(/; */).map((c) => { const i = c.indexOf('='); return [c.slice(0, i), c.slice(i + 1)]; }));

/** At most `tries` failures per address in `ms`. */
export function limiter(tries = TRIES, ms = PAUSE, now = Date.now) {
  const seen = new Map();
  const live = (who) => (seen.get(who) ?? []).filter((t) => now() - t < ms);
  return {
    blocked: (who) => live(who).length >= tries,
    fail(who) { if (seen.size > 5000) for (const w of seen.keys()) if (!live(w).length) seen.delete(w); seen.set(who, [...live(who), now()]); },
    clear: (who) => seen.delete(who),
  };
}

export function codeAt(secret, step) {
  const counter = Buffer.alloc(8); counter.writeBigUInt64BE(BigInt(step));
  const h = crypto.createHmac('sha1', secret).update(counter).digest(), at = h[19] & 15;
  return String((h.readUInt32BE(at) & 0x7fffffff) % 1e6).padStart(6, '0');
}

export function openLogin({ password, secret, twoStep }, now = Date.now) {
  const phone = crypto.createHmac('sha256', secret).update('two-step').digest().subarray(0, 20);
  // Changing the password ends every session.
  const sign = (body) => crypto.createHmac('sha256', secret).update(`admin:${password}:${body}`).digest('base64url');
  const limit = limiter(TRIES, PAUSE, now);
  let lastStep = 0;
  return {
    twoStep,
    /** What the owner types into an authenticator app. */
    phoneKey: () => { let bits = '', out = ''; for (const b of phone) bits += b.toString(2).padStart(8, '0'); for (let i = 0; i < bits.length; i += 5) out += B32[parseInt(bits.slice(i, i + 5), 2)]; return out; },
    codeFits(code, use = true) {
      const step = Math.floor(now() / 30_000);
      const hit = [step, step - 1, step + 1].find((s) => (!use || s > lastStep) && same(String(code ?? '').replace(/\s/g, ''), codeAt(phone, s)));
      if (hit && use) lastStep = hit; // a code works once
      return Boolean(hit);
    },
    /** Returns a session, or { status, error }. */
    enter(who, { password: typed, code }) {
      if (limit.blocked(who)) return { status: 429, error: 'Too many attempts. Wait 15 minutes. (محاولات كثيرة، انتظر 15 دقيقة)' };
      if (!same(typed ?? '', password) || (twoStep && !this.codeFits(code))) { limit.fail(who); return { status: 401, error: twoStep ? 'Wrong password or code. (كلمة المرور أو الرمز غير صحيح)' : 'Wrong password. (كلمة المرور غير صحيحة)' }; }
      limit.clear(who);
      const body = `${now() + HOURS * 3_600_000}.${crypto.randomBytes(9).toString('base64url')}`;
      return { session: `${body}.${sign(body)}`, seconds: HOURS * 3600 };
    },
    inside(session) {
      const [until, nonce, mac] = String(session ?? '').split('.');
      return Boolean(mac) && same(mac, sign(`${until}.${nonce}`)) && Number(until) > now();
    },
  };
}
