import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import zlib from 'node:zlib';

// One encrypted file holding config.json and its media, so that content can ship in a public repository.
// Many films would make one file too heavy for a small server, so they are spread over content-2.pack, content-3.pack and so on.
// Layout of each: 12 bytes iv, 16 bytes tag, then AES-256-GCM over gzipped JSON of { relative path: base64 }.
const keyOf = (hex) => {
  if (!/^[0-9a-f]{64}$/i.test(hex ?? '')) throw new Error('CONTENT_KEY must be 64 hex characters');
  return Buffer.from(hex, 'hex');
};

const seal = (dir, names, hex) => {
  const files = Object.fromEntries(names.map((n) => [n, fs.readFileSync(path.join(dir, n), 'base64')]));
  const iv = crypto.randomBytes(12), c = crypto.createCipheriv('aes-256-gcm', keyOf(hex), iv);
  const body = Buffer.concat([c.update(zlib.gzipSync(JSON.stringify(files))), c.final()]);
  return Buffer.concat([iv, c.getAuthTag(), body]);
};

/** Yields [file name, contents] for each part. `limit` is the most bytes of media in one part. */
export function* pack(dir, hex, limit = 15e6) {
  const config = JSON.parse(fs.readFileSync(path.join(dir, 'config.json'), 'utf8'));
  const parts = [[]];
  let size = 0;
  for (const { file } of [...config.media, ...(config.answers?.items ?? []).flatMap((i) => [i, i.standard ?? [], i.english ?? []].flat())]) {
    const n = `media/${file}`, bytes = fs.statSync(path.join(dir, n)).size;
    if (size && size + bytes > limit) { parts.push([]); size = 0; }
    parts.at(-1).push(n);
    size += bytes;
  }
  parts[0].push('config.json');
  for (const [i, names] of parts.entries()) yield [i ? `content-${i + 1}.pack` : 'content.pack', seal(dir, names, hex)];
}

/** The parts in a folder, the one with config.json last. */
export const partsIn = (folder) => fs.readdirSync(folder).filter((f) => /^content(-\d+)?\.pack$/.test(f))
  .sort((x, y) => (x === 'content.pack') - (y === 'content.pack')).map((f) => path.join(folder, f));

/** Write the files into dir, config.json last, so an interrupted start is repeated in full. */
export function unpack(file, hex, dir) {
  const b = fs.readFileSync(file), d = crypto.createDecipheriv('aes-256-gcm', keyOf(hex), b.subarray(0, 12));
  d.setAuthTag(b.subarray(12, 28));
  const files = JSON.parse(zlib.gunzipSync(Buffer.concat([d.update(b.subarray(28)), d.final()])));
  for (const name of Object.keys(files).sort((x, y) => (x === 'config.json') - (y === 'config.json'))) {
    fs.mkdirSync(path.dirname(path.join(dir, name)), { recursive: true });
    fs.writeFileSync(path.join(dir, name), files[name], 'base64');
  }
}
