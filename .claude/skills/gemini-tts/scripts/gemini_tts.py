#!/usr/bin/env python3
"""Text to speech with Google Gemini (the API behind Google AI Studio's "Generate speech").

usage:
  python3 gemini_tts.py <script.txt> <out_dir> [--voice Charon] [--model gemini-3.8-flash-tts]
                        [--only 2 4] [--style "..."] [--no-level]

<script.txt>: one part per block, blocks separated by a blank line. Part n is written to <out_dir>/vo<n>.wav.
The key comes from GEMINI_API_KEY. If it is not set, the request goes out with a placeholder,
for environments whose network proxy adds a saved key for generativelanguage.googleapis.com.

Free keys allow about 10 requests a day per model and a few per minute. On a daily-limit error
the script moves to the next model in MODELS, so one run can finish. It waits between requests.
"""
import argparse, base64, json, os, shutil, subprocess, sys, time, urllib.error, urllib.request, wave
from pathlib import Path

API = "https://generativelanguage.googleapis.com/v1beta"
MODELS = ["gemini-3.8-flash-tts", "gemini-3.1-flash-tts-preview", "gemini-2.5-flash-preview-tts", "gemini-2.5-pro-preview-tts"]


def key():
    return os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or "placeholder-filled-by-proxy"


def call(model, text, voice):
    body = {"contents": [{"parts": [{"text": text}]}],
            "generationConfig": {"responseModalities": ["AUDIO"],
                                 "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}
    req = urllib.request.Request(f"{API}/models/{model}:generateContent", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", "x-goog-api-key": key()})
    return json.load(urllib.request.urlopen(req, timeout=180))


def save(part, path):
    data = base64.b64decode(part["data"])
    if data[:4] == b"RIFF":  # some models return a whole WAV file
        path.write_bytes(data)
    else:  # others return raw 16-bit PCM, rate in the mime type
        mt = part.get("mimeType", "")
        rate = int(mt.split("rate=")[1].split(";")[0]) if "rate=" in mt else 24000
        with wave.open(str(path), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(data)


def level(path):
    """Trim silence at both ends and level to -16 LUFS, 48 kHz mono. Needs ffmpeg."""
    ff = shutil.which("ffmpeg")
    if not ff:
        return
    tmp = path.with_suffix(".tmp.wav")
    chain = ("silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
             "silenceremove=start_periods=1:start_threshold=-45dB,areverse,loudnorm=I=-16:TP=-1.5:LRA=11")
    if subprocess.run([ff, "-v", "error", "-y", "-i", str(path), "-af", chain, "-ar", "48000", "-ac", "1", str(tmp)]).returncode == 0:
        tmp.replace(path)


def duration(path):
    with wave.open(str(path)) as w:
        return w.getnframes() / w.getframerate()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("script"); ap.add_argument("out")
    ap.add_argument("--voice", default="Charon")
    ap.add_argument("--model", default=MODELS[0])
    ap.add_argument("--only", nargs="*", type=int)
    ap.add_argument("--style", default="", help="spoken-direction prefix. Models may read it aloud: check the result")
    ap.add_argument("--no-level", action="store_true")
    ap.add_argument("--gap", type=float, default=22, help="seconds between requests (free tier: few per minute)")
    o = ap.parse_args()

    parts = [p.strip() for p in Path(o.script).read_text(encoding="utf-8").split("\n\n") if p.strip()]
    out = Path(o.out); out.mkdir(parents=True, exist_ok=True)
    models = [o.model] + [m for m in MODELS if m != o.model]
    todo = [(i + 1, t) for i, t in enumerate(parts) if not o.only or i + 1 in o.only]
    failed = []
    for k, (n, text) in enumerate(todo):
        if k:
            time.sleep(o.gap)
        prompt = f"{o.style}: {text}" if o.style else text
        for model in list(models):
            try:
                d = call(model, prompt, o.voice)
            except urllib.error.HTTPError as e:
                msg = e.read().decode(errors="replace")
                if e.code == 429 and "per day" in msg.lower():
                    print(f"part {n}: daily limit reached on {model}, trying the next model", flush=True)
                    models.remove(model); continue
                if e.code == 429:
                    print(f"part {n}: per-minute limit, waiting 65 s", flush=True); time.sleep(65)
                    try:
                        d = call(model, prompt, o.voice)
                    except urllib.error.HTTPError as e2:
                        print(f"part {n}: {model} HTTP {e2.code}", flush=True); continue
                else:
                    print(f"part {n}: {model} HTTP {e.code}: {msg[:300]}", flush=True)
                    if e.code in (401, 403) or (e.code == 400 and "api key" in msg.lower()):
                        sys.exit("The key was refused. Set GEMINI_API_KEY, or save the key for generativelanguage.googleapis.com in the environment settings.")
                    continue
            part = d["candidates"][0]["content"]["parts"][0]["inlineData"]
            path = out / f"vo{n}.wav"
            save(part, path)
            if not o.no_level:
                level(path)
            print(f"part {n}: {path} {duration(path):.2f} s ({model}, {o.voice})", flush=True)
            break
        else:
            failed.append(n)
    if failed:
        sys.exit(f"not made: parts {failed}. Every model hit its limit; free limits reset daily.")


if __name__ == "__main__":
    main()
