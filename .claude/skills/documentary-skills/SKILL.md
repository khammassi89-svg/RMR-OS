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

Scripts in `scripts/`: `build.py` (the generator), `build_vertical.py`, `align.py`, `media_prep.sh`.
Copy them into the project and edit `PLAN`, `PTS`, `LBL`, `QUOTES` and the credits for the new subject.
The Khalid versions are working references; `references/example_script.json` shows the script format.

## 1. Content and Sharia rules (check every shot against these)

- Never depict God, a Prophet or a Companion: no actor, silhouette, face, hand or back that could be read as one of them.
- People and animals come only from real footage (Pixabay). AI images are for places and objects only.
  Inspect every AI image at full size for people, even tiny figures far away; remove them (regenerate, `cv2.inpaint` TELEA, or crop).
- No modern objects in AI images or footage: pylons, roads, modern buildings, cars, Latin text, crosses, ziggurat-like towers.
- No fire, explosions or burning at moments of death (a Companion's martyrdom, the hero's death). Fire only for an actual burning in the text, and better not at all.
- No gore, no music (not even a soft "nasheed" with instruments or drums). Instead of music, every film gets a quiet bed of natural sounds; see section 7b.
- Use the `islamic-footage-check` skill for a verdict on doubtful clips.
- Quotes come from named sources (Bukhari, Tabari, Ibn Kathir...) and show the source under the quote card.

## 2. Script

1. Research the life from the classical sources: Sahih al-Bukhari, Tarikh al-Tabari, al-Bidaya wa al-Nihaya, Siyar A'lam al-Nubala, Tabaqat Ibn Sa'd, al-Waqidi, al-Baladhuri.
2. Write 12–16 sections of 15–40 s of narration each (about 6–7 min total), in plain modern standard Arabic. Each section after the intro gets a short chapter title.
3. Run `/humanizer:humanizer` on the text (natural narrator voice, no AI tells, facts unchanged). Save to `artifacts/script.json`.

## 3. Narration (Gemini TTS)

- Voice `en-us-arlo`, style `Narration`, through OpenMontage `tools.audio.gemini_tts.GeminiTTS`.
- The user supplies the Google AI Studio key in chat: use it only as `export GEMINI_API_KEY=...` inline. Never write it to a file or commit it.
- Generate one WAV per section with `timeout 150` and retries (`media_prep.sh tts sid "text" out.wav`); a single call can hang for many minutes.
- Copy the WAVs to `hf/assets/audio/<sid>.wav`.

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

- Region plate: Esri World Imagery mosaic rendered to `hf/assets/map/region.jpg` (1920x1080). Khalid used zoom 5.4 centred at 40.6E 28.3N.
- Put each place's pixel coordinates in `PTS`, Arabic name and Hijri year in `LBL`, and points to label on the right in `RIGHT`.
- A map moment in `PLAN` is `("m", [(point, from_point, scale), ...], weight)`: the camera flies in, the route draws, the pin pops, and the label shows only during its own moment.
- The opening "dive" shot (globe to region) is a video in `PLAN` as `("dive", weight)`; its weight must stay below the source length.

## 7. Build (HyperFrames)

`build.py` turns `PLAN` (section → shots with weights) into `hf/index.html` plus the `map` and `subs` sub-compositions:
- Footage clips are `class="clip"` videos on z-index 3 with 0.5 s crossfades and a slow push-in on real footage.
- Chapter cards, the title card, quote cards (`QUOTES`: section, start offset, end offset, text, source) and the closing line.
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
- Sources: Freesound (filter licence CC0; CC-BY is fine with a credit), Pixabay Sound Effects (Pixabay Content License), BBC Sound Effects only for non-commercial use, so avoid it on a monetised channel. Log `id, user, licence, url` for every sound, like the footage.
- Prep each sound with `media_prep.sh amb in.wav hf/assets/amb/<name>.wav <seconds>`: mono→stereo, loops to length, 1.5 s fades, normalised quiet.
- Put them in `AMBIENCE` in build.py: `(name, start_s, duration_s, volume)`. Volume about 0.18–0.30 under narration (ambience around -30 LUFS while the voice is around -16) and 0.4–0.5 where there is no voice (title, gaps, credits). Overlap neighbours by about 1.5 s so the fades cross.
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
