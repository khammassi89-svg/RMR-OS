// CONTENT_KEY=... node tools/content.mjs pack <folder>     folder (config.json, media/) -> content/content.pack, content-2.pack, ...
// CONTENT_KEY=... node tools/content.mjs unpack <folder>   content/content*.pack -> folder
import fs from 'node:fs';
import path from 'node:path';
import { pack, partsIn, unpack } from '../lib/pack.js';
const folder = new URL('../content/', import.meta.url).pathname, [, , what, dir] = process.argv;
if (what === 'pack' && dir) {
  const parts = [...pack(dir, process.env.CONTENT_KEY)]; // all of them before the old ones go
  for (const f of partsIn(folder)) fs.rmSync(f);
  for (const [name, body] of parts) fs.writeFileSync(path.join(folder, name), body);
} else if (what === 'unpack' && dir) for (const f of partsIn(folder)) unpack(f, process.env.CONTENT_KEY, dir);
else throw new Error('Use: content.mjs pack|unpack <folder>');
