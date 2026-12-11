---
name: gemini-tts
description: Make a voiceover or narration with Google Gemini text-to-speech (the API behind Google AI Studio "Generate speech"), including Arabic and Tunisian, then check it and lay it on a video. Use when the user wants a voice, narrator, voiceover or spoken script for a video (Remotion, stickman or any MP4), says "AI Studio", "Gemini TTS", "صوت", "راوي", "تعليق صوتي", or wants a script read in Arabic.
---

# Gemini text-to-speech for videos

Turns a script into one WAV per part with a Gemini voice, checks the words with Whisper, and places the parts on the video. Free Gemini keys work.

Scripts are in `scripts/` next to this file. Call this folder `SKILL`.

## 1. The key

The script reads `GEMINI_API_KEY`. Never write the key into a file, a commit, a skill or a log.

- Best: the key is saved as a network secret in the cloud environment settings: host `generativelanguage.googleapis.com`, header `x-goog-api-key`. Nothing else is needed, the proxy adds it. Check with `curl -s -o /dev/null -w "%{http_code}" https://generativelanguage.googleapis.com/v1beta/models?pageSize=1`: 200 means saved, 403 means not.
- If it is not saved and a credential tool exists, offer the secure form (request_credential) for that host and header. Never ask for the key in chat.
- If the user pastes a key in chat anyway, pass it only as an environment variable on the command (`GEMINI_API_KEY='...' python3 ...`), never into a file, and tell them to revoke it and make a new one afterwards.

## 2. Write the script

- One file, one part per block, a blank line between blocks. Part n becomes `vo<n>.wav`. One part per scene makes placing it easy.
- Match the language the user writes in. Tunisian works; if pronunciation is poor, offer simple Modern Standard Arabic, which the voices read better.
- Fit the length: Arabic storytelling runs about 2 to 2.5 words a second. Give each part a time budget from its scene.
- **Do not put style directions in the text.** Gemini reads them aloud ("Say warmly: ..." gets spoken). Developer/system instructions are refused by the TTS models. Send the story text only; the voice choice sets the tone. `--style` exists for tests, check its output.

## 3. Generate

```
python3 SKILL/scripts/gemini_tts.py script.txt public/audio --voice Charon
python3 SKILL/scripts/gemini_tts.py script.txt public/audio --only 2 4    # redo some parts
```

Output is trimmed of silence and levelled to -16 LUFS, 48 kHz mono (needs ffmpeg).

Voices: Charon (calm male narrator, default), Puck (lively male), Kore (firm female), Aoede (warm female), Fenrir (excitable), Orus (deep). Keep one voice for the whole video.

Limits on a free key: about 10 requests a day per model and a few per minute. The script waits 22 s between requests and, when a model's daily limit is hit, moves to the next model. Tell the user when a part came from a different model, because the voice can sound slightly different; it can be redone after the daily reset.

## 4. Check it (you cannot listen)

```
python3 -I SKILL/scripts/check_speech.py --lang ar public/audio/vo*.wav
python3 -I SKILL/scripts/check_speech.py --lang ar --words public/audio/vo2.wav   # word times
```

Confirm each part says only the script text, with no spoken directions, and nothing is cut. Whisper misspells Tunisian words, so judge by meaning. Say plainly that you checked by transcript, not by ear.

## 5. Put it on the video

- Time the picture to the voice, not the reverse: use `--words` to find the key words and move the matching actions onto them (a lift on "رفع", a reveal on "فجأة"). Lengthen a scene when its part is longer.
- Remotion: in each scene, `<Audio name="Narration" from={startFrame} volume={0.72} src={staticFile("audio/vo1.wav")} />`, and duck the scene's music/effects under it: `volume={(f) => interpolate(f, [start - 6, start + 4, end, end + 12], [1, 0.42, 0.42, 1], {extrapolateLeft: "clamp", extrapolateRight: "clamp"})}`.
- Stickman films: join the parts into one `vo.wav` and use `VOICE = "vo.wav"` in the film's `audio_mix.py`.
- Measure the final file: about -16 LUFS and peak under -1 dBFS (`ffmpeg -i out.mp4 -af ebur128=peak=true -f null -`). Lower the narration volume if it clips. Transcribe the final mix once to confirm every line is there.

## Delivery note

Name the voice and model used for each part, the measured loudness, and that the user should listen for pronunciation. Suggest respelling a word in the script if it comes out wrong.
