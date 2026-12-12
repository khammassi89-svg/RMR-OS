"""Free narration with Microsoft Edge voices (edge-tts), plus word timings for captions. No API key.

  python3 -I scripts/edge_tts_parts.py public/hyena/script.txt public/hyena src/Hyena/words.json \
      --voice ar-SA-HamedNeural --rate +0% --pitch +0Hz

Writes vo1.wav, vo2.wav ... (one per paragraph) and words.json in the shape align_words.py makes.
The captions show the script's own words; edge-tts WordBoundary events supply the times.
Note: Microsoft publishes no commercial-use terms for these voices (see reports/).
"""
import argparse, asyncio, difflib, json, os, re, ssl, subprocess, sys
from pathlib import Path

import edge_tts
import edge_tts.communicate as cm
import edge_tts.network as net

# Behind a TLS-inspecting proxy, trust its CA bundle (harmless elsewhere).
ca = os.environ.get("SSL_CERT_FILE") or ("/root/.ccr/ca-bundle.crt" if Path("/root/.ccr/ca-bundle.crt").exists() else None)
if ca:
    ctx = ssl.create_default_context(cafile=ca)
    net.SSL_CTX = ctx
    cm.SSL_CTX = ctx

ap = argparse.ArgumentParser()
ap.add_argument("script"); ap.add_argument("outdir"); ap.add_argument("words_json")
ap.add_argument("--voice", default="ar-SA-HamedNeural")
ap.add_argument("--rate", default="+0%"); ap.add_argument("--pitch", default="+0Hz")
a = ap.parse_args()

norm = lambda w: re.sub(r"[^ء-ي0-9]", "", w).replace("أ", "ا").replace("إ", "ا").replace("ة", "ه").replace("ى", "ي")
parts = [p.strip() for p in Path(a.script).read_text().split("\n\n") if p.strip()]
out_dir = Path(a.outdir); out_dir.mkdir(parents=True, exist_ok=True)


async def speak(text: str, mp3: Path):
    comm = edge_tts.Communicate(text, a.voice, rate=a.rate, pitch=a.pitch, boundary="WordBoundary")
    marks = []
    with open(mp3, "wb") as f:
        async for ch in comm.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
            elif ch["type"] == "WordBoundary":  # offsets are in 100 ns ticks
                marks.append((ch["text"], ch["offset"] / 1e7, (ch["offset"] + ch["duration"]) / 1e7))
    return marks


out = []
for n, text in enumerate(parts, 1):
    mp3, wav = out_dir / f"vo{n}.mp3", out_dir / f"vo{n}.wav"
    for attempt in range(4):
        try:
            marks = asyncio.run(speak(text, mp3)); break
        except Exception as e:  # the service drops connections now and then
            print(f"part {n} attempt {attempt + 1} failed: {e}", file=sys.stderr)
    else:
        sys.exit(f"part {n}: edge-tts failed; try `pip install -U edge-tts`")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp3), "-ar", "24000", "-ac", "1", str(wav)], check=True)
    mp3.unlink()
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(wav)], capture_output=True, text=True).stdout)
    sw = text.split()
    sa, sb = [norm(w) for w in sw], [norm(m[0]) for m in marks]
    times = [None] * len(sw)
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, sa, sb, autojunk=False).get_opcodes():
        if tag in ("equal", "replace") and j2 > j1:
            for k in range(i2 - i1):
                j = j1 + min(k * (j2 - j1) // (i2 - i1), j2 - j1 - 1)
                times[i1 + k] = marks[j][1:]
    last = 0.0
    for i in range(len(sw)):  # any word left untimed starts where the previous one ended
        if times[i] is None:
            times[i] = (last, last + 0.3)
        last = times[i][1]
    timed = sum(1 for m in marks)
    out.append({"part": n, "duration": round(dur, 3), "words": [{"w": w, "s": round(t[0], 3), "e": round(t[1], 3)} for w, t in zip(sw, times)]})
    print(f"part {n}: {dur:.2f}s, {len(sw)} words, {timed} boundaries", file=sys.stderr)

Path(a.words_json).parent.mkdir(parents=True, exist_ok=True)
Path(a.words_json).write_text(json.dumps(out, ensure_ascii=False, indent=1))
