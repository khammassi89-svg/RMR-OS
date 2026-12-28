// Files that are downloaded once and then stay on the device: speech model, voices, videos and pictures.
const BOX = 'holotube-files';

export async function keep(url) {
  // A device whose storage is full or broken still works, only with a download at every start.
  const box = await caches.open(BOX).catch(() => null);
  const had = await box?.match(url).catch(() => null);
  if (had) return had;
  const r = await fetch(url);
  if (!r.ok) throw new Error(`${url.split('/').pop()}: ${r.status}`);
  const body = await r.blob(); // complete, or it throws: half a file is never kept
  const headers = { 'content-type': r.headers.get('content-type') ?? '' };
  await box?.put(url, new Response(body, { headers })).catch((e) => console.warn('[files] not kept:', e.message));
  return new Response(body, { headers });
}

/** Forget the media that are no longer in use. */
export async function tidy(used) {
  const box = await caches.open(BOX), wanted = new Set(used);
  for (const { url } of await box.keys()) {
    const { origin, pathname } = new URL(url);
    if (origin === location.origin && pathname.startsWith('/media/') && !wanted.has(pathname)) await box.delete(url);
  }
}
