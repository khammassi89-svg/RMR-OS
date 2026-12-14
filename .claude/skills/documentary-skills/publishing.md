# Publishing a finished film (set up 2026-12-14, first used for صلاح الدين)

Channels (all «سِيَر | Siyar»):
- **YouTube:** channel "Siyar-سير" (@siyar-media).
- **Facebook:** Page «سِيَر - Siyar», page id 1385651431306530.
- **TikTok:** the Siyar account.

Every film is published to:

| Destination | File | Route |
|---|---|---|
| YouTube film | 16:9 render | Upload-Post MCP |
| YouTube Short | short render | Upload-Post MCP |
| Facebook Page video | 16:9 render | Upload-Post MCP |
| TikTok | 9:16 render | Higgsfield MCP: the user submits the publish form |

Text, tags and hashtags come from `artifacts/publish/publish.json` (SKILL.md section 15).

## Approval rule (user's standing instruction)
Nothing goes out without the user's yes in chat:
- **Upload-Post:** call `upload_video` without `confirmed` first. Show the title, description, tags, settings and platform, then call it again with `confirmed: true` only after the user's yes.
- **TikTok:** the user submits the Higgsfield publish widget themselves.

## Upload-Post (MCP server "Upload-Post")
- **Account:** the Free plan ("Default") gives 10 uploads a month and no TikTok. Profile `user`: `default`. Check `get_account_info` for remaining uploads, and `list_users` before publishing.
- **Uploads per film:** a film uses 3 (Short, YouTube film, Facebook).
- **File limit:** 250 MB per file (`create_media_upload` answers 413 above it). The 16:9 render (~760 MB) gets an upload copy:
  `ffmpeg -i film.mp4 -c:v libx265 -preset medium -b:v 3500k` (2-pass) `-tag:v hvc1 -c:a aac -b:a 192k -movflags +faststart film-upload.mp4`
  This gives about 223 MB for 8 min at 1080p. YouTube and Facebook accept HEVC.
- **Staging a local file:** call `create_media_upload` (filename, contentType, exact byte size) and `curl -X PUT -H "Content-Type: …" --data-binary @file <upload_url>`. Then `complete_media_upload` returns a `media_url` (valid 6 h), which goes into `videoPathOrUrl`.
- **Subtitles:** stage the SRT the same way with `mediaType: "subtitle"`, and pass it as `platformOptions.youtubeSubtitles: [{language:"ar", name:"العربية", url}]`.
- **YouTube options:**
  - `youtubePrivacyStatus: public`, `youtubeCategoryId: "27"`, `youtubeTags`.
  - `youtubeSelfDeclaredMadeForKids: false`, `youtubeContainsSyntheticMedia: true`.
  - `youtubeDefaultLanguage` / `youtubeDefaultAudioLanguage: "ar"`.
- **Shorts:** a 9:16 video under 60 s becomes a Short by itself; add `#shorts` to the title.
- **Facebook:**
  - Make a separate `upload_video` call with `platformOptions: {facebookPageId: "1385651431306530", facebookMediaType: "VIDEO"}`. `title` is the video title and `description` is the post text.
  - A long upload may come back as "handed off": poll `get_status(request_id)`.

## TikTok through Higgsfield
- **Account:** `tiktok_accounts` lists it; if it is missing, `tiktok_connect` gives a link valid 10 minutes.
- **File limit:** Higgsfield's `media_upload` refused 707 MB (413). Make an upload copy with
  `ffmpeg -i tiktok.mp4 -c:v libx264 -preset slow -b:v 3600k` (2-pass) `-profile:v high -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart`
  This gives about 230 MB.
- **Upload:** `media_upload` → `curl -X PUT -H "Content-Type: video/mp4" -H "If-None-Match: *" --data-binary @file <upload_url>` → `media_confirm(type: video)`. Then `tiktok_prepare_publish`:
  - connector_id, mode DIRECT_POST, media_type VIDEO, the Higgsfield `url`.
  - title = caption (≤150 characters), is_aigc true.
  - allow_comment true, allow_duet false, allow_stitch false.
- **Publishing:** the user reviews and submits the form.
- **Limits:** TikTok takes 3–600 s and 23–60 fps.

## After publishing
- Record the links in `artifacts/publish/published.json`.
- Mark the film in `films/LIBRARY.md`.
- Upgrading to Upload-Post Basic would move TikTok there as well; ask the user before changing the route.
