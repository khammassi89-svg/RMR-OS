# Content that ships with the app

The server copies this content into its data folder when that is still empty: at the first start, and on free hosting at every restart.
This repository is public, so the content is encrypted: `content.pack` holds `config.json` and media, `content-2.pack` and so on hold more media, and they open only with `CONTENT_KEY`,
a setting of the server on Render. To change it:

1. `CONTENT_KEY=... node tools/content.mjs unpack my-content` (or take `config.json` from **Download a copy** in the admin page, with its files in `media/`)
2. Edit, then `CONTENT_KEY=... node tools/content.mjs pack my-content`, commit, deploy.

In a private repository a plain `config.json` and `media/` here work too, and win over the pack.

`sources.pack` holds what the content is made from (texts, scripts and pictures of the films). The server does not read it. With the key in a file:
`openssl enc -d -aes-256-cbc -pbkdf2 -pass file:content.key -in sources.pack | tar xJ -C my-sources`

`sources-update.pack` opens the same way; unpack it over the same folder, its files are newer. Then `sources-update-2.pack` (English: build script, questions, recognizer checks).
