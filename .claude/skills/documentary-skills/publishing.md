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
| TikTok | 9:16 render | **Manual:** the user posts it from the TikTok app or a laptop, using a download link and caption that Claude prepares |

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

## TikTok: manual posting (the user's choice, 2026-12-14)
The Higgsfield TikTok tools publish only through an interactive form (MCP Apps widget). Claude Code sessions do not show that form, so TikTok is posted by the user. For every film, Claude:
1. Makes the upload copy:
   `ffmpeg -i tiktok.mp4 -c:v libx264 -preset slow -b:v 3600k` (2-pass) `-profile:v high -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart tiktok-upload.mp4`
   This gives about 230 MB for 8 min. (Higgsfield refused 707 MB with 413.)
2. Hosts it for download with Higgsfield `media_upload` → `curl -X PUT -H "Content-Type: video/mp4" -H "If-None-Match: *" --data-binary @file <upload_url>` → `media_confirm(type: video)`. The returned cloudfront `url` is the download link.
3. Gives the user:
   - the link;
   - the caption from `publish.json` in a code block, for copying;
   - the settings: AI-generated content label ON, Duet and Stitch OFF, comments ON, no music, public.
4. Adds iPhone steps, because the link opens as a video:
   - long-press the link in Safari → «تنزيل الملف المرتبط» (Download Linked File);
   - or open it, then Share → «حفظ في الملفات»;
   - then Files → Downloads → Share → «حفظ الفيديو».
   On a laptop: open the link, right-click → Save video as, then upload at tiktok.com/upload.
5. Asks the user for the TikTok link after posting, and records it in `published.json`.

If the user upgrades Upload-Post to Basic, TikTok can go through `upload_video` like the others (preview, then the user's yes). Ask before switching.
The Higgsfield TikTok connection (connector cfd2d31b-5d77-410b-9dfd-144ef937eef8) is linked. Use `tiktok_prepare_publish` only when the user is in a client that shows widgets (claude.ai web or desktop chat).

## After publishing
- Record the links in `artifacts/publish/published.json`.
- Mark the film in `films/LIBRARY.md`.
- Upgrading to Upload-Post Basic would move TikTok there as well; ask the user before changing the route.
