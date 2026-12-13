---
name: documentary-skills
description: Make a long Arabic documentary film on Islamic history (a Companion, a scholar, a battle, a city) for YouTube and TikTok, end to end. Covers a humanized MSA script, Gemini TTS narration (Arlo voice, Narration style), real Pixabay footage for people and animals, Higgsfield Soul stills for places and objects with Ken Burns motion, a satellite map with pins and routes, burned-in subtitles synced by whisper, quote and chapter cards, a source credits roll, a YouTube description, and a 9:16 TikTok cut. Use when the user asks for a documentary, a film about a historical figure, a new episode for the channel, or a vertical version of a film.
---

# Documentary skills

This pipeline made the film "خالد بن الوليد · سيف الله المسلول" (v2, 7 min, 16:9 plus a 9:16 TikTok cut).
The next films reuse it with more scenes and more pictures. Work in an OpenMontage project folder:

```
/home/user/OpenMontage/projects/<slug>/
  artifacts/script.json        sections [{id, title, text}]  (s01..sNN)
  artifacts/word_times.json    whisper word timings (align.py)
  assets/hf_images/            Higgsfield originals (rejected/ for discarded)
  hf/                          HyperFrames project, 16:9 (build.py writes it)
  hf-v/                        9:16 project (build_vertical.py writes it; assets symlinked)
  renders/                     final MP4s
```

Scripts in `scripts/`: `build.py` (the generator), `build_vertical.py`, `align.py`, `media_prep.sh`, `tts_batch.py`, `make_map.py`, `make_dive.py`.
Copy them into the project and edit `PLAN`, `PTS`, `LBL`, `QUOTES` and the credits for the new subject.
The Khalid versions are working references; `references/example_script.json` shows the script format.

## 1. Content and Sharia rules (check every shot against these)

- Never depict God, a Prophet or a Companion: no actor, silhouette, face, hand or back that could be read as one of them.
- People and animals come only from real footage (Pixabay). AI images are for places and objects only.
  Inspect every AI image at full size for people, even tiny figures far away; remove them (regenerate, `cv2.inpaint` TELEA, or crop).
- No modern objects in AI images or footage: pylons, roads, modern buildings, cars, Latin text, crosses, ziggurat-like towers.
- No fire, explosions or burning at moments of death (a Companion's martyrdom, the hero's death). Fire only for an actual burning in the text, and better not at all.
- Armies, battles and sieges are never shown with soldiers, statues, figurines or chess knights. They are shown with a tactical map of geometric symbols, or a wooden board with plain pieces; see section 6b.
- No crowns, crosses or false religious symbols on any piece, flag or object. Use plain geometric shapes, a plain banner, or at most a simple traditional crown with no symbol on it.
- No gore, no music (not even a soft "nasheed" with instruments or drums). Instead of music, every film gets a quiet bed of natural sounds; see section 7b.
- Use the `islamic-footage-check` skill for a verdict on doubtful clips.
- Quotes come from named sources (Bukhari, Tabari, Ibn Kathir...) and show the source under the quote card.

## 2. Script

1. Research the life from the classical sources: Sahih al-Bukhari, Tarikh al-Tabari, al-Bidaya wa al-Nihaya, Siyar A'lam al-Nubala, Tabaqat Ibn Sa'd, al-Waqidi, al-Baladhuri.
2. Write 12–16 sections of 15–40 s of narration each (about 6–7 min total), in plain modern standard Arabic. Each section after the intro gets a short chapter title.
3. Run `/humanizer:humanizer` on the text (natural narrator voice, no AI tells, facts unchanged). Save to `artifacts/script.json`.

## 3. Narration (Gemini TTS)

- Voice `en-us-arlo`, style `Narration`, through OpenMontage `tools.audio.gemini_tts.GeminiTTS`.
- The Google AI Studio key is saved, at the user's request, as `GOOGLE_API_KEY` in OpenMontage's `.env`. That file is git-ignored: never print the key in chat, copy it elsewhere or commit it. If the user gives a new key, replace that line.
- **Cost approval, every time:** before ANY text-to-speech call (a whole film, one section or a retake), run `python tts_batch.py` without flags. It counts the text tokens with the free countTokens API and prints the request count, the text tokens, the estimated minutes of audio and the cost: paid tier for gemini-3.8-flash-tts is $0.50 per 1M text tokens and $9 per 1M audio tokens (25 tokens per second of audio) through 2026-12-31, doubling from 2027-01-01; the free tier is $0. Show the user that amount, including the worst case if every retry is used, and wait for their explicit approval. Only then run `python tts_batch.py --approved`. A different count, voice or model needs a new estimate and a new approval.
- The free AI Studio tier allows only 10 TTS requests a day. Once it is used up, the SDK retries silently and looks like a hang (a 429 with "retry in Nh"). Check the quota with one curl before a long run.
- So use `tts_batch.py`: it sends 3 sections per request (5 requests for 15 sections), aligns each group with whisper and cuts it back into `hf/assets/audio/<sid>.wav` at the section boundaries. It can be run again: finished groups are skipped, and it stops cleanly on a 429.
- For one section on its own: `media_prep.sh tts sid "text" out.wav` (`timeout 150` with retries).

## 4. Real footage (Pixabay)

- Search the Pixabay API (key `PIXABAY_API_KEY` in OpenMontage `.env`) for camels, horses, deserts, dust, dunes, ruins, mosques from afar, worshippers from afar, battlefields without crosses.
- Keep a TSV of `id, user, tags, url` for every clip you use; the credits read it. Flag clips the creator marked as AI-generated.
- Prep: `media_prep.sh grade in.mp4 hf/assets/video/p<id>.mp4 [start]` (10 s, 1080p, warm grade, audio removed).
- Watch for nearly black clips, modern details and hands; reject them.

## 5. AI stills of places and objects (Higgsfield)

- Nano Banana "unlimited" is not available through the MCP. Use `soul_location` or `soul_2` at 2048x1152 (0.12 credits each); the user approved spending credits on these.
- Flow: `generate_image_batch` (up to 8 jobs, `use_unlim: false`) → `jobs_wait` → curl each `result_url` into `assets/hf_images/<name>.png`.
- Prompt: period setting (7th century Arabia / Levant / Iraq), cinematic, golden-hour, natural light, "absolutely no people, no human figures, no animals, no text, no modern objects".
- Review each image (step 1) before using it. Then `media_prep.sh still in.png hf/assets/video/ai_<name>.mp4 in|out|left|right` for a 9 s Ken Burns clip.

## 6. Map

- Region plate: `make_map.py` renders an Esri World Imagery mosaic to `hf/assets/map/region.jpg` (1920x1080) at any fractional zoom, and writes the pixel position of every place to `artifacts/map_points.json` (build.py loads it into `PTS`). Khalid used zoom 5.4 centred at 40.6E 28.3N; Saladin used 6.9 at 37.0E 33.0N.
- `make_dive.py` makes `hf/assets/map/dive.mp4` (8 s, globe to region): each level is rendered at zoom+1 at 3840x2160, so the zoom stays sharp, and the last frame matches region.jpg exactly.
- Put each place's pixel coordinates in `PTS`, Arabic name and Hijri year in `LBL`, and points to label on the right in `RIGHT`.
- A map moment in `PLAN` is `("m", [(point, from_point, scale), ...], weight)`: the camera flies in, the route draws, the pin pops, and the label shows only during its own moment.
- The opening "dive" shot (globe to region) is a video in `PLAN` as `("dive", weight)`; its weight must stay below the source length.

## 6b. Battles, armies and sieges: tactical maps and wooden boards

Applies to every film from now on and to any scene not yet rendered. Battle footage of horsemen or crowds is replaced by two kinds of shot:

**1. Tactical map (`tactics.py`, shot `("tac", scene, weight)` in `PLAN`).** Like a commander's map: a close Esri satellite plate of the battlefield with geometric symbols, animated to follow the narration.
- Symbols:

  | Element | Shape |
  |---|---|
  | `unit` | rectangular block |
  | `arrow` | attack or march arrow that draws itself |
  | `ring` | dashed siege ring that turns slowly |
  | `castle` | geometric fort with merlons |
  | `walls` | city wall outline with square towers |
  | `flag` | plain banner, no emblem |
  | `well` | water source |
  | `label` | place name |

- Two sides, the same shapes and only the colour differs: `a` gold (the hero's army), `b` slate (the opponent). Never a cross, crown, crescent, face or animal on a symbol.
- Actions are timed as fractions of the shot: `show`, `move` (a unit slides to a point), `fade` (a broken army dims), `side` (a city changes hands), `fall` (a banner falls).
- Each scene sets `center`, `zoom` (about 12–13 for a field battle, about 14.5 for a walled city, about 10 for a coastal campaign), a title with the Hijri year, and a two-line legend. Places are given in lon/lat, and `plates()` renders and caches the plate.
- Write the actions from the sources: where each side camped, the route, the water, the encirclement, the surrender. Keep the map and the narration in step.
- build.py writes one `compositions/tacN.html` per shot (track 2, above the region map, with a 0.6 s fade-in) and `artifacts/tac_shots.json`. build_vertical.py rebuilds them at 1080x1920 with the plate filling the height and centred on the action.
- Saladin examples: `hattin_march` (the crossing of the Jordan, the siege of Tiberias, the march from Saffuriya without water, the wells held, the night encirclement), `hattin_battle` (the Horns of Hattin), `quds_siege` (camp in the west, move to the north wall, siege ring, surrender), `acre_arsuf`.

**2. Wooden war boards (Higgsfield stills, Ken Burns).** These are cutaways between the map shots: a campaign table with a carved relief of the terrain, a city wall model ringed with plain blocks, a chess-like grid with only towers, cylinders and cubes.
- Prompt: "plain unpainted wooden rectangular blocks in two tones, small plain wooden castle towers, plain cloth banners with no emblem" plus "absolutely no people, no hands, no human or animal figures, no chess knights, no horse heads, no kings or queens, no crowns, no crosses, no religious symbols, no text, no flames, no candles".
- Review: models often slip in a hand or shadow of fingers, a knight-like piece, tiny figurines, pseudo-writing on a parchment map, or a burning figure. Reject or crop these. Faint carved marks on blocks are fine if they cannot be read as faces.
- A shot that would have shown cavalry or a crowd at war becomes a board or tactical shot. Real footage stays for peaceful scenes: a lone horse, camels travelling, landscapes.

## 7. Build (HyperFrames)

`build.py` turns `PLAN` (section → shots with weights) into `hf/index.html` plus the `map` and `subs` sub-compositions:
- Footage clips are `class="clip"` videos on z-index 3 with 0.5 s crossfades and a slow push-in on real footage.
- Chapter cards, the title card, quote cards (`QUOTES`: section, a cue word from the narration that the card starts on, its length, text, source; the cue is resolved through word_times so the card follows the voice) and the closing line.
- The credits roll over the map plate (CREDITS_LEN 44 s).
- Burned-in subtitles from `word_times.json`: lines break at a full stop, at punctuation after about 18 characters, or past 42 characters unless the clause ends within two words.
- `artifacts/<slug>.ar.srt` for the YouTube subtitle upload.

Steps:
```bash
source /home/user/OpenMontage/.venv/bin/activate
python align.py          # faster-whisper "small", word timestamps aligned to the script text
python build.py
cd hf && export CHROME=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome HYPERFRAMES_PUPPETEER_CORE=$(npm root -g)/puppeteer-core
npx --yes hyperframes@0.10.36 check            # must report 0 errors
npx --yes hyperframes@0.10.36 snapshot --at 30,60,... -o <scratch>/snaps   # read the contact sheets
npx --yes hyperframes@0.10.36 render -q delivery -o ../renders/<slug>.mp4  # run in the background (~1 h)
```
Check the snapshots for label/subtitle overlaps, dark or wrong shots, people in AI images, and fire at deaths, and sample frames from the render with ffmpeg.

## 7b. Natural sound bed (in place of music)

Music is not used, so each scene carries a quiet, natural ambience that matches the picture and the story:
- Allowed: wind over sand, a desert storm, rain, thunder, a running stream, the sea, birdsong, rustling trees and palms, crickets at night, footsteps on sand or stone, a crackling hearth in a camp scene, horses' hooves and breathing, camels, a tent flapping, distant crowd murmur with no words.
- Not allowed: anything with instruments or a beat (drums, war drums, duff, synth pads, "epic" risers and booms made from music), singing or chanting, recognisable speech, screams and gore sounds, church bells.
- Be careful with meaning. Fire crackle is not used at a death moment (rule 1). A storm or thunder fits a battle or a hard trial, birds and a stream fit Madinah or peace, wind fits the desert crossing, and near-silence (light wind) fits a death or a grave.
- Sources: Epidemic Sound through the Higgsfield MCP (`search_sound_effects`, then `download_sound_effect`; each download licenses one track in one video; credit "Epidemic Sound (via Higgsfield)" plus the track titles), Freesound (filter licence CC0; CC-BY is fine with a credit), Pixabay Sound Effects (Pixabay Content License), BBC Sound Effects only for non-commercial use, so avoid it on a monetised channel. Log `id, user, licence, url` for every sound, like the footage.
- Prep each sound with `media_prep.sh amb in.wav hf/assets/amb/<name>.wav <seconds>`: mono→stereo, loops to length, 1.5 s fades, normalised quiet.
- Simplest: put the raw files in `assets/sfx/` and map each section to beds in `AMB_SEC` (`"s08": [("wind_heavy", 0.20), ("crickets", 0.16)]`). build.py cuts, loops, fades and normalises them to each section's real length when it builds. The older manual route is `AMBIENCE`: `(name, start_s, duration_s, volume)`. Volume about 0.18–0.30 under narration (ambience around -30 LUFS while the voice is around -16) and 0.4–0.5 where there is no voice (title, gaps, credits). Overlap neighbours by about 1.5 s so the fades cross.
- Listen to the mix. The voice must stay clear, so if a word is masked, lower that bed.
- Credits get a section **المؤثرات الصوتية الطبيعية** listing each sound ("user — Freesound #id (CC0)"), and the warning line becomes "الفيلم بلا موسيقى؛ الخلفية أصوات طبيعية فقط."

## 8. Vertical cut for TikTok, Shorts and Reels

`python build_vertical.py` runs build.py, then writes `hf-v/` at 1080x1920:
- Footage is centre-cropped.
- The map plate is scaled to fill the height and the camera is recentred, with labels above their pins.
- The chapter card sits in the upper third, quotes and the title are narrower, and the credits use the full width.
- Subtitles sit 560 px above the bottom, clear of the TikTok UI, at 54 px.

Run check, snapshot and render the same way in `hf-v/`. Keep the full length (TikTok allows 10 min); short clips of 60–90 s per chapter also work well as teasers.

## 9. Credits and publishing

Credits sections (Arabic):
- **التعليق الصوتي:** only "صوت مولَّد بالذكاء الاصطناعي". Do not name the voice or the tool.
- **المراجع التاريخية:** list the references.
- **لقطات الفيديو الحقيقية:** Pixabay Content License, then "user — Pixabay #id" for every clip, with "(AI-generated by creator)" where it applies.
- **صور الأماكن والأشياء المولَّدة:** Higgsfield · Soul.
- **المؤثرات الصوتية الطبيعية:** every ambience sound as "user — Freesound #id (CC0)" or "user — Pixabay #id".
- **الخرائط:** Esri, Maxar, Earthstar Geographics.
- **الخطوط:** Amiri and Aref Ruqaa, OFL.
- **تنبيه:** state that the film contains AI voice and images, that no Prophet or Companion is depicted, that people and animals are real footage, and that it has no music ("الفيلم بلا موسيقى؛ الخلفية أصوات طبيعية فقط").
- Do NOT list production tools (OpenMontage, HyperFrames, Gemini, whisper...). That is the user's private business.

Also write `artifacts/youtube_description.txt` with:
- a hook paragraph and timestamped chapters
- references and Pixabay links per clip
- Higgsfield, Esri and font credits, plus the AI disclosure
- hashtags

Remind the user to tick YouTube's "altered or synthetic content" box and TikTok's "AI-generated content" label.
Deliver a light preview copy (CRF 24) plus the full-quality file.
