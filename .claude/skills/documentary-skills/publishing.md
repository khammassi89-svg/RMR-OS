# Publishing a finished film (set up 2026-12-14; fully automatic since 2026-12-15)

Channels (all «سِيَر | Siyar»):
- **YouTube:** channel "Siyar-سير" (@siyar-media).
- **Facebook:** Page «سِيَر - Siyar», page id 1385651431306530.
- **TikTok:** @siyarmedia («سِيَر | Siyar»), connected to Upload-Post on 2026-12-15.

Every film goes to four places, all through the Upload-Post MCP, profile `user: "default"`:

| Destination | File | Call |
|---|---|---|
| YouTube film | 16:9 render | `upload_video` platforms `["youtube"]` |
| YouTube Short | short render | `upload_video` platforms `["youtube"]`, `#Shorts` in the title |
| Facebook Page video | 16:9 render | `upload_video` platforms `["facebook"]` |
| TikTok | 9:16 render | `upload_video` platforms `["tiktok"]` |

Text, tags and hashtags come from `artifacts/publish/publish.json` (SKILL.md section 15).

## Approval rule
The user authorized scheduled publishing (2026-12-15): calls with `scheduledDate` + `timezone: "Asia/Riyadh"` go out on their own and can be cancelled before their time (`list_scheduled`, `cancel_scheduled`).
Immediate publishing (no `scheduledDate`) still needs a preview and the user's yes before `confirmed: true`. So always schedule, even when "now" is wanted: use a time 10–15 minutes ahead.

## Account
- **Plan:** Basic (since 2026-12-15): unlimited uploads, TikTok included, up to 5 profiles. Check with `get_account_info`; check connections with `list_users` (`reauth_required` must be false).
- **File limit:** 5 GB per staged file. Upload the full-quality renders as they are; no upload copies are needed. (On the old Free plan the limit was 250 MB, which needed the HEVC/H.264 copies below.)
- Old copy recipes, only if a limit returns: film `libx265 -b:v 3500k -tag:v hvc1`; TikTok `libx264 -b:v 3600k -profile:v high -pix_fmt yuv420p`; both `-c:a aac -b:a 192k -movflags +faststart`.

## Video hosting order (set by the user, 2026-12-21)
1. **Upload-Post staging** (below), always first.
2. **Only if it refuses with 429 `STAGING_MONTHLY_BYTES_LIMIT`:** the channel's Google Drive: `python3 films/automation/gdrive_upload.py upload FILE.mp4` → pass the printed `url` as `videoPathOrUrl`; after the platform has published, `gdrive_upload.py delete ID`. Tested 2026-12-21: the link downloads directly.
3. **If Drive fails** (script error, or Upload-Post cannot fetch the link): Higgsfield `media_upload` → PUT (`If-None-Match: *`) → `media_confirm` → CloudFront URL (Higgsfield refused a 576 MB file with 413: re-encode under ~500 MB first). On 2026-12-24 from 08:43 Mecca Upload-Post answered "Google Drive URL does not point to a video file" for new Drive files (sharing was correct); try Drive once, then go to Higgsfield. Seen again for a 768 MB file on 2026-12-24 13:00, while a 46 MB Short was accepted: use Drive for files under 100 MB and Higgsfield (8 Mbps copy, under 500 MB) for the film and the TikTok cut. Update 2026-12-24 16:30 Mecca: 7–7.6 Mbps copies of 448 MB and 417 MB were accepted from Drive (YouTube upload verified), so try Drive first with such a copy. The YouTube description limit is 5000 bytes, not characters (gen_pub.py shortens the clip links by itself).
SRT files always go through Upload-Post staging.

## Staging a local file
`create_media_upload` (filename, contentType, exact byte size, mediaType) → `curl -X PUT -H "Content-Type: …" --data-binary @file <upload_url>` (the PUT URL expires in ~15–25 min, so PUT right away; big files can go in parallel with `&` and `wait`) → `complete_media_upload` returns a `media_url` (valid 6 h) for `videoPathOrUrl`.
The SRT is staged the same way with `mediaType: "subtitle"`.

## Options per platform
- **YouTube film:** `youtubePrivacyStatus: public`, `youtubeCategoryId: "27"`, `youtubeTags`, `youtubeSelfDeclaredMadeForKids: false`, `youtubeContainsSyntheticMedia: true`, `youtubeDefaultLanguage` / `youtubeDefaultAudioLanguage: "ar"`, `youtubeSubtitles: [{language:"ar", name:"العربية", url:<staged srt>}]`. Verified: the Arabic caption track arrives (`get_status` → `subtitles[].success`).
- **YouTube Short:** the same, without subtitles; title ends with `#Shorts`. Its description opens with «🎬 شاهد الفيلم الوثائقي كاملًا: <film link>» (no `firstComment`: user decision 2026-12-19), so the film is scheduled first (with `youtubePublishAt`) to get its link; AGENT.md section 4 has the steps.
- **Facebook:** `{facebookPageId: "1385651431306530", facebookMediaType: "VIDEO"}`; `title` is the video title, `description` the post text (end it with the AI disclosure line).
- **TikTok:** `title` is the caption (with hashtags; TikTok ignores `description`). `platformOptions: {tiktokPrivacyLevel: "PUBLIC_TO_EVERYONE", tiktokIsAigc: true, tiktokIsAiGenerated: true, tiktokDisableDuet: true, tiktokDisableStitch: true, tiktokDisableComment: false, tiktokPostMode: "DIRECT_POST"}`. No music.

## Times (Mecca time, `Asia/Riyadh`; reports never use UTC)
Daily since 2026-12-16: release day 18:00 YouTube film, 20:00 TikTok, 21:00 Facebook, next day 13:00 Short (see `films/automation/AGENT.md` section 4).

## After publishing
- Poll `get_status(request_id)` after the scheduled time; each result has `post_url`.
- Record the links in `artifacts/publish/published.json`, and mark the film in `films/LIBRARY.md`.

## History
- 2026-12-14/15: on the Free plan TikTok was posted by hand from a Higgsfield download link (`films/automation/TIKTOK_QUEUE.md` keeps those). Saladin and Khalid were posted that way.
- The Higgsfield TikTok connector (cfd2d31b-5d77-410b-9dfd-144ef937eef8) is still linked but no longer used: its publish form only renders in widget-capable clients.
