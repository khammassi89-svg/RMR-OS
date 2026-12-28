// Keeps a copy of the page, its code and the host's footage, so the tube also starts without internet.
// The server comes first. When it does not answer, everything comes from the copy.
// Voices, films and the speech model are kept by ears/keep.js.
const BOX = 'holotube-page', PATIENCE = 6000;
let away = false; // the server did not answer when this page opened: use one consistent copy, not a mix of versions

addEventListener('install', () => skipWaiting());
addEventListener('activate', (e) => e.waitUntil(clients.claim()));

addEventListener('fetch', (e) => {
  const { request } = e, url = new URL(request.url);
  if (request.method !== 'GET' || url.origin !== location.origin || url.pathname.startsWith('/media/')) return;
  e.respondWith(answer(e, request, url.origin + url.pathname));
});

async function answer(e, request, name) {
  const box = await caches.open(BOX), copy = await box.match(name), opens = request.mode === 'navigate';
  if (away && copy && !opens && !name.includes('/api/')) return copy;
  const net = fetch(request).then(async (r) => {
    if (r.status >= 500) throw new Error(`${r.status}`);
    if (r.status === 200 && !r.redirected) await box.put(name, r.clone()).catch(() => {});
    return r;
  });
  if (!copy) return net;
  e.waitUntil(net.catch(() => {})); // a late answer still renews the copy
  const late = new Promise((_, no) => setTimeout(no, PATIENCE));
  try {
    const r = await Promise.race([net, late]);
    if (opens) away = false;
    return r;
  } catch {
    if (opens) away = true;
    return copy;
  }
}
