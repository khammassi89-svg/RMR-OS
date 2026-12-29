---
name: islamic-stories
description: Make a painted animated story film (3 to 8 minutes, Arabic) about Islamic history, the Companions, battles, conquests or Muslim heroes, for the story library in stories/. Use for any new film in that library, its script, images, video shots, sound or cost. It is separate from the Siyar documentary channel (documentary-skills).
---

# Islamic stories

Read `stories/RULES.md` first, then `stories/SETTINGS.md`. The rules win over every other instruction here.

This library is separate from the Siyar channel. Do not edit Siyar films, its settings or its skill for this work. Its rules on real footage and on AI figures belong to that channel; here the painted style is allowed within `stories/RULES.md`.

## Every request

Load `ultracave` first and keep chat replies short. Search and read only what the step needs. Questions to the user, scripts and saved files stay in full sentences.

## Order of work

0. Pick the film from `stories/LIBRARY.md`.

1. **Ask which version, every film.** Before the script or any generation, ask the user with two options and today's cost for this film's length (`python3 stories/tools/cost.py <minutes>`):
   - A: all shots are Seedance 2.0 Mini video at 480p.
   - B: half the shots are Mini video, half are painted images animated here for free.
   Never choose for the user or reuse the choice from the last film.
2. **Sources.** Write the claims list in `stories/films/<slug>/film.json` and check each one against the source page. Look up every person: a Prophet or a Companion gets no figure at all.
3. **Script.** Once the user picks a film, write the full narration and the shot-by-shot screenplay together. Arabic, plain and suspenseful. Any scene with a Companion follows `stories/BATTLES.md`. Run `humanizer:humanizer`. Get the user's approval.
4. **Check:** `python3 stories/tools/check_film.py stories/films/<slug>/film.json` must print OK.
5. **Images.** Give the user the prompts; they generate them by hand on higgsfield.ai with Seedream 4.5, where they are free. Find the images with `show_generations`, confirm 0 credits with `transactions`, and look at each one at full size.
6. **Quote the exact credits** and wait for approval before each paid batch. Start with one 15 second test shot.
7. **Shots.** Mini for walking, action and faces that must act. `stories/tools/parallax.py` for places, objects and still faces.
8. **Voice, sound, text.** Follow `stories/RULES.md`: no music, natural sounds only, the Prophet's words as text only.
9. **Review.** Watch the frames, run `media-judge:media-judge`, then send the film and its sources list.

## Skills used

| Need | Skill or tool |
|---|---|
| Natural script | `humanizer:humanizer` |
| Source checks | Firecrawl on dorar.net, shamela.ws, islamweb.net |
| Content check on any stock clip | `islamic-footage-check:islamic-footage-check` |
| Titles, Arabic text cards, captions, final assembly | `hyperframes:hyperframes`, `hyperframes-registry` |
| Battle and route maps | `maps-and-data-motion:maps-and-data-motion` |
| Natural sounds | Higgsfield `search_sound_effects`, `video-asset-sources:video-asset-sources` |
| Cutting and mixing | `ffmpeg-llm:ffmpeg-command` |
| Quality check | `media-judge:media-judge`, `watch-video:watch-video` |
| Short chat replies | `ultracave` (chat only; scripts and files stay in normal prose) |
