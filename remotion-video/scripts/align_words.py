"""Word timings for captions: Whisper word times mapped onto the script's own words.

  python3 -I scripts/align_words.py public/oasis/script.txt public/oasis > src/Oasis/words.json
Whisper misspells dialect, so the captions show the script text; Whisper only supplies the times.
"""
import difflib, json, re, subprocess, sys
from pathlib import Path
import numpy as np
from faster_whisper import WhisperModel

script, folder = Path(sys.argv[1]), Path(sys.argv[2])
parts = [p.strip() for p in script.read_text().split("\n\n") if p.strip()]
model = WhisperModel("small", device="cpu", compute_type="int8")
norm = lambda w: re.sub(r"[^ء-ي0-9]", "", w).replace("أ", "ا").replace("إ", "ا").replace("ة", "ه").replace("ى", "ي")
out = []
for n, text in enumerate(parts, 1):
    wav = folder / f"vo{n}.wav"
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(wav), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout
    audio = np.frombuffer(pcm, np.float32)
    segs, _ = model.transcribe(audio, language="ar", word_timestamps=True)
    hw = [(w.word.strip(), w.start, w.end) for s in segs for w in s.words]
    sw = text.split()
    a, b = [norm(w) for w in sw], [norm(w[0]) for w in hw]
    times = [None] * len(sw)
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag in ("equal", "replace"):
            for k in range(i2 - i1):
                j = j1 + min(k * max(1, j2 - j1) // max(1, i2 - i1), j2 - j1 - 1) if j2 > j1 else None
                if j is not None:
                    times[i1 + k] = (hw[j][1], hw[j][2])
    dur = len(audio) / 16000
    known = [i for i, t in enumerate(times) if t]
    for i in range(len(sw)):  # fill gaps by interpolation between known words
        if times[i] is None:
            prev = max([k for k in known if k < i], default=None); nxt = min([k for k in known if k > i], default=None)
            t0 = times[prev][1] if prev is not None else 0.0
            t1 = times[nxt][0] if nxt is not None else dur
            lo = prev if prev is not None else -1; hi = nxt if nxt is not None else len(sw)
            s = t0 + (t1 - t0) * (i - lo - 0.5) / (hi - lo - 1 + 1e-9) if hi - lo > 1 else t0
            times[i] = (s, s + 0.3)
    out.append({"part": n, "duration": round(dur, 3), "words": [{"w": w, "s": round(t[0], 3), "e": round(t[1], 3)} for w, t in zip(sw, times)]})
    print(f"part {n}: {len(sw)} words, {len(known)} timed by Whisper", file=sys.stderr)
print(json.dumps(out, ensure_ascii=False, indent=1))
