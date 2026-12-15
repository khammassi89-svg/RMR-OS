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
   - Copy the skill so it loads: `mkdir -p ~/.claude/skills && cp -r .claude/skills/documentary-skills ~/.claude/skills/`.
3. Check keys and connectors:
   - **Gemini key:** the network proxy injects it for `generativelanguage.googleapis.com`. Run with `export GEMINI_API_KEY=proxy-injected`; the real key never appears.
   - **Pixabay key:** the environment variable `PIXABAY_API_KEY`. Never print it. Search with `python .claude/skills/documentary-skills/scripts/pixabay_search.py "query" ...` and download with `curl`. Pixabay's Cloudflare refuses Python urllib's default client (403, error 1010), so always use curl for pixabay.com; do not fake a browser User-Agent.
   - **Connectors:** Upload-Post (`list_users` shows the profile `default`, with YouTube and the Facebook Page 1385651431306530) and Higgsfield (`balance`).
4. If any of these is missing, go to section 6 (report) and stop. Do not improvise around a missing key.

## 1. Budget gate
- Run `python3 films/automation/budget.py gate`.
- Exit code 1: do part A only (it is cheap), report "budget: film skipped" and stop.
- Also check the external budgets:
  - **Higgsfield:** balance ≥ 80 credits; spend at most 55 credits per film. Try the plan's unlimited models first: one `nano_banana_2` 2k image with `use_unlim: true`; if accepted, make every still and map restyle that way for free. Higgsfield currently refuses unlimited generations from Claude Code, so the fallback is Soul 2.0 (`soul_2`, quality 2k) at 0.12 a still. Map restyles with `nano_banana_2` (2–3 each). Never generate music, audio or video on Higgsfield (ElevenLabs Music, Seedance, Kling…): list every Higgsfield spend in the report, read from `transactions`.
  - **Upload-Post:** Basic plan, unlimited uploads. A film needs 4 uploads.

## 2. Part A: schedule films that are already finished
- In `films/automation/schedule.json`, look at `plan` items with status `produced` whose release is within the next 8 days. Their files are on this machine only if this run made them. Schedule each one as in section 4 and set its status to `scheduled`.
- Skip the `ready` items (omar, khalid). Their renders live on the user's own machine, and the home session schedules them.

## 3. Part B: produce the next film
1. **Pick the film:** the first `plan` item with status `planned`, in slot order. Its `produce_by` should be within 3 days; if it is later, produce it anyway, as being early is fine. Set the status to `producing` and push, so a parallel run cannot take the same film.
2. **Make it** exactly as the documentary skill says, in `/home/user/OpenMontage/projects/<slug>-doc/`:
   - research and script, then `/humanizer:humanizer`;
   - TTS;
   - Pixabay footage, including 8–12 real drone and nature clips (skill section 4);
   - Higgsfield stills;
   - maps, tactics if there is a battle, and ambience; every map plate AI-restyled and passed through `ai_map_plate.py` (skill section 6);
   - Quran verses, if the script quotes any: recited with `quran_clip.py` (al-Minshawi by default, or Dibirov), Basmala first, as `kind: "quran"` sections (skill section 7c). Start build.py from `references/abu-bakr/build.py` or `scripts/build.py`, which carry the verse card;
   - build, with the Siyar watermark;
   - the 16:9 render, the 9:16 render, and the Short (section 13).
3. **TTS cost rule (the user's):** `tts_batch.py` proceeds only if the worst case is under $0.50. If it stops for approval, set the status to `waiting_approval`, report the estimate, and stop. Never pass `--approved` yourself.
4. **Content rules:** no depiction of any Prophet or Companion, people and animals only in real footage, no music, no fire at deaths, and every quote with its named source. A Quran verse is never read by the AI voice: only the reciter, Basmala first (except Surah 9). Check every AI image at full size for people and remove them.
5. **Quality gates.** All must pass before anything is scheduled:
   - `hyperframes check` reports 0 errors in `hf/` and `hf-v/`.
   - You read contact sheets at 12 or more points per cut: no overlaps, no dark or wrong shots, no people in AI images, and the watermark hidden on maps and credits.
   - Loudness of the film is about −16 LUFS, and of the Short about −14 LUFS, with true peak ≤ −1 dB.
   - The film is 6–9 minutes long, the Short is under 60 s, and the TikTok cut is at most 600 s.
   - The credits follow section 9: no tools named, the AI voice credited only as AI-generated, and an «التلاوة» section naming each reciter heard (al-Minshawi / Dibirov) with the source way2quran.com.
   - Every map plate in the film passed `ai_map_plate.py` (or kept its Esri plate after two failed tries, said in the report).
   - Each recitation starts with the Basmala and ends at a verse end, its verse card matches the audio (listen to the first and last 3 s), and nothing else is heard under it: the build log shows the "quran guard … silent apart from the reciter" line.
   If a gate fails and you cannot fix it within this run, set the status to `failed_qa`, report it, and do not publish.
6. **Write `artifacts/publish/publish.json`** as in section 15, and a thumbnail is optional. Then set the status to `produced`.

## 3b. Free images through Claude chat (set by the user, 2026-12-16)
Higgsfield's unlimited models (Nano Banana etc., 2K) are refused in Claude Code but work in an ordinary Claude chat. So the images of each film are made there, by the user, and this run collects them:
1. **Request.** As soon as the script is final, list every AI image the film needs (places and objects, plus the map restyles: upload each Esri plate with `media_upload`/PUT/`media_confirm` and give its cloudfront URL as `ref_url`) in `images.json`, then `python .claude/skills/documentary-skills/scripts/hf_requests.py make <slug> images.json`. Commit and push `films/automation/image_requests/<slug>.md` together with the script (copy `artifacts/script.json` to `.claude/skills/documentary-skills/references/<slug>/`), set the plan status to `waiting_images`, and send a PushNotification: «صور فيلم <title> جاهزة للطلب: افتح https://github.com/khammassi89-svg/RMR-OS/blob/claude/cool-bohr-jbeom2/films/automation/image_requests/<slug>.md وانسخ الرسالة في محادثة Claude».
2. **Meanwhile** do everything that needs no AI image: TTS, footage and drone clips, Quran clips, Esri plates, ambience.
3. **Collect.** Call Higgsfield `show_generations` (type image, size 100; a second page if needed), save the items to a JSON file and run `hf_requests.py match <slug> gens.json --download assets/hf_images`. Map restyles still go through `ai_map_plate.py`. Check every image (people, modern objects) as usual.
4. **Wait.** If images are missing, schedule `send_later` in 60 minutes («continue film <slug>: collect images») and end the turn. When it fires, first check that `/home/user/OpenMontage/projects/<slug>-doc` still exists; if the machine was replaced, rebuild the project from the script in references (the TTS estimate rule applies again).
5. **Deadline.** 12 hours after the request, generate whatever is still missing the paid way (Soul 2.0 2k stills at 0.12, `nano_banana_2` 2k maps at 2) and say so in the report. A film is never stopped for lack of free images.

## 4. Scheduling the publication (Upload-Post, scheduled, so nothing goes out at once)
The user authorized automatic publication on this schedule. Because every post is scheduled at least ~2 days ahead, the user can cancel it in the Upload-Post dashboard or tell their session to cancel.
- **Times** are in Asia/Riyadh. Use the slot's `release` date, and `short` for the Short:
  - YouTube film and TikTok: release day at 18:00;
  - Facebook: release day at 20:00;
  - YouTube Short: the next day at 18:00.
- **Files:** upload the full-quality renders as they are (Basic plan: 5 GB per file). No upload copies.
- **Staging:** `create_media_upload`, then PUT, then `complete_media_upload`, for the film, the TikTok cut, the Short and the SRT (as a subtitle). PUT right after each create: the PUT URL expires in about 15 minutes.
- **Publishing calls:** four `upload_video` calls with `scheduledDate` (ISO) and `timezone: "Asia/Riyadh"`, with the options in `publishing.md`:
  - YouTube film: public, category 27, tags, synthetic media true, not made for kids, Arabic, subtitles;
  - YouTube Short: the same without subtitles, `#Shorts` in the title;
  - Facebook: page id and media type VIDEO;
  - TikTok: caption as `title`, public, AI-generated label on, Duet and Stitch off, comments on.
- **Record** every request_id and scheduled time in `artifacts/publish/scheduled.json`, and copy it to `.claude/skills/documentary-skills/references/<slug>/`.

## 5. TikTok
TikTok is automatic since 2026-12-15 (Upload-Post Basic, @siyarmedia connected). It is the fourth call in section 4. If `list_users` shows TikTok with `reauth_required: true` or missing, schedule the other three, mark TikTok `waiting_reconnect`, and fall back to the manual route: host the 9:16 render with Higgsfield (`media_upload`, PUT with `If-None-Match: *`, `media_confirm`) and add a row to `films/automation/TIKTOK_QUEUE.md` with the link and caption. Tell the user in the report.

## 6. Report and bookkeeping (always, even when the run stopped early)
1. **Usage:** `python3 films/automation/budget.py measure` gives this session's units. Log them with `budget.py log <slug> <units>`, using kind film; for a part-A-only run, use the slug `publish:<names>`.
2. **Status:**
   - Edit the statuses in `schedule.json` and the matching rows in `SCHEDULE.md` in place. Never rerun `make_schedule.py`: it resets every status.
   - **Update `films/LIBRARY.md` (mandatory, set by the user):** as soon as a film's posts are scheduled or live, move it to «الأفلام المنتهية» with its four links (YouTube film, Short, Facebook, TikTok), set its row in its section to ✅, and update the summary counts. A run that published something and did not update the library is not finished.
3. **Commit and push** to `claude/cool-bohr-jbeom2`. Grep the diff for keys first; never commit `.env`, keys or renders.
4. **Report.** Write the report in Arabic, under 25 lines, to `films/automation/reports/<YYYY-MM-DD>-<slug>.md` and push it with the bookkeeping. Then send the same text with `PushNotification` (the user's phone), and also with `send_message` to the home session (`home_session_id` in `films/automation/agent.json`) if that tool exists in this session. The report gives:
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
