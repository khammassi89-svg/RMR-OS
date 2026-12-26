---
name: documentary-skills
description: Make a long Arabic documentary film on Islamic history (a Companion, a scholar, a battle, a city) for YouTube and TikTok, end to end. Covers a humanized MSA script, Gemini TTS narration (Arlo voice, Narration style), real Pixabay footage for people and animals, Higgsfield Soul stills for places and objects with Ken Burns motion, a satellite map with pins and routes, burned-in subtitles synced by whisper, quote and chapter cards, a source credits roll, a YouTube description, and a 9:16 TikTok cut. Use when the user asks for a documentary, a film about a historical figure, a new episode for the channel, or a vertical version of a film.
---

# Documentary skills

This pipeline made "صلاح الدين الأيوبي · محرّر القدس" (v4, approved by the user, 8 min) and "خالد بن الوليد · سيف الله المسلول" (v3), each as a 16:9 YouTube cut plus a 9:16 TikTok cut.
The settings in section 10 are the approved standard: start every new film from them. Work in an OpenMontage project folder:

```
/home/user/OpenMontage/projects/<slug>/
  artifacts/script.json        sections [{id, title, text}]  (s01..sNN)
  artifacts/word_times.json    whisper word timings (align.py)
  assets/hf_images/            Higgsfield originals (rejected/ for discarded)
  hf/                          HyperFrames project, 16:9 (build.py writes it)
  hf-v/                        9:16 project (build_vertical.py writes it; assets symlinked)
  renders/                     final MP4s
```

Scripts in `scripts/`: `build.py` (the generator), `build_vertical.py`, `tactics.py` (battle maps), `align.py`, `voice_check.py` (narration pauses and gaps), `media_prep.sh`, `tts_batch.py`, `make_map.py`, `make_dive.py`, `stylize_plates.py`, `relief_plates.py`.
Copy them into the project and edit `PTS`, `LBL`, `RIGHT`, `PLAN`, `AMB_SEC`, `QUOTES`, `KINETIC`, the title and closing lines, the references and `tactics.SCENES` for the new subject.
Full working configurations of both films are in `references/saladin/` and `references/khalid/` (build.py, tactics.py, script.json, youtube_description.txt).

## 1. Content and Sharia rules (check every shot against these)

- Never depict God, a Prophet or a Companion: no actor, silhouette, face, hand or back that could be read as one of them.
- People and animals appear only in REAL FILMED stock footage (Pixabay). Never a clip made with AI, even when the creator labels it on Pixabay: the user rejected AI-generated riders and caravans. Before using a clip with people or animals, check (1) its tags for "ai generated", (2) the creator: channels such as Historic_Frames, doktorkleinmusic and RuneSnow post AI work, so skip their clips, and (3) the frames: too-perfect cinematic light, a caravan in a flawless line, frames that barely change, smooth fake dust. When in doubt, reject. Good real sources: drone or handheld clips of camels and horses by ordinary uploaders (e.g. munir92, Irfan_the_unstopable, PhamMinhDuy1, Eaktas06, SkyScapeDrone).
- Footage with people or animals: riders from behind or far away, camel caravans, galloping horses, never a clear face, never a Crusader tabard or banner with a cross. The user wants this real footage in every film, mixed with the map scenes. AI images are for places and objects only.
- Battles themselves (armies fighting, sieges, routs) are always geometric shapes on a tactical map with weapons drawn as shapes too (sabres, arrow volleys, trebuchet stones); see section 6b. No stock footage of soldiers or reenactments fighting.
- A straight sword standing in the ground, or any sword with a crossbar seen upright, reads as a cross: reject such clips. Drawn swords are curved sabres with a small rounded guard.
  Inspect every AI image at full size for people, even tiny figures far away; remove them (regenerate, `cv2.inpaint` TELEA, or crop).
- No modern objects in AI images or footage: pylons, roads, modern buildings, cars, Latin text, crosses, ziggurat-like towers.
- No fire, explosions or burning at moments of death (a Companion's martyrdom, the hero's death). On tactical maps a geometric fire flare may mark a clash between two forces, a siege or a field set alight in the text.
- Armies, battles and sieges are never shown with soldiers, statues, figurines or chess knights. They are shown with geometric shapes on a tactical map (squares attacking circles or triangles, cubes besieged inside walls, fire flaring between them), or a wooden board with plain pieces; see section 6b.
- Places look as they were AT THE TIME of the story: a castle that was new is shown new, intact, with fresh stone. Never use ruins, a castle half fallen, or today's footage of a city (modern Jerusalem, today's Acre walls, ruins of Belvoir) for a place in its own era.
- No crowns, crosses or false religious symbols on any piece, flag or object. Use plain geometric shapes, a plain banner, or at most a simple traditional crown with no symbol on it.
- No gore, no music (not even a soft "nasheed" with instruments or drums). Instead of music, every film gets a quiet bed of natural sounds; see section 7b.
- Use the `islamic-footage-check` skill for a verdict on doubtful clips.
- Quotes come from named sources (Bukhari, Tabari, Ibn Kathir...) and show the source under the quote card. Verify each one against the source text with Firecrawl (search the quote, open the page on shamela.ws, islamweb.net, dorar.net or Arabic Wikisource) before the narration is generated; an unverifiable quote becomes plain narration or is dropped. Keep `artifacts/sources.md` with the URL of each check (at most 20 Firecrawl calls per film).
- **Quran (set by the user, 2026-12-16):** a verse of the Quran is never read by the AI narrator. It is recited by Sheikh Nasser Al-Qatami, Sheikh Maher Al-Muaiqly or Sheikh Muhammad Al-Luhaydan, taken from their own YouTube channels under Creative Commons (user's choice, 2026-12-20), always opened with the Basmala, with the verse text on screen. See section 7c.

## 2. Script

1. Research the life from the classical sources: Sahih al-Bukhari, Tarikh al-Tabari, al-Bidaya wa al-Nihaya, Siyar A'lam al-Nubala, Tabaqat Ibn Sa'd, al-Waqidi, al-Baladhuri.
2. Write 12–16 sections of 15–40 s of narration each (about 6–7 min total), in plain modern standard Arabic. Each section after the intro gets a short chapter title.
3. Run `/humanizer:humanizer` on the text (natural narrator voice, no AI tells, facts unchanged). Save to `artifacts/script.json`.

## 3. Narration (Gemini TTS)

- Voice `en-us-arlo`, style `Narration`, through OpenMontage `tools.audio.gemini_tts.GeminiTTS`.
- The Google AI Studio key is saved, at the user's request, as `GOOGLE_API_KEY` in OpenMontage's `.env`. That file is git-ignored: never print the key in chat, copy it elsewhere or commit it. If the user gives a new key, replace that line.
- **Cost rule (set by the user):** before ANY text-to-speech call (a whole film, one section or a retake), run `python tts_batch.py` without flags. It counts the text tokens with the free countTokens API and prints the request count, the text tokens, the estimated minutes of audio and the cost: paid tier for gemini-3.8-flash-tts is $0.50 per 1M text tokens and $9 per 1M audio tokens (25 tokens per second of audio) through 2026-12-31, doubling from 2027-01-01; the free tier is $0.
  - Worst case (every retry used, x3) **under $0.50**: go ahead without asking; the script generates at once. Tell the user the amount in the next message.
  - Worst case **$0.50 or more**: show the user the amount and wait for their explicit approval, then run `python tts_batch.py --approved`.
  - Count every TTS call in the same film together: once the film's total reaches $0.50, each further call needs approval. A different voice or model needs a new estimate.
  - For a single section with `media_prep.sh tts`, estimate the same way (text tokens + 25 audio tokens per second) and apply the same rule.
- The free AI Studio tier allows only 10 TTS requests a day. Once it is used up, the SDK retries silently and looks like a hang (a 429 with "retry in Nh"). Check the quota with one curl before a long run.
- So use `tts_batch.py`: it sends 3 sections per request (5 requests for 15 sections), aligns each group with whisper and cuts it back into `hf/assets/audio/<sid>.wav` at the section boundaries. It can be run again: finished groups are skipped, and it stops cleanly on a 429.
- **Daily limit (2026-12-23):** the paid Tier 1 key allows 100 TTS requests a day for this model, reset at about 11:00 Mecca. Over the limit the SDK retries the 429 silently (it looks like a hang, and each retry counts), so `tts_batch.py` stops on the first timeout: check with one curl, then wait for the reset and do the work that needs no voice.
- For one section on its own: `media_prep.sh tts sid "text" out.wav` (`timeout 150` with retries).

## 4. Real footage (Pixabay)

- Search the Pixabay API (key `PIXABAY_API_KEY`, in the environment or OpenMontage `.env`) with `scripts/pixabay_search.py` (it calls curl: Pixabay refuses Python urllib with 403) for camels, horses, deserts, dust, dunes, ruins, mosques from afar, worshippers from afar, battlefields without crosses.
- Keep a TSV of `id, user, tags, url` for every clip you use; the credits read it. Flag clips the creator marked as AI-generated.
- Prep: `media_prep.sh grade in.mp4 hf/assets/video/p<id>.mp4 [start]` (10 s, 1080p, warm grade, audio removed).
- Watch for nearly black clips, modern details and hands; reject them.
- **Full-size check before the build (lesson from film 20):** thumbnails hide villages, parked cars, pylons, lighthouses, contrails and temples on summits. After grading, look at one frame of every clip at 960 px wide or more, and replace or crop anything modern. If a bad shot is found after the render, swap the clip and run `scripts/patch_render.py`: it re-renders only the affected seconds.
- Fast start: `scripts/pixabay_sheet.py out.jpg 4 "query" …` makes one contact sheet of clips new to the channel and logs their URLs in `artifacts/seen.tsv`; after the build, `scripts/gen_pub.py` writes the YouTube description and publish.json from `artifacts/pub_cfg.json`.
- Good queries: `horseman desert`, `arabian horse`, `bedouin`, `caravan desert`, `horses galloping`, `burning grass`. Look at 3 frames of each candidate (tiny preview) before downloading.

**Drone nature footage (set by the user, 2026-12-16).** Every film mixes in real aerial and nature shots, so the eye gets a beautiful breather and a 7-minute film never feels long:
- 8–12 real drone or nature clips per film (at least 75% new to the channel, section 4b), 3–5 s each: at the opening, at most chapter starts, behind quote and Quran cards, and every 45–60 s where the narration reflects rather than tells events.
- Queries: `drone desert`, `aerial sand dunes`, `desert sunset aerial`, `drone oasis palm`, `aerial mountains`, `aerial canyon`, `drone coast cliffs`, `aerial sea waves`, `clouds timelapse`, `starry sky timelapse`, `aerial river valley`, `drone wadi`, `aerial green valley`, `waterfall drone`. Prefer the landscapes of the story's region (Arabian deserts and mountains, Levant hills, Iraq's rivers, the Red Sea and Mediterranean coasts); a general landscape is fine for a reflective line but is never presented as a named place.
- Real filmed only, same checks as above (tags, creator, three frames). Reject roads, cars, buildings, wind turbines, power lines, boats with engines, people, crosses and any modern trace; crop a small one away only if the rest of the frame is clean.
- Prep with `media_prep.sh grade` like the other clips (the warm grade keeps them in the film's look), log them in the Pixabay TSV and credit them like the other clips.

**Freepik stock through the Magnific connector (added by the user, 2026-12-16).** A second source of real footage and photos, strong for 4K drone and landscape clips:
- `stock_search` with `content_type: "video"` (or `"photo"`), `license: "free"`, `ai_generated: "excluded"`; then `stock_download` (`type: "video"`, `max_bytes: 80000000`) gives a signed URL; curl it (hosts videocdn.cdnpk.net and img.magnific.com are allowed) into `assets/freepik/`. Free-license items download at no cost on the user's free plan; never take a `premium: true` item.
- Same checks as Pixabay: three frames, no people up close, no modern traces, no crosses; real filmed only.
- Log `id, author, title, url` in `artifacts/freepik.tsv`. The Freepik free license requires attribution, so the credits list them (section 9).
- Pixabay stays the first source for people and animals; Freepik is best for drone landscapes, skies, seas and Islamic architecture from afar.

- **YouTube Creative Commons footage (allowed by the user, 2026-12-20):** besides Pixabay and Freepik, a clip may come from a YouTube video published under **Creative Commons CC BY** (CC-filtered search: `https://www.youtube.com/results?search_query=<words>&sp=EgIwAQ%253D%253D`, scraped with Firecrawl). Only from the channel that filmed it (a CC label on a re-upload is worthless), only nature, landscapes, drone shots, cities from afar, animals; the same content checks as any clip (no people up close, nothing modern in a historical scene, no logos or burned-in text or watermarks). Download it through Firecrawl (formats ["file"] or the video URL it returns), strip its audio (never its music), log `id, channel, title, url, licence` in `artifacts/youtube_cc.tsv`, credit it under **لقطات الفيديو الحقيقية** as "<channel> — YouTube (CC BY)" and give the link in the YouTube description.

## 4b. Variety across films: no repeated scenes (user rule, 2026-12-18)
The user saw the same drone and nature clips in film after film: 160 clip placements in the first 8 films used only 58 different clips, and one desert clip was in 7 films. Viewers feel they are watching one film with a new narration. From now on:
- **New clips first; old clips at most 25% (user rules 2026-12-18 and 2026-12-19).** Every Pixabay and Freepik clip id goes in the ledger `films/automation/footage_used.tsv`. As the channel grows, new matching clips get scarce, so a film may reuse clips from earlier films, under these limits:
  - at most 25% of the film's distinct real clips (e.g. 4 of 16); the other 75% or more are new to the channel;
  - never a clip from the previous 3 films (so neighbouring films never look alike), and never a clip that is already in 3 films;
  - chosen with care: the clip must show this story's own place, season and mood (an Iraqi marsh for a Kufa story, not a Hijaz desert), prefer the clips used least and in the oldest films, and never put an old clip at the opening or the closing shot;
  - name every reused clip and the film it came from in the report.
  Before the build, run `python .claude/skills/documentary-skills/scripts/footage_check.py check hf/../build.py artifacts/pixabay.tsv artifacts/freepik.tsv --film <library number>`. It must print OK.
- **Each real clip once per film.** No clip appears twice in the same film, not even from another in-point. Each AI still at most twice in a film, and never one made for another film.
- **Search the story's own places, not generic "drone desert".** Use the region and the season of the story: Iraq's Tigris and Euphrates, palm groves and marshes for Kufa or Baghdad; the Hijaz lava fields and mountains for Madinah; the Levant's olive hills and the Golan; the Nile and the delta for Egypt; Andalusian hills and rivers; Central Asian steppe; the Mediterranean and Red Sea coasts. Vary the queries: river, marsh, reeds, palm grove, wadi in flood, lava field, volcanic crater, olive grove, wheat field, mountain pass, steppe, snow, rain on sand, fog, storm clouds, night sky, sunrise timelapse, sea cliffs, harbour from afar, old stone walls, ancient ruins, wells, springs.
- **Mix kinds of picture, never three of a kind in a row.** At least 14 distinct real clips per film from at least 4 kinds (aerial landscape, ground-level nature, water, sky and weather, ruins and old architecture, animals filmed for real). Never more than 2 consecutive shots of the same kind (drone after drone after drone).
- **Use every allowed motion skill, at least 3 kinds besides footage in each film:**
  - `maps-and-data-motion`: satellite flyover between two places, route map, count-up statistic (an army's size, years of a reign, the number of hadith narrated), versus timeline;
  - `hyperframes-registry`: kinetic type for quotes and names, parallax depth on stills, slow light and dust overlays, clean title and chapter transitions (never music-like flashes during a recitation);
  - real photos of manuscripts, coins, inscriptions, mosques and archaeological sites from Wikimedia Commons (public domain or CC, credited), moved with a Ken Burns push;
  - Freepik free-license photos and Magnific free stills of places and objects, each film with its own set;
  - the wooden-board and tactical-map scenes (section 6b) wherever a battle or a siege is told.
- The content and Sharia rules (section 1) still win over variety: no people in AI images, no crosses or modern objects, real footage only for people and animals.
- After publishing, add the film to the ledger: `python .claude/skills/documentary-skills/scripts/footage_check.py add <film_no> <slug> artifacts/pixabay.tsv artifacts/freepik.tsv`, then commit the ledger.

## 5. AI stills of places and objects (Higgsfield)

- **Model (set by the user, 2026-12-16): Higgsfield Soul 2.0, `model: "soul_2"`, `quality: "2k"`, `aspect_ratio: "16:9"`** (9:16 for vertical-only shots). `soul_location` only if Soul 2.0 cannot make a place after two tries.
- **Fully automatic, no free-generation step (set by the user, 2026-12-16).** The plan's unlimited models and free generations are refused from Claude Code, where the agent runs, and the user does not want a manual chat step. Every still is made with Soul 2.0 at 2k on credits (0.12 each, 3–4 credits a film).
- **Allowed Higgsfield spending (at most 15 credits a film), nothing else:** Soul 2.0 stills, `nano_banana_2` map restyles (section 6), Epidemic Sound downloads for the ambience. Never generate music, audio or video with Higgsfield (no ElevenLabs Music, no Seedance, no Kling, no Veo): the films have no music, and video models cost 24–36 credits a clip.
- **Order of sources for stills (set by the user, 2026-12-16): Higgsfield is the LAST resort.** 1) Magnific free images; 2) Freepik free-license photos (Magnific `stock_search`) and Pixabay photos; 3) public-domain or CC0/CC-BY photos from Wikimedia Commons found with Firecrawl (licence logged and credited); 4) only then Soul 2.0 on Higgsfield, for a hero shot no other source can give. **Higgsfield cap: 15 credits per film in total, map restyles included.** Map restyles come first from that budget (`nano_banana_2` at 2k, 2 credits each, at most 5 plates); whatever is left may go to Soul 2.0 stills (0.12 each).
- **Magnific (added by the user, 2026-12-16).** The Magnific connector's free plan gives 20 free images a day (reset 00:00 UTC; `account_balance` shows `usesLeft`). Use `images_generate` with `mode: "auto"`, `aspectRatio: "16:9"`, the same prompt rules as below; `creations_wait`, then curl the result URL (host pikaso.cdnpk.net) into `assets/hf_images/mg_<name>.png`. Free output is 1280x720: use these for shots that hold still or move gently (`media_prep.sh still` with a slow push, scale at most 1.06), for quote and Quran card backgrounds, and for 9:16 crops. For a wide push-in, use real footage or a Freepik/Pixabay photo; Soul 2.0 only as the last resort above. Never use a paid Magnific tool (upscale, video, audio, music): the plan is free and the films have no music. Do not pass `resolution` (2k/4k on the free plan is refused).
- **If Higgsfield cannot pay (balance under 20, a refusal for credits, or no connector), the film goes on:** Magnific free images for all stills, then Freepik free-license photos, Pixabay photos, and public-domain or CC0/CC-BY photos from Wikimedia Commons found with Firecrawl (licence logged and credited). Map plates then keep the Esri imagery with `stylize_plates.py`. See AGENT.md section 1.
- Flow (Higgsfield): `generate_image_batch` (up to 8 jobs, `use_unlim: false`) → `jobs_wait` → curl each `result_url` into `assets/hf_images/<name>.png`.
- Prompt: the place in its year ("Tikrit citadel in the year 1138", "Kerak castle in 1180"), "newly built, fresh stone, intact walls, no ruins, no damage", period-accurate architecture (square Syrian minarets, no Ottoman pencil minarets, no pagoda-like domes, no bell towers), cinematic natural light, and "completely deserted, absolutely no people, no human figures, no silhouettes, no crowds, no animals, no boats, no flags, no crosses, no text, no modern objects". Generate one image per place named in the script, plus the deserts and landscapes of the route (Sinai, the Jordan ford, the Hattin hills).
- Models still add tiny figures on cliff tops and shorelines, flags or lamp posts, rope barriers and paving, and ruined walls. Check every image at full size: regenerate, or clone a patch over a small figure with a feathered mask (better than inpaint over detailed texture), or crop.
- In the Khalid v3 round 5 of 12 `soul_location` images still had a person (in reeds, sitting in a desert, walking on a path) or looked modern or ruined. Look at each image in two halves at 1024 px wide and zoom on anything dark and upright; clone a neighbouring patch over a small figure (`np.roll` of the image by 60–160 px, feathered mask) and check the result at 2x.
- Review each image (step 1) before using it. Then `.venv/bin/python kenburns.py in.png hf/assets/video/ai_<name>.mp4 in|out|left|right` for a 10 s Ken Burns clip (much faster than `media_prep.sh still`, no jitter).
- Soul 2.0 often adds people, crosses, cars or lamp posts (9 of 12 stills rejected on 2026-12-23). One `nano_banana_2` 2k image asked for as a "2x2 grid of four separate film stills" (2 credits) gives four clean 1376x768 stills: crop them apart.

## 6. Map

- Region plate: `make_map.py` renders an Esri World Imagery mosaic to `hf/assets/map/region.jpg` (1920x1080) at any fractional zoom, and writes the pixel position of every place to `artifacts/map_points.json` (build.py loads it into `PTS`). Khalid used zoom 5.4 centred at 40.6E 28.3N; Saladin used 6.9 at 37.0E 33.0N.
- `make_dive.py` makes `hf/assets/map/dive.mp4` (8 s, globe to region): each level is rendered at zoom+1 at 3840x2160, so the zoom stays sharp, and the last frame matches region.jpg exactly. Start at zoom 2.95 or closer: below that a 1920-wide view repeats the world and shows grey bars at the poles.
- Put each place's pixel coordinates in `PTS`, Arabic name and Hijri year in `LBL`, and points to label on the right in `RIGHT`.
- A map moment in `PLAN` is `("m", [(point, from_point, scale), ...], weight)`: the camera flies in, the route draws, the pin pops, and the label shows only during its own moment.
- The opening "dive" shot (globe to region) is a video in `PLAN` as `("dive", weight)`; its weight must stay below the source length.

**AI-restyled map plates (set by the user, 2026-12-16).** The Esri mosaic looks dated and soft under the labels, so every map plate is re-rendered with AI before the build. A map is an object, so this is allowed. The Esri plate stays the geographic truth: the AI image is a restyle of it, so every pin, route and label keeps its pixel position.
1. Make the Esri plates as usual (`make_map.py`, `tactics.plates()`, `relief_plates.py`).
2. Upload each plate to Higgsfield (`media_upload`, PUT with `If-None-Match: *`, `media_confirm`); for a tactical plate that was already styled, upload its `_raw.jpg`.
3. `generate_image` with `model: "nano_banana_2"`, `resolution: "2k"` for every plate (2 credits each; the 15-credit Higgsfield cap per film leaves no room for 4k), the plate's aspect ratio (`16:9`, or `9:16` for `_v` plates), `use_unlim: false`, the plate as `image_references`, and this prompt: "Re-render this exact satellite map … as an ultra-sharp, high-detail cinematic documentary map plate. Keep every coastline, sea, gulf, river, mountain range and the framing EXACTLY in the same position and shape as the reference image; do not move, crop, rotate or redraw the geography. Style: crisp natural satellite relief, warm golden desert tones, clear mountain shading, deep teal seas with subtle depth, gentle vignette, clean so white labels on top stay clearly legible. Absolutely no text, no labels, no borders, no roads, no cities, no lights, no grid lines, no compass, no modern objects, no people, no symbols."
4. Download it and run `python scripts/ai_map_plate.py <plate> <ai.png> [--keep-4k]`. It passes only if the geography lines up (shift under 3 px, water IoU ≥ 0.90 or gradient correlation ≥ 0.35), then installs the AI plate in place and keeps the original as `<name>.esri.jpg`. Look at `<name>.check.jpg` (the old coastline in red over the new plate). On FAIL, generate again once; if it fails twice, keep the Esri plate for that shot.
5. `stylize_plates.py` skips plates that have a `.esri.jpg` backup, so the AI plates stay sharp.
- Saving credits: render each tactical plate as one 1920x1920 square, restyle it once at 1:1, and cut both the 16:9 and the 9:16 plate from it (`references/suleiman/crop.py`, 2 credits a scene instead of 4).
- Tested on the Khalid region plate: 5504x3072, water IoU 0.97, shift 0.8 px; labels read clearly.
- The dive ends on the Esri frame; its 0.9 s crossfade into the region shot hides the change of style.
- Credits: "الخرائط: Esri, Maxar, Earthstar Geographics، مُحسَّنة بالذكاء الاصطناعي". Do not name the model.

## 6b. Battles, armies and sieges: tactical maps and wooden boards

Applies to every film from now on and to any scene not yet rendered. Battle footage of horsemen or crowds is replaced by two kinds of shot:

**1. Tactical map (`tactics.py`, shot `("tac", scene, weight)` in `PLAN`).** The main way to show any army or living group. A close Esri satellite plate with geometric shapes that move, attack, besiege, burn and scatter in step with the narration.
- Each side has its own shape, so the story reads from the shapes alone:

  | Side | Colour | Shape |
  |---|---|---|
  | `a` the hero's army | gold | squares (cubes when it is the garrison under siege) |
  | `b` the opponent | slate | circles (triangles `"tri"` for raiders) |
  | `c` a third power | green | triangles |
  | `n` neutral: caravans, pilgrims, cities not yet joined | sand | diamonds |

- Elements: `unit` (a formation of 6 small shapes; it stretches as it marches and can `scatter` when routed), `cubes` (isometric cubes for a besieged garrison), `clash` (a geometric fire flare with sparks between two forces, and the camera shakes), `fire` (small flickering flames, e.g. grass set alight around a camp), `ship` (plain hull and sail), `caravan` (a line of diamonds), `zone` (a shaded territory, e.g. a coast given by treaty), `arrow`, `ring`, `castle`, `walls`, `flag` (plain banner), `well`, `label`.
- Never a cross, crown, crescent, face or animal on a symbol. A clash or fire is never placed at a death moment.
- Weapons as shapes (v3, `EXTRA` in tactics.py): `swords (lon, lat[, size])` two curved sabres that strike three times with sparks and a camera shake at a hand-to-hand clash; `volley (lon0, lat0, lon1, lat1, side[, n])` arrows flying on a high arc, in two waves; `stones (lon0, lat0, lon1, lat1, side[, n])` a geometric trebuchet that swings and hurls stones at a wall, with dust and debris at each impact. Each has its own synced sound (fx_sword, fx_arrows, fx_stone).
- Actions as fractions of the shot: `show`, `move`, `fade`, `side` (a city changes hands; the castle pulses), `fall` (a banner falls), `scatter` (a routed formation breaks apart).
- Use one wherever the narration has armies or people in motion: two armies meeting, campaigns (numbered arrows 1-2-3), a city entered, cities joined one by one (castle turns gold), raids on caravans, ships chased at sea, sieges with fire, a rout, a truce map. Keep a title with the Hijri year and a legend with the shape icons.
- Zoom: about 12–13 for a field battle, 14.5 for a walled city, 9–10 for a coastal campaign, 7–7.5 for a regional campaign. Keep labels out of the bottom 200 px (subtitles); show a low label late if it would sit there.
- `tac_events(scene, dur)` returns the times of each clash, fire, march and city change; build.py lays spot sound effects on them (section 7b).
- build.py writes one `compositions/tacN.html` per shot; build_vertical.py rebuilds them at 1080x1920.
- Saladin scenes: `intro_lake`, `egypt_campaigns`, `cairo_entry`, `unification`, `karak_raids`, `hattin_march`, `hattin_battle`, `quds_siege`, `acre_arsuf`, `ramla_truce`.

**Word-cued actions (Khalid v3).** An act's time may be a word from the narration instead of a fraction: `("@word[#n][+sec]", "move", id, lon, lat)`. build.py resolves it against word_times for that shot, so each move, clash or volley lands on its word, and warns when a cue falls outside the shot. Prefer cues for every story beat; use fractions only for the opening set-up.
- Element ids in a scene must not match ids in the main page (the kinetic callouts are `kin0..`, quotes `q0..`, flashes `fl0..`, clips `v00..`). A clash hides the element (the Yarmouk kardus first vanished this way).
- Companion films: never a `clash` (fire) anywhere; use `swords` and `volley`. A martyrdom is shown only as a banner that falls (`fall`) and is raised again by the next commander (`show` a new flag), with no sound.
- The hero can be on the "wrong" side early in his life (Khalid at Uhud with Quraysh): keep gold = the Muslims throughout and name him in the legend of the other side.
- Plates: run `stylize_plates.py` after the plates exist (and again after build_vertical makes the `_v` plates): a light blur, lower saturation and a warm tint, so modern detail recedes. Over a modern city (Madinah, Riyadh) build the plate from Esri World Shaded Relief with `relief_plates.py`: terrain only, no roads or buildings.
- Khalid scenes: `uhud`, `mutah`, `yamama`, `iraq`, `desert`, `sham`, `yarmouk`.

**2. Wooden war boards (Higgsfield stills, Ken Burns).** These are cutaways between the map shots: a campaign table with a carved relief of the terrain, a city wall model ringed with plain blocks, a chess-like grid with only towers, cylinders and cubes.
- Prompt: "plain unpainted wooden rectangular blocks in two tones, small plain wooden castle towers, plain cloth banners with no emblem" plus "absolutely no people, no hands, no human or animal figures, no chess knights, no horse heads, no kings or queens, no crowns, no crosses, no religious symbols, no text, no flames, no candles".
- Review: models often slip in a hand or shadow of fingers, a knight-like piece, tiny figurines, pseudo-writing on a parchment map, or a burning figure. Reject or crop these. Faint carved marks on blocks are fine if they cannot be read as faces.
- Boards are cutaways only; the shapes-on-a-map scenes carry the story.

**Sync rule: the picture never runs ahead of the voice.** Pin every place, battle, map and story beat to its word: in `PLAN` a shot may end with `"@word"` (or `"@word#n"` for the nth match) and build.py starts it 0.25 s before that word is spoken; shots between pins share the time by weight. A map label, a city image or a battle must not appear before the narrator names it. build.py warns on shots under 2.2 s and stops if a clip is longer than its source: then add a pinned shot in the gap.

**3. Attention-grabbing motion.** Every film also gets: kinetic callouts (`KINETIC` in build.py: a year or number stamps onto the screen on its cue word, e.g. "٥٨٣هـ · حطين", "٤٧ درهمًا"; placed low during a tactical scene), a warm flash and a wind gust at each chapter start, and a varied camera move on every shot (zoom in, zoom out, pan left/right, rise) on top of the Ken Burns.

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
python voice_check.py    # narration flow: exit 1 on a mid-sentence pause > 0.9 s, missing words, clipping
                         # pause -> voice_check.py --fix, then align.py again; "words" -> re-voice that section
python build.py
cd hf && export CHROME=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome HYPERFRAMES_PUPPETEER_CORE=$(npm root -g)/puppeteer-core   # npm i -g puppeteer-core if missing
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
- Simplest: put the raw files in `assets/sfx/` and map each section to beds in `AMB_SEC` (`"s08": [("wind_heavy", 0.20), ("crickets", 0.16)]`). build.py cuts, loops, fades and normalises them to each section's real length when it builds. The older manual route is `AMBIENCE`: `(name, start_s, duration_s, volume)`. Keep it low: about 0.08–0.15 under narration and about 0.2 where there is no voice (title, credits); spot effects 0.10–0.20. The user found 0.22–0.34 far too loud. Overlap neighbours by about 1.5 s so the fades cross.
- Spot effects synced to the picture (natural sounds only): a fire flare at each clash, burning crackle for a fire, a distant stampede of hooves when an army marches (a sound, never a picture of horses), heavy stone at a city's fall, a wind gust at each chapter change. build.py takes the times from `tactics.tac_events()` and the chapter starts (`FX`, `SFX_EV`), at 0.10–0.20.
- Listen to the mix. The voice must stay clear, so if a word is masked, lower that bed.
- Keep a log of each sound in `artifacts/sfx.tsv`, but do not list sounds in the credits. The warning line says "الفيلم بلا موسيقى؛ الخلفية أصوات طبيعية فقط."

## 7c. Quran recitation (set by the user, 2026-12-16)

When the script quotes the Quran, the verse is heard in a real recitation, never in the AI voice:
- **Reciters (set by the user, 2026-12-20, after YouTube Content ID claims on al-Minshawi and Dibirov):** Sheikh Nasser Al-Qatami (`--reciter qatami`, channel @Alqtami), Sheikh Maher Al-Muaiqly (`--reciter muaiqly`, @almuaiqly10) and Sheikh Muhammad Al-Luhaydan (`--reciter luhaydan`, @Alluhaydan). Only these three, and only from their **own official YouTube channels**, only videos published there under **Creative Commons (CC BY)**. Rotate the three across films (all three Basmala clips exist in `films/quran_cc/basmala/`). Never a re-upload by another channel (a CC label there is worthless), and no longer way2quran.com: al-Minshawi, Dibirov and Mossad are retired for new films (their code paths stay only to rebuild older films).
- **Update 2026-12-20 (after review):** @almuaiqly10 is NOT Sheikh Al-Muaiqly's official channel, so Al-Muaiqly is not used until an official CC source is found (the Aisha film was re-cut with Al-Qatami). Al-Luhaydan's official channel has few CC recordings. In practice: Al-Qatami first (`--reciter qatami`, full CC BY murattal on @Alqtami), Al-Luhaydan only if the exact verse is on his channel under CC.
- **Reciters and claims (the user's rules, 2026-12-23):** the reciters are Sheikh Nasser Al-Qatami (`--reciter qatami`, @Alqtami), Sheikh Muhammad Al-Luhaydan (`luhaydan`, @Alluhaydan, only if the exact verse is on his official channel under CC BY) and Sheikh Islam Sobhi (`sobhi`, @islam_sobhi, official verified channel, CC BY). Al-Muaiqly is not used. Rotate them from film to film to avoid repetition: take the reciter used least recently (see films/LIBRARY.md) whose official channel has the verse under CC BY, and fall back to the next one when it is missing. For Islam Sobhi, cut his Basmala from the start of a surah on his own channel and save it as films/quran_cc/basmala/sobhi.wav the first time. **Blocklist:** films/automation/recitation_blocklist.tsv lists source videos that drew a copyright (Content ID) claim; no recitation from a listed video is ever used again (quran_clip.py refuses it), but other videos from the same reciter's channel stay allowed until one of them draws a claim too. When the user reports a claim, add a row (reciter, video id, surah, film, date, reason) and push. Already published films are never changed.
- **Islam Sobhi first (the user's rule, 2026-12-24):** Al-Luhaydan voiced 7 films in a row. From now on, for every new film or re-cut, first look for the verse on Islam Sobhi's official channel (@islam_sobhi, CC BY, not on the blocklist); use him whenever the exact verse is there (cut his Basmala into films/quran_cc/basmala/sobhi.wav on first use). Only if it is not there, take the reciter used least recently, and never the same reciter more than 2 films in a row when another one has the verse. Say in the report where you looked for Sobhi when he was not used.
- **Al-Qatami stopped for new films (the user's rule, 2026-12-24):** three Content ID claims on his Ramadan 1440 recordings (Al-Baqarah, Al-Anfal, Al-Ma'idah). New films and re-cuts use Islam Sobhi (first) or Al-Luhaydan only. Films already scheduled with Al-Qatami stay as they are unless one draws a claim before it is published; then it is re-voiced like film 35.
- **Three more reciters (the user's choice, 2026-12-25):** Fahad Aziz Niazi (`niazi`, @fahadazizniazi, Bahrain; his channel says all videos are free to use, videos marked CC BY), Rizgar Kurdy (`rizgar`, @rizgarkurdy, official channel, CC BY) and Mustafa Allahony (`allahony`, only the verified personal channel @allahony, UClgA0gjcNx2x4qsMs1kePHQ, 101K; NOT «قناة الشيخ مصطفى اللاهوني الرسمية» UCe2N75L-74xsbV6RDW1H-6Q, unverified). Order: Al-Luhaydan first; when the verse is not on his channel, the fallbacks are Obada, Al-Sayed, Niazi, Rizgar, Allahony (least recently used first). Check the CC licence line on the exact video, as always. **Narrator Basmala (the user's rule, 2026-12-25):** when the reciter has no recorded Basmala (no films/quran_cc/basmala/<key>.wav and none audible at the head of his surah), quran_clip.py uses films/quran_cc/basmala/narrator.wav: the narrator says «بسم الله الرحمن الرحيم» in the channel voice, then the reciter's verses start. The verses themselves are always the reciter's, never the narrator's.
- **Al-Luhaydan first (2026-12-25):** Islam Sobhi stopped (claims on Al-Baqarah and Al-Kahf). Use Al-Luhaydan whenever the verse is on his official CC channel; Obada and Al-Sayed only when it is not.
- **Reciters from 2026-12-25 (the user's choice):** four reciters, all from their own official YouTube channels under CC BY: Islam Sobhi (@islam_sobhi; only Al-Baqarah and Al-Kahf are CC there), Muhammad Al-Luhaydan (@Alluhaydan), Mohamed Obada (@mohoobada, --reciter obada) and Ahmed Al-Sayed (@alsayyed_ah, --reciter alsayed). Rotate them: Sobhi when the verse is in his CC surahs, otherwise the one used least recently that has the exact verse; never the same reciter more than 2 films in a row when another has it. Check each source video's licence line («Creative Commons Attribution license (reuse allowed)») on its page before using it, and the blocklist. For Obada and Al-Sayed, cut their Basmala the first time into films/quran_cc/basmala/<key>.wav. Credits: «تلاوة الشيخ محمد عبادة (CC BY)» / «تلاوة الشيخ أحمد السيد (CC BY)» with «القناة الرسمية: youtube.com/@…».
- **Finding the verses:** search YouTube with the Creative Commons filter, e.g. scrape `https://www.youtube.com/results?search_query=<reciter name> سورة <surah>&sp=EgIwAQ%253D%253D` with Firecrawl. Every result there is CC; keep only results whose channel is the reciter's own channel above. Prefer a passage that holds the verse clearly (his murattal "المصحف المرتل" or a short prayer clip). Fetch the audio with Firecrawl (`firecrawl_scrape` on the watch URL, `formats: ["audio"]`), then curl the signed MP3 URL it returns (storage.googleapis.com) into `artifacts/quran/src_<id>.mp3`. Log `video id, channel, title, licence CC BY, url` in `artifacts/quran/sources.tsv`. These calls count toward the 20 Firecrawl calls per film.
- **Al-Qatami's Basmala** comes from his Surah Al-Asr (المصحف المرئي 1438هـ, https://www.youtube.com/watch?v=3tE-QnhutNA), chosen by the user.
- **Basmala first:** every recitation opens with «بسم الله الرحمن الرحيم» in the same reciter's voice, then the verses. Prayer recordings say the Basmala silently, so the Basmala comes from `films/quran_cc/basmala/<reciter>.wav` in the repository (cut once from his CC murattal; see `films/quran_cc/README.md`). The only exception is Surah At-Tawbah (9), which has no Basmala; the script handles it.
- **Cutting:** `python scripts/quran_clip.py --surah 8 --from 9 --to 10 --reciter luhaydan --source-mp3 artifacts/quran/src_<id>.mp3 --source-url https://www.youtube.com/watch?v=<id> --basmala-wav <repo>/films/quran_cc/basmala/luhaydan.wav --out hf/assets/audio/s05q.wav --json artifacts/quran/s05q.json`. It finds the verses with whisper against the Uthmani text, cuts from the verse start to the pause before the next verse, puts the reciter's Basmala in front, and normalises to −16 LUFS. Prayer recordings carry mosque reverb and sometimes the congregation's «آمين» or a cough: listen to the clip and pick another passage if anything but the reciter is heard. Check `matched_words` (at least half of the verse words) and listen to the start and end; whisper misspells the recitation, so judge by the clip itself.
- **Check every recitation cut before the build (mandatory, 2026-12-23):** `python scripts/recite_check.py hf/assets/audio/sNNq.wav artifacts/quran/src_<id>.mp3` finds the clip inside the source recording and prints the source words around both cuts. The clip must start in the pause before the first word and end in the pause after the last word. Films 27 and 28 first lost «وإمّا», «الخائنين» and «الصابرين» because the whisper match missed those words; `matched_words` lower than the verse's word count is the warning sign. If a cut is wrong, read the pauses from the energy and pass them by hand: `quran_clip.py … --exact START END` (seconds in the source).
- **In the film:** a recitation is its own section in `script.json`, placed right after the narrator's lead-in ("قال الله تعالى في سورة الأنفال:"):
  `{"id": "s05q", "kind": "quran", "title": "", "text": "", "quran": "artifacts/quran/s05q.json"}`
  - `tts_batch.py` skips it, `align.py` gives it no subtitles, and build.py (from `scripts/build.py` or `references/abu-bakr/build.py`) shows a verse card for its whole length: the Basmala line, the verses with their numbers ﴿٩﴾, then "سورة الأنفال: ٩ · تلاوة الشيخ ناصر القطامي".
  - **Background (set by the user, 2026-12-20):** the verse card sits over a **drone nature shot**: mountains, seas, forests, lakes, valleys, clouds over peaks (like the user's reference reel). Give the section a `PLAN` entry of 2–3 such clips of 12–20 s with slow movement (Pixabay "aerial mountains", "drone sea waves", "aerial forest", "drone mountain lake"; or CC BY YouTube footage, section 4), no people, no roads, no buildings, no boats, and not from the previous 3 films. The card's shade under a recitation is lighter (`.quran .q-shade`, 0.42) so the landscape shows; check in a snapshot that the verse stays readable on bright snow or sky. No maps, battles, kinetic callouts, flashes or sound effects during a recitation.
  - **«صدق الله العظيم» after every recitation (set by the user, 2026-12-20):** when the verses end, the narrator says «صدق الله العظيم» softly, then the narration goes on. `quran_clip.py` appends it by itself (0.8 s silence, then `films/quran_cc/sadaqa.wav`: the channel voice, Gemini TTS en-us-arlo, style "Reverent, humble and soft, slow and calm"), and writes `sadaqa_start` in the JSON; build.py fades the verse card out just before it, over the same nature shot. Never generate it again per film; never leave it out (`--no-sadaqa` only to rebuild an older film).
  - **Absolute silence around the reciter (set by the user):** no ambience, no wind, no spot effect, no gust, no footage sound, nothing but the recitation, from 0.6 s before the Basmala to 0.4 s after the last verse. Leave the section out of `AMB_SEC` and `SFX_EV`. build.py's "Quran guard" also cuts or moves any ambience or effect that would touch a recitation, then stops the build if one still overlaps; its log line "quran guard: … are silent apart from the reciter" must appear in every film with a recitation.
- Keep recitations short: one to three verses, 10–40 s, at most two or three in a film. Quote the verse exactly as the recitation; never a translation or paraphrase as if it were the Quran.
- The Short and the TikTok cut keep the recitation whole if they include it; never cut a verse in the middle.
- **Credits (set by the user; CC BY requires attribution; official channel added 2026-12-20 for transparency):** the closing credits always get a section **التلاوة** naming each reciter heard with the licence and, on the next line, his official YouTube channel: "تلاوة الشيخ ناصر القطامي (CC BY)" / "القناة الرسمية: youtube.com/@Alqtami"; "تلاوة الشيخ ماهر المعيقلي (CC BY)" / "القناة الرسمية: youtube.com/@almuaiqly10"; "تلاوة الشيخ محمد اللحيدان (CC BY)" / "القناة الرسمية: youtube.com/@Alluhaydan" (the channel line in the Latin credit font, like a URL). The YouTube description repeats the reciter line, the official channel link (https://www.youtube.com/@…) and the link of each source video (the CC BY attribution); Facebook and TikTok texts name the reciter and his channel. YouTube may flag a recitation through Content ID; if a claim appears, note it in the report.

## 8. Vertical cut for TikTok, Shorts and Reels

`python build_vertical.py` runs build.py, then writes `hf-v/` at 1080x1920:
- Footage is centre-cropped, unless `artifacts/focus.json` gives the clip a subject centre (0..1).
- The map plate is scaled to fill the height and the camera is recentred, with labels above their pins.
- The chapter card sits in the upper third, quotes and the title are narrower, and the credits use the full width.
- Subtitles sit 560 px above the bottom, clear of the TikTok UI, at 54 px.

Run check, snapshot and render the same way in `hf-v/`. Keep the full length (TikTok allows 10 min); short clips of 60–90 s per chapter also work well as teasers.

## 9. Credits and publishing

Credits sections (Arabic):
- **التعليق الصوتي:** only "صوت مولَّد بالذكاء الاصطناعي". Do not name the voice or the tool.
- **المراجع التاريخية:** list the references.
- **لقطات الفيديو الحقيقية:** Pixabay Content License, then "user — Pixabay #id" for every clip. Only filmed clips: a clip its creator marked as AI-generated is not used at all.
- **لقطات Freepik:** if any were used, «لقطات من Freepik» then "author — Freepik #id" for each (the free license requires it).
- **صور من ويكيميديا كومنز:** if any were used, «صور من Wikimedia Commons» then "author — licence" for each (CC-BY requires it; public domain and CC0 listed the same way).
- **صور الأماكن:** only "مولَّدة بالذكاء الاصطناعي". Do not name the image tool.
- **الخرائط:** Esri, Maxar, Earthstar Geographics، مُحسَّنة بالذكاء الاصطناعي.
- **التلاوة:** every film with a recitation names its reciter(s) with the licence: «تلاوة الشيخ ناصر القطامي (CC BY)» and/or «تلاوة الشيخ ماهر المعيقلي (CC BY)» and/or «تلاوة الشيخ محمد اللحيدان (CC BY)», each followed by «القناة الرسمية: youtube.com/@…» (section 7c); the YouTube description carries the official channel link and the source video links.
- **تنبيه:** state that the film contains AI voice and images, that no Prophet or Companion is depicted, that the battles are geometric shapes on maps, and that it has no music ("الفيلم بلا موسيقى؛ الخلفية أصوات طبيعية فقط").
- Keep the credits short. Do NOT list production tools (OpenMontage, HyperFrames, Gemini, Higgsfield, whisper...), fonts or sound effects. That is the user's private business.

Also write `artifacts/youtube_description.txt` with:
- a hook paragraph and timestamped chapters
- references and Pixabay links per clip
- "places: AI-generated", the Esri credit and the AI disclosure (no tool names, fonts or sounds)
- hashtags

Workflow: render and send the 16:9 YouTube cut first and wait for the user's approval before building and rendering the 9:16 TikTok cut (each render is about an hour).

Remind the user to tick YouTube's "altered or synthetic content" box and TikTok's "AI-generated content" label.
Deliver a light preview copy (CRF 24) plus the full-quality file.

## 10. Approved settings (the standard for every new film)

Approved by the user on Saladin v4. Start every new film from these:
- People and animals: only real filmed Pixabay footage; check tags, the creator and three frames, and reject anything AI-made or doubtful. In a Companion's film, avoid riders who could be read as him: horses, camels and landscapes only.
- AI images: places and objects only, period-accurate, no people, no ruins, no modern objects; every image checked at full size.
- Battles: geometric shapes on satellite or relief plates, with swords, arrow volleys and trebuchet stones where the story has them; every beat pinned to its word.
- Sync: every shot pinned with `@word`; no picture before the narrator names it; MIN_SHOT 2.2 s.
- Sound: no music. Ambience 0.08–0.15 under the voice, about 0.2 without voice (title 0.21, credits 0.19); spot effects: gust 0.14, sword 0.16, arrows 0.16, stone 0.16, march 0.10.
- Text on screen: title card, chapter cards, quote cards with sources (cue words), kinetic year callouts (placed low during battle maps), subtitles from word_times.
- Credits: the voice and places only as "مولَّدة بالذكاء الاصطناعي"; references; filmed clips; Esri; the disclaimer. No tools, fonts or sounds.
- Maps (2026-12-16): every map plate AI-restyled and checked with `ai_map_plate.py` (section 6).
- Drone nature (2026-12-16): 8–12 real aerial and nature clips per film (section 4).
- Quran (2026-12-20): verses recited by Al-Qatami, Al-Muaiqly or Al-Luhaydan from their own channels under CC BY, Basmala first, verse card on screen over a drone nature shot, then the narrator's soft «صدق الله العظيم» (section 7c). Footage may also come from CC BY YouTube videos (section 4).
- Vertical cut: `build_vertical.py` (subtitles 560 px from the bottom, `.kin.low` at 300 px from the bottom); run `stylize_plates.py` after it.
- Renders: `render -q delivery` in the background (about 50–60 min each); send a CRF 26 720p preview plus the description.
- Order: YouTube cut first. If the user has already approved both cuts for the film, render the TikTok cut straight after; otherwise wait for approval.

## 11. Lessons from the Omar film (عمر بن الخطاب · الفاروق)

- Pin collisions: `@word` matches the first word that *starts with* the cue, so common words hit early ("وفي", "حتى", "وكان", and "بعد" also matches "بعده"). Use `@word#n` and confirm in the snapshot that the shot lands on the right word.
- A Ken Burns clip is 9 s and a graded clip 10 s: a shot that runs longer fails with "shot too long", so split it with a second picture.
- Anachronisms: no Dome of the Rock or later buildings in a scene set before they existed (al-Quds in 16 AH shows the city walls and gate only). Check AI images for houses, fences and roads in the background as well as people.
- Pixabay: some creators (e.g. doktorkleinmusic) upload AI-made clips without a clear tag; check the creator's other uploads and reject the whole set when in doubt.
- In a Companion's film, reject a lone rider or a man leading camels, even from behind: viewers may read him as the Companion.
- Relief plates: `python relief_plates.py quds` builds the plate for any scene; it fetches tiles one zoom above the scene's own (`vzoom` for the vertical plate), so zoom 10 scenes stay sharp. List relief scenes in `stylize_plates.py` SKIP so they are not blurred again, and credit "Esri World Shaded Relief" in the maps line.
- Labels: put a city label above its pin (`LABEL_ABOVE`) when it sits low on the map and would meet the subtitles; zoom in (Quds used 10) when units and labels crowd.
- Reference config: `references/omar/` (17 sections, 5 tactical scenes: fronts, quds, ramada caravans, amwas plague, expansion).

## 12. Film library (`films/LIBRARY.md` in the RMR-OS repo)

The list of all films, made and planned (100 at the start: Companions, Sira events, leaders, cities, scholars, Muslim innovations, true stories of good deeds).
- When the user asks for "the next film", propose the next 💡 entry (or the one they name) with a script; once they agree, set it to 🎬.
- **As soon as a film is published (set by the user, 2026-12-16):** move it to the "الأفلام المنتهية" table with the date, render paths and its four links (YouTube film, Short, Facebook, TikTok), set its row in its own section to ✅, update the summary counts at the top, and commit and push to the working branch. Never leave a published film marked 💡 or 🎬.
- Entries marked ⚠️ need extra checking: contested accounts (check the strongest sources and say where a detail is disputed) or recent people. For people of the last 150 years, real photos or footage of them must have a clear licence; otherwise use places, objects and maps only, never an AI face.
- New ideas from the user are appended with the next number.

## 13. YouTube Short teaser (every film)

Each film ships three videos: the YouTube film (16:9), a YouTube Short teaser (9:16, under 60 s) and the TikTok cut (9:16, full length). The Short brings viewers to the full film and to subscribe. Order: YouTube film → preview → TikTok cut → Short → mark ✅ in `films/LIBRARY.md`.

### Edit (about 55–58 s, cut from the TikTok render; no new render of the film)
1. Hook first: start on the first spoken line that raises a question (skip slow openings, silent gaps and the title card), with 2 short lines of hook text in the upper third for the first 3.5–4 s.
2. Then 2–3 of the strongest moments: a vow, a famous quote card, a turning point, a short map moment for variety. Cut on whole subtitle lines: a segment starts about 0.3 s before the first word of a subtitle line (`hf-v/compositions/subs.html`, `sc` divs) and ends before the next word starts, so no word of the next line (for example a death) shows. Times = section audio start in `hf-v/index.html` + `word_times.json`.
3. Never show the hero's death or the end of the story; never open on violence.
4. The animated subscribe ending (6.5 s): copy `templates/short_end/index.html` into `hf-end/`, change the film name, make `assets/bg.jpg` from the last frame of the last segment (`gblur=sigma=22,eq=brightness=-0.08`), run `check`, `snapshot` and `render`. The card shows the title, "شاهده كاملًا الآن على القناة", a red "اشترك" button that a cursor taps (ripple, sparks) and turns into "تم الاشتراك ✓", then a separate bell button that is tapped and rings, and "وفعّل الجرس ليصلك الفيلم القادم". It is our own design: no YouTube logo or other trademarks. Use GSAP `immediateRender: false` on effects that start later (ripples, sparks), or they show from frame 0.
5. Build: `python make_short.py short.json` with `end_video` and `taps` (seconds of the two clicks, 2.85 and 3.87). Audio: 0.2 s fades at the cuts, soft synthetic tap clicks, ambience under the end card, loudness -14 LUFS, true peak about -1.5 dB.
6. Check frames at the hook, at both sides of every cut (crop the subtitle area) and through the end card; duration under 60 s.

### Monetization rules (YouTube Partner Program)
- Original and authentic: each Short is its own edit of our own film, with its own hook, its own segment choice and its own end card. Shorts made from your own long video are not "reused content". Do not upload near-identical Shorts or the same template with only the words swapped: vary the hook style, the moments and the length from film to film ("inauthentic content" covers mass-produced or repetitive uploads).
- No music: the Short keeps the full creator share (no music licensing split), and there are no Content ID music claims. Pixabay footage is licensed for this; if a Content ID claim ever appears on a Pixabay clip, dispute it with the Pixabay licence.
- Advertiser-friendly: no graphic violence, no death scenes, no shocking thumbnails or titles. The deaths stay out of the Short.
- Honest metadata: the title promises only what the Short shows; no clickbait, no misleading thumbnails, no hashtag stuffing (3–5 relevant tags). Do not add #shorts to the title (YouTube detects Shorts by shape and length).
- Disclosure: tick "Altered or synthetic content" (AI voice and AI images of places). Made for kids: No. Category: Education.
- Calls to action: asking viewers to subscribe and turn on the bell is allowed. Never offer anything in exchange (sub4sub, giveaways for subscribing) and never fake engagement.
- Link the full film as the Short's "Related video" in YouTube Studio (Shorts have no end screens or clickable links in the description).
- Write `artifacts/short_description.txt`: title (under 100 characters), two lines from the script in its exact wording, the full-film mention, sources, the AI disclosure, 3 hashtags and the upload settings above.

## 14. Channel brand: سِيَر | Siyar (YouTube, TikTok, Facebook)

- The approved logo is the round 3D gold arch with «سِيَر» and SIYAR (`templates/brand/siyar_logo_master_2048.png`; the full kit is in the RMR-OS repo under `brand/siyar/`). Slogan: «مكتبتك إلى عبق التاريخ» · "True history, told from the sources".
- Every film carries the logo as a discreet watermark: `build.py` copies `templates/brand/logo_round.png` into `hf/assets/brand/` and places it top-left (88 px, opacity 0.6; vertical: 104 px at 40,230 below the TikTok/Shorts top bar). It fades in at 1.5 s, steps aside during each battle map (whose legend uses that corner) and before the credits. Check it in the snapshots: it must never cover text, a label or a legend.
- The Short's end card and the thumbnails use the same logo. Do not change the logo or the name without the user.

## 15. Publishing package (every film)

After the renders, write `artifacts/publish/publish.json` (example: `references/omar/publish.json`) with one block per destination:
- `youtube_video`: the 16:9 film. Title under 70 characters: name + hook + «فيلم وثائقي كامل». Description = youtube_description.txt + the Siyar line. Tags: up to 500 characters in all, Arabic first (name, nickname, "قصة …", "سيرة …", key events), then 3–4 English. Category Education, language Arabic, Arabic SRT captions, the thumbnail, made for kids No, altered or synthetic content Yes, a playlist by series.
- `youtube_short`: the Short. Title = the hook; description as in section 13; related video = the full film.
- `tiktok`: the full 9:16 cut. Caption under 150 characters: hook + one line + 4–6 hashtags (#fyp at most once). AI-generated label on; duet and stitch off.
- `facebook`: the 16:9 film. A post of 3 short paragraphs: hook, what the film covers with sources, the Siyar line and 3 hashtags; the AI disclosure.
Words that bring views: the person's best-known name and title, the strongest true hook from the script, the famous events; never clickbait or claims the film does not show.
Uploading follows `publishing.md`:
- YouTube film, YouTube Short and Facebook are published by Claude through Upload-Post, after a preview and the user's yes.
- TikTok is posted by the user: Claude prepares the download link, caption and settings.
