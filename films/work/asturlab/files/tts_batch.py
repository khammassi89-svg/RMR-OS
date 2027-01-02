"""Narration within the Gemini free tier (10 requests/day): 3 sections per request,
then cut the group WAV back into per-section WAVs at the whisper-aligned boundaries.
Key: GOOGLE_API_KEY in OpenMontage .env (or GEMINI_API_KEY in the environment).
Usage: python tts_batch.py              -> prints the cost estimate; generates at once only if the
                                           worst case (every retry used) is under AUTO_LIMIT ($0.50)
       python tts_batch.py --approved   -> generates, after the user approved an estimate at or over the limit
Re-runnable: finished groups are skipped."""
import json, os, re, subprocess, sys, difflib
import soundfile as sf

S = [s for s in json.load(open("artifacts/script.json")) if s.get("kind") != "quran"]  # Quran audio: quran_clip.py
GROUPS = [S[i:i + 3] for i in range(0, len(S), 3)]
os.makedirs("raw/tts", exist_ok=True)


def tts(text, out):
    for attempt in range(3):
        if os.path.exists(out) and os.path.getsize(out) > 10000:
            return True
        r = subprocess.run(["timeout", "100", sys.executable, "-c",
            "import sys;sys.path.insert(0,'/home/user/OpenMontage');import tools.google_credentials as gc;_g=gc.get_genai_client;"
            "gc.get_genai_client=lambda http_options=None,**k:_g(http_options=http_options or {'api_version':'v1beta'},**k);"
            "from tools.audio.gemini_tts import GeminiTTS;"
            "r=GeminiTTS().execute({'text':sys.argv[1],'voice_id':'en-us-arlo','style':'Narration','model_id':'"+os.getenv("TTS_MODEL","gemini-3.8-flash-tts")+"','output_path':sys.argv[2]});print(getattr(r,'success',r))",
            text, os.path.abspath(out)], cwd="/home/user/OpenMontage", capture_output=True, text=True)
        print(os.path.basename(out), attempt, r.returncode, (r.stdout + r.stderr)[-200:].replace("\n", " "), flush=True)
        if "429" in r.stdout + r.stderr or "RESOURCE_EXHAUSTED" in r.stdout + r.stderr:
            sys.exit("quota exhausted; run again after the daily reset")
        if r.returncode == 124:   # the SDK retries a 429 silently, and every retry counts against the 100 requests a day
            sys.exit("timed out, probably a silent 429: check the quota with one curl before running again")
    return os.path.exists(out)


def norm(w):
    w = re.sub(r'[ً-ْٰـ]', '', w); w = re.sub(r'[^\w]', '', w)
    return re.sub('[إأآا]', 'ا', w).replace('ة', 'ه').replace('ى', 'ي')


# ---------- cost estimate (countTokens is free) ----------
import datetime, urllib.request
def key():
    k = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not k and os.path.exists("/home/user/OpenMontage/.env"):
        for line in open("/home/user/OpenMontage/.env"):
            if line.startswith("GOOGLE_API_KEY="):
                k = line.split("=", 1)[1].strip()
    return k or "proxy-injected"   # in the agent environment the network proxy adds the real key to x-goog-api-key
PENDING = [gi for gi, g in enumerate(GROUPS) if not all(
    os.path.exists(f"hf/assets/audio/{s['id']}.wav") and not os.path.exists(f"hf/assets/audio/{s['id']}.placeholder") for s in g)]
paid_2026 = datetime.date.today() <= datetime.date(2026, 12, 31)
LITE = "lite" in os.getenv("TTS_MODEL", "")                     # prices read on ai.google.dev/gemini-api/docs/pricing, 2027-01-02
P_IN, P_OUT = (0.50, 6.00 if LITE else 9.00) if paid_2026 else (1.00, 12.00 if LITE else 18.00)   # USD per 1M tokens, paid tier of the model in use
WPS = 1.67                                                    # Arabic narration, words per second (measured)
tin = tout = 0
for gi in PENDING:
    t = "\n\n".join(s["text"] for s in GROUPS[gi])
    req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash-tts:countTokens",
        data=json.dumps({"contents": [{"parts": [{"text": t}]}]}).encode(), headers={"x-goog-api-key": key(), "Content-Type": "application/json"})
    tin += json.load(urllib.request.urlopen(req))["totalTokens"] + 60        # + style prompt
    tout += len(t.split()) / WPS * 25                                         # 25 audio tokens per second
cost = tin * P_IN / 1e6 + tout * P_OUT / 1e6
print(f"requests: {len(PENDING)}  text tokens: {tin}  audio: ~{tout/25/60:.1f} min ({int(tout)} tokens)")
print(f"estimated cost (paid tier): ${cost:.3f}  ·  with every retry used (x3): ${cost*3:.3f}  ·  free tier: $0 (10 requests/day)")
AUTO_LIMIT = 0.50   # user's rule: under $0.50 go ahead and report the cost; at or over it, wait for approval
worst = cost * 3
if worst < AUTO_LIMIT:
    print(f"worst case ${worst:.3f} < ${AUTO_LIMIT:.2f}: generating without asking (report the amount to the user)")
elif "--approved" not in sys.argv:
    sys.exit(f"worst case ${worst:.3f} >= ${AUTO_LIMIT:.2f}: show the estimate to the user, run again with --approved once they agree")
os.environ.setdefault("GEMINI_API_KEY", key())

from concurrent.futures import ThreadPoolExecutor   # after the cost gate: the requests run together, the cutting below stays in order
with ThreadPoolExecutor(5) as ex:
    list(ex.map(lambda gi: tts("\n\n".join(s["text"] for s in GROUPS[gi]), f"raw/tts/group{gi}.wav"), PENDING))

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
    mono = audio if audio.ndim == 1 else audio.mean(1); h = int(.02 * sr)
    en = [float((mono[k * h:(k + 1) * h] ** 2).mean()) for k in range(len(mono) // h)]
    cuts = [0.0]
    for si in range(1, len(g)):   # the quietest 0.18 s near whisper's boundary: its word times can be 0.6 s off (film 39 lost a word end)
        k = round((last[si - 1] + first[si]) / 2 / .02); r = range(max(4, k - 35), min(len(en) - 4, k + 35))
        cuts.append(min(r, key=lambda j: sum(en[j - 4:j + 5])) * .02 + .01)
    cuts.append(len(audio) / sr)
    for si, s in enumerate(g):
        a, z = int(cuts[si] * sr), int(cuts[si + 1] * sr)
        sf.write(f"hf/assets/audio/{s['id']}.wav", audio[a:z], sr)
        ph = f"hf/assets/audio/{s['id']}.placeholder"
        if os.path.exists(ph):
            os.remove(ph)
        print("cut", s["id"], round(cuts[si], 2), round(cuts[si + 1], 2), flush=True)
print("ALLDONE")
