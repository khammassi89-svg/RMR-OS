// CONTENT_KEY=... node tools/content.mjs pack <folder>     folder (config.json, media/) -> content/content.pack
// CONTENT_KEY=... node tools/content.mjs unpack <folder>   content/content.pack -> folder
import fs from 'node:fs';
import { pack, unpack } from '../lib/pack.js';
const file = new URL('../content/content.pack', import.meta.url).pathname, [, , what, dir] = process.argv;
if (what === 'pack' && dir) fs.writeFileSync(file, pack(dir, process.env.CONTENT_KEY));
else if (what === 'unpack' && dir) unpack(file, process.env.CONTENT_KEY, dir);
else throw new Error('Use: content.mjs pack|unpack <folder>');
