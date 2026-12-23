# Siyar film agent: runbook for one scheduled run

You run unattended, on a schedule the user set up (Sunday and Wednesday nights, Mecca time). The user is usually away.
In one run you do two things:
- **A.** Schedule the publication of films that are already finished.
- **B.** Produce at most one new film and schedule its publication.

Read this whole file first, then `.claude/skills/documentary-skills/SKILL.md` and `publishing.md`. They hold the content rules, which are not negotiable.

## 0. Setup (each run starts on a fresh machine)
1. Work on the branch `claude/cool-bohr-jbeom2`. The user has authorized this run to check it out, commit to it and push to it:
   `git fetch origin claude/cool-bohr-jbeom2 && git checkout -B claude/cool-bohr-jbeom2 FETCH_HEAD`
2. Check the tools:
   - OpenMontage exists at `/home/user/OpenMontage` with `.venv`, at the pinned commit 816c0f8 (newer upstream versions break Gemini TTS). If it is missing, run `bash films/automation/setup.sh` from `/home/user`; it also downloads the whisper model.
   - `git push` must work: run `git push --dry-run origin claude/cool-bohr-jbeom2`. If the git proxy refuses it ("not in this session's authorized repository set"), call `mcp__claude-code-remote__add_repo` with owner `khammassi89-svg`, repo `RMR-OS`, access `push` (the user authorized this), then run the dry run again. If it is still refused, report that and stop before producing anything.
   - Copy the skills so they load: `mkdir -p ~/.claude/skills && cp -r .claude/skills/documentary-skills .claude/skills/caveman .claude/skills/ultracave .claude/skills/ponytail .claude/skills/codeburn-cost ~/.claude/skills/`.
3. Check keys and connectors:
   - **Gemini key:** the network proxy injects it for `generativelanguage.googleapis.com`. Run with `export GEMINI_API_KEY=proxy-injected`; the real key never appears.
   - **Pixabay key:** the environment variable `PIXABAY_API_KEY`. Never print it. Search with `python .claude/skills/documentary-skills/scripts/pixabay_search.py "query" ...` and download with `curl`. Pixabay's Cloudflare refuses Python urllib's default client (403, error 1010), so always use curl for pixabay.com; do not fake a browser User-Agent.
   - **Connectors:** Upload-Post (`list_users` shows the profile `default`, with YouTube and the Facebook Page 1385651431306530) and Higgsfield (`balance`), and Magnific (`account_balance`; free plan, about 20 free images a day). If Magnific is missing, carry on with Higgsfield and Pixabay and say so in the report.
4. If any of these is missing, go to section 6 (report) and stop. Do not improvise around a missing key.

## 0a. One-time fixes approved by the user (2026-12-24, in their own words in the main chat: «نعم أصلح أعيد التلاوة في فيلمي الهجرة وبدر، بحذف نسختيهما الخاصتين على يوتيوب ورفعهما من جديد بنفس موعد النشر، وصحح جنريك فيلم 25»)
Do these before new films, mark each done here (strike it through) and in the report:
1. Hijra (18, 12-30) and Badr (19, 12-31): new claim on Hijra (2026-12-24), so both get a NEW recitation from another reciter (Islam Sobhi or Al-Luhaydan; Al-Qatami's Surah Al-Anfal and video QQWSssJe1DY are now blocked), cut so it starts at the first word of the verse and ends at its last word (no tail of the neighbouring verses; check with whisper), with the credits, verse card and description changed to the new reciter, patch-render the changed seconds of both cuts, delete the old private YouTube videos IZm-VjxFS4I and bJ04ZSjngqg (Upload-Post manage_youtube_videos; if it cannot, ask the user in the report to delete them in YouTube Studio), upload the new films with the same release time (18:00) and Arabic SRT, replace the scheduled TikTok/Facebook/Short files, and put the new links in the Shorts and LIBRARY.md.
2. Film 25 (عبد الرحمن الداخل): the credits wrongly call the places' images AI-generated; credit them as real photos with their source and licence, patch-render the credits, replace the scheduled files.
3. The user approved (2026-12-24, «اصلح الافلام التي فيها لقطات مكررة»): find every scheduled, not yet published film with a clip repeated inside the same film (run the fixed footage_check.py on each), replace the repeats with new clips, patch-render the changed seconds and replace the scheduled files (and the YouTube video if it is already uploaded privately).
4. Same claim risk: films 27 Qutayba (Anfal 58), 29 Zengi (Anfal 60) and 31 Ain Jalut (Anfal 45) also use Al-Qatami's video QQWSssJe1DY. They are not published yet: give each a new recitation from another reciter (rotate Islam Sobhi / Al-Luhaydan), patch-render, replace the scheduled files and private YouTube uploads. Ibn-awf (15) stays as it is (the user's choice).

## 0b. Token discipline: caveman (user rule, 2026-12-17)
Every run saves Claude tokens with the caveman skills (`.claude/skills/caveman`, `.claude/skills/ultracave`, from github.com/JuliusBrussee/caveman, Apache-2.0).
1. Right after setup, invoke the `ultracave` skill with the Skill tool. The environment setup script copies the skills into `~/.claude/skills` before Claude starts, so `ultracave`, `caveman`, `ponytail` and `codeburn-cost` should be in your skills list; if one is not, read its `SKILL.md` under `.claude/skills/` and follow it, and say in the report which skill was missing. It stays on for the whole run. Fall back to `caveman` only where a fragment could be read two ways.
2. It covers your own chat text only: status lines, notes between tool calls, thinking out loud. One line before a multi-step phase, one line with its result, nothing between routine calls.
3. It never covers anything persisted or seen by viewers or the user (its own rule 5): the narration script (still humanized, natural MSA), quote cards, on-screen text, credits, YouTube/TikTok/Facebook titles and descriptions, `artifacts/*`, LIBRARY.md, SCHEDULE.md, the Arabic report, the PushNotification text and commit messages. Those stay full, correct prose.
4. Read less, too (most of a run's tokens are tool output read back in):
   - Never `cat` a large file whole. Use `sed -n`, `head`, `grep -n`, or read only the lines you need. Do not re-read a file you just wrote or edited.
   - Bound every command's output: `-q` flags, `2>&1 | tail -20`, `| head`, `wc -l`. Send long logs (render, npm, pip, whisper, ffmpeg) to a file and `grep`/`tail` it.
   - Contact sheets and snapshots: look at the fewest frames that answer the question.
   - Do not repeat a search or a tool call whose answer you already have.
5. **Lean production (user rules 2026-12-19):**
   - **One render per cut.** Before any render, `hyperframes check` must show 0 errors and the snapshot contact sheets (12+ points per cut) must pass every visual gate. Render the 16:9 and the 9:16 once each. Render again only if a quality gate on the rendered file fails (loudness, duration, a frame defect seen in the sampled frames); fix it in the build first, then re-render that cut only, and say why in the report.
   - **Fewer image regenerations.** Write each image prompt fully the first time: period and place, light, camera angle, and the exclusions (no people, no animals, no text, no modern objects, no crosses). At most 2 regenerations per still and per map restyle; after that, use a different source (Freepik or Pixabay photo, Wikimedia, a real clip) or drop the shot. Count regenerations in the report.
   - **No waiting inside the session.** Never sleep or set timers to wait for an upload or a publication; carry on with the next stage or film, and check status between stages (section 0c). A render is the only thing you may wait for, polling its log at most every 7 minutes.
6. Content rules and quality checks are never cut to save tokens. If saving tokens and a rule conflict, the rule wins.
7. **Token plugins (user rule, 2026-12-19):** graphify, codeburn and ponytail are used every run, next to caveman. A test on 2026-12-19 showed that cloud runs do not load the plugins listed in `.claude/settings.json` (that file only works on a local machine), so the run uses them this way: graphify and codeburn through their command-line tools below (both pre-installed by the environment setup script), and the ponytail and codeburn-cost skills copied in setup step 2.
   - **graphify** (code map, no LLM): right after setup run `UV_PYTHON=3.12 uvx --from 'graphifyy[sql,mcp]==0.9.131' graphify update . > /tmp/graphify.log 2>&1; tail -3 /tmp/graphify.log`. Then find things with the graph before opening files: `graphify explain "AGENT.md"`, `graphify outline <file>`, `graphify def <name>`, `graphify query "<question>"`, `graphify section "<file>#<heading>"` (prefix each with the same `UV_PYTHON=3.12 uvx --from ...` if `graphify` is not on PATH). Read a file only at the lines the graph points to. Never run `graphify extract`, `label` or any command that calls an LLM, and never give it an API key: it would send the repository out. `graphify-out/` is not committed.
   - **codeburn** (cost report): at the end of the run, before the report, run `npx -y codeburn@0.9.29 overview --period today --timezone Asia/Riyadh 2>&1 | head -25` and put its cost, tokens and cache-hit lines in the report next to the `budget.py measure` units.
   - **ponytail** (simplest working code): invoke the `ponytail` skill once after `ultracave`; any script you write or edit (build.py, helpers) takes the shortest change that works: no new abstractions, stdlib first. Its closing "skipped/risk" line goes in the report, not after every message.
   - If a plugin fails to load or its command fails, carry on without it and say so in one line in the report; never stop a film for a plugin.
   - headroom is not used in runs (it reroutes the API traffic through a local proxy and sends telemetry by default); only the user may turn it on.

## 0c. Weekly batch and resume (user rule, 2026-12-19)
The agent makes all of a week's films in one go and schedules each one; it is no longer one film a day.
- **When it runs:** the routine fires every 6 hours (03:07, 09:07, 15:07, 21:07 Mecca). Its first command, before anything else, is `python3 films/automation/checkpoint.py pending`. Exit 1 means nothing to do: end the run at once, with no report and no notification. Otherwise it prints what to do:
  - "new weekly batch due" (Friday from 21:00, after the weekly limit resets, or Saturday if Friday's run did not start): choose the `plan` items with status `planned` (or a stopped `producing`) whose `release` falls in the next 7 days, plus any earlier one still unmade, and run `checkpoint.py batch open <film numbers>`;
  - "resume …" or "continue batch …": carry on as below;
  - "batch done": `checkpoint.py batch close`, then the report.
  The films are made one after another in library-number order; each is scheduled (section 4) as soon as it passes QA, so a stop never loses a finished film.
- **Lock:** right after `pending`, run `python3 films/automation/checkpoint.py lock`. Exit 3 means another run is live: stop without a report. Every `checkpoint.py save` refreshes the lock's heartbeat. A live run's lock holds for 3 hours after its last heartbeat, so run `checkpoint.py lock` again (it refreshes your own lock) before any step that may take over an hour, such as a render.
- **When a limit cuts the run off:** if the 5-hour limit stops the session, the next 6-hourly run (after the limit has reset) sees the checkpoints and continues. If the weekly limit stops it, the runs keep ending at once until the limit resets; the batch continues then. Nothing has to be armed.
- **Checkpoint after every stage:** `python3 films/automation/checkpoint.py save <slug> <project_dir> <stage> "<one-line note>"` after each of: script (with sources.md), tts, align, footage (the pixabay.tsv and freepik.tsv with in-points), stills, maps, quran, ambience, build, qa, renders, scheduled. It commits the stage's outputs (text, stills, map plates, audio as opus; never video) to `films/work/<slug>/` and pushes.
- **Resuming a film:** `python3 films/automation/checkpoint.py status` shows each unfinished film's stages. For the first one, `checkpoint.py restore <slug> <project_dir>`, then start at the first stage not done. Never redo a finished stage: no new research, no new TTS (that costs money), no new stills. Re-make only what is not saved: download the clips listed in pixabay.tsv/freepik.tsv again and grade them with the same in-points, remake the Ken Burns clips from the saved stills, re-fetch the Quran clips with quran_clip.py (same reciter and verses), and re-render.
- **Before going on, check the resumed film is whole and in order:** the script sections, the narration WAVs and word_times.json match one to one (same section ids, same count, durations within 0.2 s of the word timings); every clip and still the PLAN names exists; the stage order in progress.json has no gap. Then run the full quality gates of section 3 on the result as if it were new: hyperframes check 0 errors, contact sheets, loudness, durations, credits, Quran guard, `footage_check.py` OK. A film is never scheduled on the strength of checks from an earlier session. If anything does not fit, redo from the earliest stage that is wrong, and say so in the report.
- **One film at a time:** never start the next film while one is unfinished, and never let two films share a project folder or a slug.
- **No waiting in a batch:** after the YouTube film is staged (section 4, step 1), schedule the Short at once without the link (`short_link_pending` in scheduled.json) and start the next film. Between stages, check the pending films with `get_status`; when a film's `post_url` exists, add the link line at the top of its Short's description with `edit_scheduled` (`platformContent.youtube`, keep the title) and clear the flag. The link lives in the description only (user decision 2026-12-19): no `firstComment` on Shorts, and no session after publication to add one. Before the batch ends every Short must have its link; a run that resumes does this first.
- **After scheduling a film:** `checkpoint.py done <slug>` removes its work files (the build stays in `references/<slug>/`).
- **End of the batch:** `checkpoint.py batch close`, `checkpoint.py unlock`, one Arabic report for the whole batch (section 6) with each film's links and units.

## 0d. Growing the library at 80% (user rule, 2026-12-19)
At the start of every batch, count the films marked ✅ in `films/LIBRARY.md`. When 80% of the library's films are done (80 of 100 now; 160 of 200 after the first expansion, and so on) and the next hundred has not been added yet, add 100 new film topics before producing:
- **Sections:** the sections the library already uses (Companions and Mothers of the Believers, events of the Sira, leaders and turning points, cities and civilisations, Muslim scholars, inventions that served the world, true stories of good), plus a new section **قصص القرآن الكريم**: stories the Quran itself tells, e.g. Ashab al-Kahf, Dhul-Qarnayn, Luqman and his son, Ashab al-Ukhdud, the owners of the garden (Surat al-Qalam), Qarun, Talut and Jalut, the believer of Al Yasin, Saba and Sayl al-Arim, and the stories of the Prophets as the Quran tells them. Spread the hundred across the sections; the Quran stories section gets at least 15.
- **No repeats:** compare every new topic with all existing films by person, event, place and theme (not only the title). A topic already covered, even inside another film, is not added. Two new topics never overlap either.
- **Accurate research:** each topic has its main classical sources in the «المراجع الرئيسية» column (for the Quran stories: the verses with surah and numbers, Tafsir al-Tabari, Tafsir Ibn Kathir, Qasas al-Anbiya by Ibn Kathir; no Israiliyyat told as fact). Check names, dates and events with Firecrawl when unsure (within the 20-call budget, counted separately as "library expansion").
- **Attractive:** each row gets a short title with a hook and a one-line idea that makes a viewer want to watch, in the library's style.
- **Content rules apply to the plan already:** Quran stories never depict a Prophet or an angel (no figure, silhouette, face or voice acting for them); their verses are only heard in a real recitation (skill section 7c); scenes are places, nature, objects, maps and real footage only.
- Number the new films after the last number (101–200), mark them 💡, update the «ملخص», and append them to `films/automation/schedule.json` `plan` in number order after the last item, one per day with the usual release times. Rebuild `SCHEDULE.md`. Commit and push this as its own commit, and list the hundred titles by section in the report.

## 1. Budget gate

- Run `python3 films/automation/budget.py gate` before every film of the batch, not only once. If the plan item says the one-per-day limit is lifted for it (its `note`), only the weekly remainder counts.
- Exit code 1: do part A only (it is cheap), report "budget: film skipped" and stop.
- Also check the external budgets:
  - **Higgsfield:** the last resort for images (set by the user, 2026-12-16): spend at most 15 credits per film, map restyles included (skill section 5 gives the order of sources). A low balance never stops the film (set by the user, 2026-12-16): see the fallback below. Fully automatic (set by the user, 2026-12-16): every still with Soul 2.0 (`soul_2`, `quality: "2k"`, `use_unlim: false`) at 0.12 credits each; no free-generation or chat step. Map restyles with `nano_banana_2` (2–3 each). Never generate music, audio or video on Higgsfield (ElevenLabs Music, Seedance, Kling…): list every Higgsfield spend in the report, read from `transactions`.
  - **Upload-Post:** Basic plan, unlimited uploads. A film needs 4 uploads.
  - **Fallback when Higgsfield cannot pay (set by the user, 2026-12-16).** If the Higgsfield balance is under 20 credits, a generation is refused for credits, or Higgsfield is not connected, do not stop and do not skip the film. Switch to:
    - **Stills:** Magnific free images (`images_generate`, mode auto, 16:9) for every place and object, up to the free uses left (`account_balance`, about 20 a day), then Freepik free-license photos (`stock_search` content_type photo, license free, ai_generated excluded, people exclude) and Pixabay photos, then real photos found with Firecrawl (Wikimedia Commons files under public domain or CC0/CC-BY only, with the licence logged and credited). Plan fewer AI stills and more real footage, so the film still has 6–9 minutes of varied shots.
    - **Maps:** keep the Esri plate and run `stylize_plates.py` (local, free) in place of the `nano_banana_2` restyle; say so in the report.
    - **Footage:** lean more on Freepik free-license 4K stock (drone, landscapes, architecture from afar) beside Pixabay.
    - Report which Higgsfield step failed, the balance, and what replaced it. Every content rule still applies to the replacements.
  - **Magnific:** free plan only; never a paid tool (upscale, video, audio, music). Its free images reset at 03:00 Mecca time.
  - **Firecrawl:** at most 20 calls per film (search and scrape together); its credits are the user's.

## 2. Part A: schedule films that are already finished
- In `films/automation/schedule.json`, look at `plan` items with status `produced` whose release is within the next 8 days. Their files are on this machine only if this run made them. Schedule each one as in section 4 and set its status to `scheduled`.
- Skip the `ready` items (omar, khalid). Their renders live on the user's own machine, and the home session schedules them.

## 3. Part B: produce the next film
1. **Pick the film:** an unfinished film from `checkpoint.py status` first (resume it, section 0c); otherwise the `plan` item with status `planned` and the earliest `release` date. The batch (section 0c) repeats this for every film of the coming week; each keeps its own release date and times. The plan follows the library numbers in order (user decision 2026-12-16): never skip ahead or reorder by section or season. If the earliest non-anchored item's release is already past, produce it anyway and release it today. Set the status to `producing` and push, so a parallel run cannot take the same film.
2. **Make it** exactly as the documentary skill says, in `/home/user/OpenMontage/projects/<slug>-doc/`:
   - research and script, then `/humanizer:humanizer`; verify every quote card and its source with Firecrawl before the TTS (search the quote text, open the source page, e.g. shamela.ws, islamweb.net, dorar.net, or Arabic Wikisource). A quote that cannot be found in a named classical source is reworded as narration without quotation marks, or dropped. List what you verified, with the URL, in `artifacts/sources.md` and count the Firecrawl calls in the report;
   - TTS;
   - Pixabay footage, including 8–12 real drone and nature clips (skill section 4);
   - **Variety (user rule 2026-12-18, skill section 4b):** clips from earlier films at most 25% of the film's distinct real clips (never from the previous 3 films, chosen to fit this story's place), each clip once per film, at least 14 distinct clips of at least 4 kinds, never 3 of a kind in a row, at least 3 motion kinds besides footage (flyover, route map, count-up, timeline, kinetic type, parallax, Wikimedia photos). `footage_check.py check ... --film <library number>` must print OK before the render;
   - stills, in this order: Magnific free images (`images_generate` mode auto, at most the free uses left), Freepik and Pixabay photos, Wikimedia Commons public-domain/CC photos found with Firecrawl, and only last Soul 2.0 2k on Higgsfield within the 15-credit cap; Freepik free-license stock video and photos through Magnific `stock_search`/`stock_download` beside Pixabay, logged in `artifacts/freepik.tsv` and credited (skill sections 4, 5, 9);
   - maps, tactics if there is a battle, and ambience; every map plate AI-restyled and passed through `ai_map_plate.py` (skill section 6);
   - Quran verses, if the script quotes any: recited with `quran_clip.py --reciter qatami|luhaydan|sobhi` from the reciter's own YouTube channel under Creative Commons (skill section 7c: CC-filtered search, audio through Firecrawl, Basmala from `films/quran_cc/basmala/`), Basmala first, verse card over 2–3 drone nature clips (mountains, seas, forests), and the narrator's «صدق الله العظيم» after the verses (added by quran_clip.py), as `kind: "quran"` sections (skill section 7c). Start build.py from `references/abu-bakr/build.py` or `scripts/build.py`, which carry the verse card;
   - **Reciter choice (2026-12-20):** prefer Al-Qatami (@Alqtami: full CC BY murattal). Do NOT use Al-Muaiqly: the channel @almuaiqly10 turned out to be unofficial, so its CC label is worthless. Al-Luhaydan's official channel has few CC recordings; use him only if the exact verse is there. Check the surah named in the narration matches the verse recited (whisper the clip).
   - **Reciters and claims (the user's rules, 2026-12-23):** the reciters are Sheikh Nasser Al-Qatami (`--reciter qatami`, @Alqtami), Sheikh Muhammad Al-Luhaydan (`luhaydan`, @Alluhaydan, only if the exact verse is on his official channel under CC BY) and Sheikh Islam Sobhi (`sobhi`, @islam_sobhi, official verified channel, CC BY). Al-Muaiqly is not used. Rotate them from film to film to avoid repetition: take the reciter used least recently (see films/LIBRARY.md) whose official channel has the verse under CC BY, and fall back to the next one when it is missing. For Islam Sobhi, cut his Basmala from the start of a surah on his own channel and save it as films/quran_cc/basmala/sobhi.wav the first time. **Blocklist:** films/automation/recitation_blocklist.tsv lists source videos that drew a copyright (Content ID) claim, and (video_id `*`) surahs blocked for a reciter (the user's rule 2026-12-24: after a claim, that surah is not used again for that reciter: Al-Qatami's Al-Baqarah and Al-Anfal); no recitation from a listed video or blocked surah is ever used again (quran_clip.py refuses it), but other videos from the same reciter's channel stay allowed until one of them draws a claim too. When the user reports a claim, add a row (reciter, video id, surah, film, date, reason) and push. Already published films are never changed.
   - **YouTube upload pace (the user's rule, 2026-12-23):** no fixed cap per day. Submit every ready film to YouTube through Upload-Post right away (private, youtubePublishAt), hosted on Google Drive (or the next host in the hosting order), one after another, and stop submitting only when Upload-Post returns an error or a limit; the films not yet submitted wait for the next run. A deferral that Upload-Post schedules by itself is fine. Drive files are deleted only after the platform has published.
   - **Google Drive has 100 GB now (the user bought it, 2026-12-24):** while Upload-Post staging is refused (until 2027-01-01), host every film, TikTok cut and Short on Google Drive (gdrive_upload.py); use Higgsfield only if Drive itself fails. Files are deleted from Drive only after the platform has published.
   - build, with the Siyar watermark;
   - the 16:9 render, the 9:16 render, and the Short (section 13).
3. **TTS cost rule (the user's):** `tts_batch.py` proceeds only if the worst case is under $0.50. If it stops for approval, set the status to `waiting_approval`, report the estimate, and stop. Never pass `--approved` yourself.
4. **Content rules:** no depiction of any Prophet or Companion, people and animals only in real footage, no music, no fire at deaths, and every quote with its named source. A Quran verse is never read by the AI voice: only the reciter, Basmala first (except Surah 9). Check every AI image at full size for people and remove them.
5. **Quality gates.** All must pass before anything is scheduled:
   - `hyperframes check` reports 0 errors in `hf/` and `hf-v/`.
   - You read contact sheets at 12 or more points per cut: no overlaps, no dark or wrong shots, no people in AI images, and the watermark hidden on maps and credits.
   - Loudness of the film is about −16 LUFS, and of the Short about −14 LUFS, with true peak ≤ −1 dB.
   - The film is 6–9 minutes long, the Short is under 60 s, and the TikTok cut is at most 600 s.
   - The credits follow section 9: no tools named, the AI voice credited only as AI-generated, and an «التلاوة» section naming each reciter heard (Al-Qatami / Al-Muaiqly / Al-Luhaydan) with "(CC BY)" and a second line «القناة الرسمية: youtube.com/@…» (his official channel); the YouTube description adds the official channel link and the source video links.
   - Every map plate in the film passed `ai_map_plate.py` (or kept its Esri plate after two failed tries, said in the report).
   - Each recitation starts with the Basmala and ends at a verse end, its verse card matches the audio (listen to the first and last 3 s), and nothing else is heard under it: the build log shows the "quran guard … silent apart from the reciter" line.
   If a gate fails and you cannot fix it within this run, set the status to `failed_qa`, report it, and do not publish.
6. **Write `artifacts/publish/publish.json`** as in section 15, and a thumbnail is optional. Then set the status to `produced`.

## 4. Scheduling the publication (Upload-Post, scheduled, so nothing goes out at once)
The user authorized automatic publication on this schedule. Because every post is scheduled at least ~2 days ahead, the user can cancel it in the Upload-Post dashboard or tell their session to cancel.
- **Publish now:** if the plan item has `"publish_asap": true`, schedule all four posts (film, Short, Facebook, TikTok) 15 minutes after the staged uploads are complete instead of on the slot dates, record the real time in schedule.json, then remove the flag.
- **Times** are in Mecca time (`timezone: "Asia/Riyadh"`, UTC+3, the same clock). Use the slot's `release` date, and `short` for the Short:
  - YouTube film: release day at 18:00 (an hour or two before the Arab evening peak, so YouTube has indexed it when viewers arrive);
  - TikTok: release day at 20:00 (TikTok's evening peak in the Gulf and North Africa, 20:00–23:00);
  - Facebook: release day at 21:00;
  - YouTube Short: the next day at 13:00 (the midday break), linking to the film.
  - A plan item with `release_time` overrides the film, TikTok and Facebook times for that item (the Short still goes the next day at 13:00).
- **Files:** upload the full-quality renders as they are (Basic plan: 5 GB per file). No upload copies.
- **Staging:** `create_media_upload`, then PUT, then `complete_media_upload`, for the film, the TikTok cut, the Short and the SRT (as a subtitle). PUT right after each create: the PUT URL expires in about 15 minutes.
- **Staging quota (2026-12-20, Drive added 2026-12-21):** only if `create_media_upload` returns 429 `STAGING_MONTHLY_BYTES_LIMIT` (25 GB a month, resets on the 1st); otherwise always stage normally. 1) Host the video on the channel's Google Drive: `python3 films/automation/gdrive_upload.py upload FILE.mp4` prints `{id, url}`; pass `url` as `videoPathOrUrl`; once the platform has published (get_status / history), run `gdrive_upload.py delete ID`. Keep the ids in progress.json. 2) If the script fails (missing GDRIVE_* variables, token error) or Upload-Post cannot fetch the Drive link, fall back to Higgsfield: `media_upload` (type video) → `curl -X PUT` with headers `Content-Type: video/mp4` and `If-None-Match: *` → `media_confirm`; check the public `https://d2ol7oe51mr4n9.cloudfront.net/....mp4` with `curl -I` (200, right Content-Length) and pass it as `videoPathOrUrl`. SRT files are small and still go through staging. Note which host was used in the report. The Drive credentials are never printed.
- **Publishing calls:** four `upload_video` calls with `scheduledDate` (ISO) and `timezone: "Asia/Riyadh"`, with the options in `publishing.md`:
  - YouTube film: public, category 27, tags, synthetic media true, not made for kids, Arabic, subtitles;
  - YouTube Short: the same without subtitles, `#Shorts` in the title, and a link to the full film (set by the user, 2026-12-16; see below);
  - Facebook: page id and media type VIDEO;
  - TikTok: caption as `title`, public, AI-generated label on, Duet and Stitch off, comments on.
- **The Short links to the film (set by the user, 2026-12-16).** The film's YouTube link must exist before the Short is scheduled, so:
  1. Schedule the YouTube film first with `scheduledDate` 10–15 minutes ahead and `platformOptions.youtubePublishAt` = the release time in UTC (release day 18:00 Mecca = 15:00Z). Upload-Post uploads it then as private, and YouTube itself makes it public at the release time. With `publish_asap`, leave out `youtubePublishAt` (it goes public on upload).
  2. Do not poll or wait for the link (section 0b item 5, section 0c): go on with the Facebook and TikTok posts and the next film.
  3. Then schedule the Short. Its `description` starts with the link line: «🎬 شاهد الفيلم الوثائقي كاملًا: https://www.youtube.com/watch?v=<id>», then the hook, the keywords and the hashtags from publish.json. No `firstComment` (user decision 2026-12-19: the description link is enough). If the film link does not exist yet (the usual case), schedule the Short without it, note `short_link_pending` in scheduled.json, and add it later in this run (or the next) with `edit_scheduled` (platformContent.youtube) before the Short goes out.
  4. Facebook and TikTok are scheduled as before.
- **Record** every request_id and scheduled time in `artifacts/publish/scheduled.json`, and copy it to `.claude/skills/documentary-skills/references/<slug>/`.

## 5. TikTok
TikTok is automatic since 2026-12-15 (Upload-Post Basic, @siyarmedia connected). It is the fourth call in section 4. If `list_users` shows TikTok with `reauth_required: true` or missing, schedule the other three, mark TikTok `waiting_reconnect`, and fall back to the manual route: host the 9:16 render with Higgsfield (`media_upload`, PUT with `If-None-Match: *`, `media_confirm`) and add a row to `films/automation/TIKTOK_QUEUE.md` with the link and caption. Tell the user in the report.

## 6. Report and bookkeeping (always, even when the run stopped early)
0. **Footage ledger:** after a film is published, `footage_check.py add <film_no> <slug> <pixabay.tsv> [freepik.tsv]` and commit `films/automation/footage_used.tsv`.
1. **Usage:** `python3 films/automation/budget.py measure` gives this session's units. Note the value when each film starts and log each film's share (end minus start; a resumed film adds the units of each session that worked on it) with `budget.py log <slug> <units>`, using kind film; in the report give this film's units next to the average of the films before caveman (6.2M) so the user sees the saving; for a part-A-only run, use the slug `publish:<names>`.
2. **Status:**
   - Edit the statuses in `schedule.json` and the matching rows in `SCHEDULE.md` in place. Never rerun `make_schedule.py`: it resets every status.
   - **Update `films/LIBRARY.md` (mandatory, set by the user):** as soon as a film's posts are scheduled or live, move it to «الأفلام المنتهية» with its four links (YouTube film, Short, Facebook, TikTok), set its row in its section to ✅, and update the summary counts. A run that published something and did not update the library is not finished.
3. **Commit and push** to `claude/cool-bohr-jbeom2`. Grep the diff for keys first; never commit `.env`, keys or renders.
4. **Report.** Every time in the report and in notifications is written in Mecca time (توقيت مكة المكرمة), never UTC (set by the user, 2026-12-16). Write the report in Arabic, under 25 lines, to `films/automation/reports/<YYYY-MM-DD>-<slug>.md` and push it with the bookkeeping. Then send the same text with `PushNotification` (the user's phone), and also with `send_message` to the home session (`home_session_id` in `films/automation/agent.json`) if that tool exists in this session. The report gives:
   - what was scheduled or published, with the dates and links;
   - the film produced;
   - the budget status;
   - anything blocked and what the user must do.

## Never
- Publish immediately; always schedule.
- Exceed the TTS or Higgsfield limits.
- Skip a quality gate.
- Print or commit a key.
- Work on a film whose status is not `planned`.
- Produce more than one film in a run.
