import { createClient } from '@redis/client';

/** A small store beside the server that remembers the device list while the server itself restarts or sleeps. */
export function openLedger(url) {
  const client = createClient({ url, socket: { connectTimeout: 5000, reconnectStrategy: (n) => Math.min(200 * 2 ** n, 5000) } });
  let last = '';
  client.on('error', (e) => { if (e.message !== last) console.error('[ledger]', last = e.message); });
  client.on('ready', () => { last = ''; console.log('[ledger] connected'); });
  client.connect().catch(() => {});
  const soon = (p) => { let t; return Promise.race([p, new Promise((_, no) => { t = setTimeout(() => no(new Error('The ledger is slow')), 2000); })]).finally(() => clearTimeout(t)); };
  return { get: () => soon(client.get('devices')), set: (text) => soon(client.set('devices', text)), close: () => client.destroy() };
}
