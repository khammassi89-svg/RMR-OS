"""Check the narration WAVs for broken flow, and fix long pauses.

Run in the project folder after align.py (it reads artifacts/script.json,
artifacts/word_times.json and hf/assets/audio/<sid>.wav):

  python voice_check.py          report only; exit 1 when a section has a problem
  python voice_check.py --fix    also shorten each over-long pause in place
                                 (the original is kept as <sid>.orig.wav); then run
                                 align.py and build.py again

What it flags, per narration section:
  pause   silence longer than the limit for its place in the text:
          0.9 s inside a clause, 1.2 s after a comma, 1.6 s after . ? ! :
          (normal Gemini pauses are 0.4-0.8 s; tested on Khalid, Omar, Saladin)
          (Gemini TTS sometimes stops for 1-2 s in the middle of a sentence,
          e.g. Nur al-Din 0:52 "وكانت ... دمشق"; viewers hear it as a cut)
  edge    more than 0.8 s of silence before the first word or 1.0 s after the last
  clip    samples at full scale
  words   whisper matched under 92% of the script words: a word was dropped,
          repeated or garbled; --fix cannot repair this, so re-voice that section
"""
import json, os, re, shutil, sys, wave
import numpy as np

FIX = "--fix" in sys.argv
LIM_MID, LIM_COMMA, LIM_END = 0.9, 1.2, 1.6
KEEP = {LIM_MID: 0.3, LIM_COMMA: 0.45, LIM_END: 0.7}      # pause length after the fix
WIN = 0.01


def read(p):
    with wave.open(p) as w:
        sr, ch, sw = w.getframerate(), w.getnchannels(), w.getsampwidth()
        x = np.frombuffer(w.readframes(w.getnframes()), {2: np.int16, 4: np.int32}[sw]).astype(np.float32)
    x /= 32768.0 if sw == 2 else 2147483648.0
    return x.reshape(-1, ch), sr, sw


def write(p, x, sr, sw):
    with wave.open(p, "wb") as w:
        w.setnchannels(x.shape[1]); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())


def silences(x, sr):
    m = np.abs(x).max(1)
    n = int(sr * WIN); k = len(m) // n
    db = 20 * np.log10(np.sqrt((x[:k * n].mean(1).reshape(k, n) ** 2).mean(1)) + 1e-9)
    speech = db[db > db.max() - 30]
    thr = np.median(speech) - 26 if len(speech) else -45     # relative to this voice's level
    q = db < thr
    out, i = [], 0
    while i < k:
        if q[i]:
            j = i
            while j < k and q[j]: j += 1
            out.append((i * WIN, j * WIN)); i = j
        else: i += 1
    return out, k * WIN


def limit_for(word):
    if re.search(r"[.!?؟:]$", word): return LIM_END
    if re.search(r"[،,؛;]$", word): return LIM_COMMA
    return LIM_MID


S = json.load(open("artifacts/script.json"))
WT = json.load(open("artifacts/word_times.json")) if os.path.exists("artifacts/word_times.json") else {}
bad = 0
for s in S:
    if s.get("kind") == "quran": continue
    p = f"hf/assets/audio/{s['id']}.wav"
    if not os.path.exists(p): print(s["id"], "missing wav"); bad += 1; continue
    x, sr, sw = read(p)
    sil, dur = silences(x, sr)
    words = WT.get(s["id"]) or []
    probs, cuts = [], []
    for a, b in sil:
        L = b - a
        if a <= 0.02:
            if L > 0.8: probs.append(f"edge: {L:.2f}s before the first word"); cuts.append((a, b, 0.3))
            continue
        if b >= dur - 0.02:
            if L > 1.0: probs.append(f"edge: {L:.2f}s after the last word"); cuts.append((a, b, 0.5))
            continue
        prev = [w for w in words if w[2] <= a + 0.15]
        lim = limit_for(prev[-1][0]) if prev else LIM_COMMA
        if L > lim:
            after = prev[-1][0] if prev else "?"
            probs.append(f"pause {L:.2f}s at {a:.2f}s after «{after}» (limit {lim}s)")
            cuts.append((a, b, KEEP[lim]))
    if (np.abs(x) > 0.999).sum() > 10: probs.append("clip: samples at full scale")
    if words:
        sm = sum(1 for w in words if w[2] - w[1] > 0.04) / max(len(words), 1)
        if sm < 0.92: probs.append(f"words: only {sm:.0%} of the script words found; re-voice this section")
    if not probs: continue
    bad += 1
    print(s["id"], "| " + " | ".join(probs))
    if FIX and cuts:
        if not os.path.exists(p.replace(".wav", ".orig.wav")): shutil.copy(p, p.replace(".wav", ".orig.wav"))
        f = int(0.02 * sr); parts, pos = [], 0
        for a, b, keep in cuts:
            mid = (a + b) / 2
            cut_from, cut_to = int(a * sr) + int(keep / 2 * sr), int(b * sr) - int(keep / 2 * sr)
            if cut_to - cut_from < 2 * f: continue
            seg = x[pos:cut_from].copy(); seg[-f:] *= np.linspace(1, 0, f)[:, None]
            parts.append(seg); pos = cut_to
            nxt = x[pos:pos + f]; nxt *= np.linspace(0, 1, len(nxt))[:, None]
        parts.append(x[pos:])
        y = np.concatenate(parts)
        write(p, y, sr, sw)
        print(f"   fixed: {dur:.2f}s -> {len(y) / sr:.2f}s (original kept as {s['id']}.orig.wav)")
print("voice check:", "clean" if not bad else f"{bad} section(s) flagged" + ("; fixed pauses, now run align.py and build.py" if FIX else ""))
sys.exit(1 if bad and not FIX else 0)
