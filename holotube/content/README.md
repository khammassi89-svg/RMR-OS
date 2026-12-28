# Content that ships with the app

The server copies this content into its data folder when that is still empty: at the first start, and on free hosting at every restart.
This repository is public, so the content is encrypted: `content.pack` holds `config.json` and its media, and opens only with `CONTENT_KEY`,
a setting of the server on Render. To change it:

1. `CONTENT_KEY=... node tools/content.mjs unpack my-content` (or take `config.json` from **Download a copy** in the admin page, with its files in `media/`)
2. Edit, then `CONTENT_KEY=... node tools/content.mjs pack my-content`, commit, deploy.

In a private repository a plain `config.json` and `media/` here work too, and win over the pack.
