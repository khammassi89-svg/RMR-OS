"""Narration within the Gemini free tier (10 requests/day): 3 sections per request,
then cut the group WAV back into per-section WAVs at the whisper-aligned boundaries.
Usage: GEMINI_API_KEY=... python tts_batch.py   (re-runnable: finished groups are skipped)"""
import json, os, re, subprocess, sys, difflib
import soundfile as sf

S = json.load(open("artifacts/script.json"))
GROUPS = [S[i:i + 3] for i in range(0, len(S), 3)]
os.makedirs("raw/tts", exist_ok=True)


def tts(text, out):
    for attempt in range(3):
        if os.path.exists(out) and os.path.getsize(out) > 10000:
            return True
        r = subprocess.run(["timeout", "240", sys.executable, "-c",
            "import sys;sys.path.insert(0,'/home/user/OpenMontage');from tools.audio.gemini_tts import GeminiTTS;"
            "r=GeminiTTS().execute({'text':sys.argv[1],'voice_id':'en-us-arlo','style':'Narration','output_path':sys.argv[2]});print(getattr(r,'success',r))",
            text, os.path.abspath(out)], cwd="/home/user/OpenMontage", capture_output=True, text=True)
        print(os.path.basename(out), attempt, r.returncode, (r.stdout + r.stderr)[-200:].replace("\n", " "), flush=True)
        if "429" in r.stdout + r.stderr or "RESOURCE_EXHAUSTED" in r.stdout + r.stderr:
            sys.exit("quota exhausted; run again after the daily reset")
    return os.path.exists(out)


def norm(w):
    w = re.sub(r'[ً-ْٰـ]', '', w); w = re.sub(r'[^\w]', '', w)
    return re.sub('[إأآا]', 'ا', w).replace('ة', 'ه').replace('ى', 'ي')


model = None
for gi, g in enumerate(GROUPS):
    if all(os.path.exists(f"hf/assets/audio/{s['id']}.wav") and not os.path.exists(f"hf/assets/audio/{s['id']}.placeholder") for s in g):
        continue
    gw = f"raw/tts/group{gi}.wav"
    if not tts("\n\n".join(s["text"] for s in g), gw):
        sys.exit(f"group {gi} failed")
    if model is None:
        from faster_whisper import WhisperModel
        model = WhisperModel('small', device='cpu', compute_type='int8')
    segs, _ = model.transcribe(gw, language='ar', word_timestamps=True, beam_size=5)
    ww = [(w.word.strip(), w.start, w.end) for sg in segs for w in sg.words]
    words, owner = [], []
    for si, s in enumerate(g):
        for w in s["text"].split():
            words.append(norm(w)); owner.append(si)
    b = [norm(x[0]) for x in ww]
    first, last = {}, {}
    for blk in difflib.SequenceMatcher(None, words, b, autojunk=False).get_matching_blocks():
        for k in range(blk.size):
            si = owner[blk.a + k]; t0, t1 = ww[blk.b + k][1], ww[blk.b + k][2]
            first.setdefault(si, t0); last[si] = t1
    audio, sr = sf.read(gw)
    cuts = [0.0]
    for si in range(1, len(g)):
        cuts.append((last[si - 1] + first[si]) / 2)
    cuts.append(len(audio) / sr)
    for si, s in enumerate(g):
        a, z = int(cuts[si] * sr), int(cuts[si + 1] * sr)
        sf.write(f"hf/assets/audio/{s['id']}.wav", audio[a:z], sr)
        ph = f"hf/assets/audio/{s['id']}.placeholder"
        if os.path.exists(ph):
            os.remove(ph)
        print("cut", s["id"], round(cuts[si], 2), round(cuts[si + 1], 2), flush=True)
print("ALLDONE")
