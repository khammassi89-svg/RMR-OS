#!/usr/bin/env python3
"""Build the HyperFrames documentary 'Al-Biruni' from a shot plan.

Writes hf/index.html and hf/compositions/map.html, plus artifacts/credits.json
and an SRT subtitle file.
"""
import re, json, os, subprocess, html

ROOT = os.path.dirname(os.path.abspath(__file__))
HF = os.path.join(ROOT, "hf")
SCRIPT = json.load(open(os.path.join(ROOT, "artifacts/script.json")))
TEXT = {s["id"]: s for s in SCRIPT}

def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))

AUD = {s["id"]: dur(os.path.join(HF, "assets/audio", s["id"] + ".wav")) for s in SCRIPT}

# ---------- map points (region plate z5.4, centre 40.6E 28.3N) ----------
PTS = json.load(open(os.path.join(ROOT, "artifacts/map_points.json")))
LBL = {"kath": ("كاث", "خوارزم"), "rayy": ("الريّ", ""), "baghdad": ("بغداد", ""), "jurjan": ("جرجان", ""), "ghazna": ("غزنة", ""), "sinjar": ("سنجار", ""), "nandana": ("نندنة", "")}
RIGHT = set()
LABEL_ABOVE = {"rayy", "jurjan", "ghazna", "nandana", "baghdad"}

# ---------- shot plan ----------
# ("v", file, weight[, media_start]) footage ; ("m", [stops], weight) map moment ; ("dive", w)
# a map stop: (point, from_point_or_None, scale)
PLAN = {
 "s01": [("v", "ai_qimma", 5), ("v", "p226572", 5, "@ينتظر"), ("v", "ai_usturlab", 5, "@آلةٌ"), ("v", "p138917", 5, "@نظر"), ("v", "ai_qimma2", 5, "@وقاس"), ("v", "p203406", 5, "@زاويةٌ"), ("v", "ph_skardu", 5, "@ارتفاع"), ("v", "ai_kura", 5, "@محيط"), ("v", "p134738", 5, "@اسمه")],
 "TITLE": [("v", "p181014", 5)],
 "s02": [("v", "ph_khiva", 5), ("dive", 5, "@سنة"), ("v", "ai_kath", 5, "@ضاحيةٍ"), ("m", [("kath", None, 1.8)], 5, "@عاصمة"), ("v", "ai_kath2", 5, "@ومن"), ("v", "ai_kutub", 5, "@معناها"), ("v", "ai_kutub2", 5, "@تعلّم"), ("v", "ai_usturlab_b", 5, "@رصد"), ("v", "ai_kura2", 5, "@وحسب")],
 "s03": [("v", "ai_kath_b", 5), ("m", [("kath", None, 1.7), ("rayy", "kath", 1.7)], 5, "@وصل"), ("v", "ai_zuqaq", 5, "@بلا"), ("v", "ph_qimam", 5, "@وهناك"), ("v", "ai_suds", 5, "@آلةً"), ("v", "ai_suds2", 5, "@ليكون"), ("v", "ai_layl", 5, "@لكنّ"), ("v", "ai_suds_b", 5, "@ثقل"), ("v", "ai_usturlab2", 5, "@تعلّم"), ("v", "ai_kura_b", 5, "@مهما")],
 "s04": [("v", "ai_layl_b", 5), ("v", "p338880", 5, "@القمر"), ("v", "ai_kath2_b", 5, "@كاث"), ("v", "ai_kusuf", 5, "@بغداد"), ("tac", "kusuf", 5, "@الكسوف"), ("v", "p285511", 5, "@ومن"), ("m", [("baghdad", None, 1.35), ("kath", "baghdad", 1.35)], 5, "@تبعد")],
 "s05": [("m", [("rayy", None, 1.9), ("jurjan", "rayy", 1.9)], 5), ("v", "ai_jurjan", 5, "@لأميرها"), ("v", "ai_kutub_b", 5, "@كتاب"), ("v", "ai_khizana", 5, "@تقاويم"), ("v", "ai_qasr", 5, "@وعرض"), ("v", "ai_qasr2", 5, "@فأبى"), ("v", "ph_khiva_b", 5, "@خوارزم"), ("v", "ai_zuqaq_b", 5, "@مرّ"), ("v", "ai_kusuf2", 5, "@فهمّ"), ("v", "ai_fajr", 5, "@وأنشد")],
 "s06": [("m", [("kath", None, 1.7), ("ghazna", "kath", 1.7)], 5), ("v", "ai_qasr_b", 5, "@ويحكي"), ("v", "ai_diwan", 5, "@وهمّ"), ("v", "ai_usturlab2_b", 5, "@إمام"), ("v", "ai_ghazna", 5, "@وحمله"), ("v", "p200449", 5, "@وجد"), ("v", "ph_afghan", 5, "@ومع"), ("v", "ai_kabul", 5, "@حين"), ("v", "ai_kabul2", 5, "@صنع")],
 "s07": [("v", "ai_ghazna2", 5), ("v", "p47615", 5, "@حكى"), ("v", "p146629", 5, "@شمسًا"), ("v", "p199958", 5, "@حتى"), ("v", "ai_diwan2", 5, "@فغضب"), ("v", "ai_ghazna_b", 5, "@فقال"), ("v", "p134822", 5, "@شاهده"), ("v", "ai_kura2_b", 5, "@ثم"), ("v", "ai_jurjan2", 5, "@ونجا")],
 "s08": [("v", "p302807", 5), ("v", "ai_nakhl", 5, "@وتعلّم"), ("v", "ai_fina", 5, "@وكتب"), ("v", "ai_nakhl2", 5, "@ثم"), ("v", "ai_fina2", 5, "@وقال"), ("v", "p395065", 5, "@نقل"), ("v", "ai_nakhl_b", 5, "@ترك")],
 "s09": [("v", "p206370", 5), ("m", [("baghdad", None, 1.8), ("sinjar", "baghdad", 1.8)], 5, "@أرسل"), ("v", "ai_habl", 5, "@فمشوا"), ("v", "ai_habl2", 5, "@حتى"), ("v", "p140469", 5, "@وجدوها"), ("v", "ai_kabul_b", 5, "@أراد"), ("v", "ai_habl_b", 5, "@أرضًا"), ("v", "p236234", 5, "@لكنه")],
 "s10": [("m", [("ghazna", None, 1.9), ("nandana", "ghazna", 1.9)], 5), ("v", "ai_nandana", 5, "@قرب"), ("tac", "irtifa", 5, "@قاس"), ("v", "ai_nandana2", 5, "@ثم"), ("v", "ai_qimma_b", 5, "@فقستُ"), ("tac", "muthallath", 5, "@ووجد")],
 "s11": [("v", "p303014", 5), ("v", "ai_fajr2", 5, "@والمعروف"), ("v", "ai_layl2", 5, "@لكنّ"), ("v", "ai_habl2_b", 5, "@قارن"), ("v", "ai_fajr_b", 5, "@وقال"), ("v", "p139312", 5, "@قال")],
 "s11q": [("v", "p119242", 12), ("v", "p199956", 11)],
 "s12": [("v", "p225544", 5), ("v", "ai_biir", 5, "@يحفرون"), ("v", "ai_biir2", 5, "@حجارةً"), ("v", "ph_fossil", 5, "@أصداف"), ("v", "p122640", 5, "@فكتب"), ("v", "p259359", 5, "@فهم"), ("v", "p155558", 5, "@والبرّ"), ("v", "p201392", 5, "@زمنٍ"), ("v", "ai_mizan", 5, "@ووزن"), ("v", "ai_mizan2", 5, "@إناءٍ"), ("v", "ai_mizan_b", 5, "@ليعرف")],
 "s13": [("v", "ai_khizana_b", 5), ("v", "ai_layl2_b", 5, "@القانون"), ("v", "ai_fidda", 5, "@أجازه"), ("v", "p219323", 5, "@بحمل"), ("v", "ai_fidda2", 5, "@فردّ"), ("v", "ai_fajr2_b", 5, "@وقيل"), ("v", "ai_ghurfa", 5, "@إلا")],
 "s14": [("v", "ai_ghurfa2", 5), ("v", "ai_nandana_b", 5, "@فسأله"), ("v", "ai_kutub2_b", 5, "@قال"), ("v", "ai_ghurfa_b", 5, "@فأجابه"), ("v", "ai_ghurfa2_b", 5, "@فأعادها"), ("v", "ai_zuqaq2", 5, "@وخرج"), ("v", "ai_ghazna2_b", 5, "@توفّي"), ("v", "ph_afghan_b", 5, "@قاس"), ("v", "ai_qimma2_b", 5, "@وبقي")],
}

# natural sound bed per window (in place of music): name in assets/sfx, volume under narration
AMB_SEC = {
 "s01": [("wind_light", 0.06)], "s02": [("water", 0.05)], "s03": [("wind_light", 0.05)], "s04": [("crickets", 0.06)], "s05": [("birds", 0.05)], "s06": [("wind_light", 0.06)], "s07": [("wind_light", 0.05)],
 "s08": [("birds", 0.05)], "s09": [("wind_light", 0.05)], "s10": [("wind_light", 0.06)], "s11": [("birds", 0.05)], "s12": [("water", 0.06)], "s13": [("birds", 0.05)], "s14": [("crickets", 0.05)],
 "TITLE": [("crickets", 0.16)], "CREDITS": [("wind_light", 0.14)],
}

CHAPTER_NO = {}
n = 0
for s in SCRIPT:
    if s["title"]:
        n += 1
        CHAPTER_NO[s["id"]] = n
AR_DIG = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")
ORD = ["", "الأول", "الثاني", "الثالث", "الرابع", "الخامس", "السادس", "السابع", "الثامن", "التاسع", "العاشر",
       "الحادي عشر", "الثاني عشر", "الثالث عشر", "الرابع عشر", "الخامس عشر"]

# ---------- timing ----------
GAP = 0.4
PRE = 1.0       # chapter card lead before narration
XF = 0.5         # crossfade
TITLE_LEN = 5.0
CREDITS_LEN = 26.0

windows = []     # (key, vis_start, vis_end, vo_start)
t = 0.0
order = [s["id"] for s in SCRIPT]
for i, sid in enumerate(order):
    pre = PRE if TEXT[sid]["title"] else 0.8
    if sid == "s99":
        pre = 1.2
    vo = t + pre
    end = vo + AUD[sid] + GAP
    if sid == "s14":
        end = vo + AUD[sid] + 3.0
    windows.append((sid, t, end, vo))
    t = end
    if sid == "s01":
        windows.append(("TITLE", t, t + TITLE_LEN, None))
        t += TITLE_LEN
CRED_START = t
TOTAL = round(CRED_START + CREDITS_LEN, 2)

# ---------- expand shots ----------
_WT0 = json.load(open(os.path.join(ROOT, "artifacts/word_times.json")))
def _pin(sid, tag):
    cue, _, nth = tag[1:].partition("#"); nth = int(nth or 0); k = 0
    for w, wa, wb in _WT0[sid]:
        if w.startswith(cue):
            if k == nth:
                return wa
            k += 1
    raise SystemExit(f"pin {tag!r} not found in {sid}")
MIN_SHOT = 2.2
shots = []  # dict(kind, file, start, end, mstart)
for key, a, b, vo in windows:
    plan = PLAN[key]
    wts = [p[2] if p[0] in ("v", "m", "tac") else p[1] for p in plan]
    fixed = [(0, a)]
    for i, p in enumerate(plan):
        if isinstance(p[-1], str) and p[-1].startswith("@"):
            fixed.append((i, max(a, vo + _pin(key, p[-1]) - 0.25)))
    fixed.append((len(plan), b))
    starts = [None] * len(plan)
    for (i0, t0), (i1, t1) in zip(fixed, fixed[1:]):
        W = sum(wts[i0:i1]) or 1; x = t0
        for i in range(i0, i1):
            starts[i] = x; x += (t1 - t0) * wts[i] / W
    for i, p in enumerate(plan):
        st, en = starts[i], (starts[i + 1] if i + 1 < len(plan) else b)
        if en - st < MIN_SHOT:
            print(f"WARNING short shot {key} #{i} {p[1] if p[0] != 'dive' else 'dive'}: {en-st:.2f}s")
        if p[0] == "dive":
            shots.append(dict(kind="dive", file="assets/map/dive.mp4", start=st, end=en, ms=0, key=key))
        elif p[0] == "m":
            shots.append(dict(kind="map", stops=p[1], start=st, end=en, key=key))
        elif p[0] == "tac":
            shots.append(dict(kind="tac", scene=p[1], start=st, end=en, key=key))
        else:
            ms = p[3] if len(p) > 3 and not isinstance(p[3], str) else 0
            shots.append(dict(kind="v", file=f"assets/video/{p[1]}.mp4", start=st, end=en, ms=ms, key=key))

# overlap: each footage shot starts XF earlier (fade in); a footage shot followed by a map shot fades out
vid_els = []
for i, s in enumerate(shots):
    if s["kind"] in ("map", "tac"):
        continue
    st = s["start"] - (XF if i > 0 else 0)
    en = s["end"]
    nxt = shots[i + 1] if i + 1 < len(shots) else None
    fade_out = nxt is not None and nxt["kind"] in ("map", "tac")
    if fade_out:
        en += 0.9 if s["kind"] == "dive" else XF
    if s["kind"] == "dive":
        st = s["start"]
    # check source length
    srcdur = dur(os.path.join(HF, s["file"]))
    if s["ms"] + (en - st) > srcdur - 0.05:
        s["ms"] = max(0.0, srcdur - 0.05 - (en - st))
        if s["ms"] + (en - st) > srcdur:
            raise SystemExit(f"shot too long for {s['file']} in {s['key']}: {en-st:.2f}s > {srcdur:.2f}s")
    prev_map = i > 0 and shots[i - 1]["kind"] == "map"
    vid_els.append(dict(file=s["file"], st=round(st, 3), en=round(en, 3), ms=round(s["ms"], 3),
                        fade_in=i > 0, fade_out=fade_out, dive=s["kind"] == "dive", key=s["key"]))

# credits background must cover the last shot's tail: last footage ends at CRED_START

# ---------- channel watermark (Siyar logo), discreet, top-left, hidden on the credits ----------
import shutil as _sh
BRAND_LOGO = os.environ.get("BRAND_LOGO", os.path.expanduser("~/.claude/skills/documentary-skills/templates/brand/logo_round.png"))
os.makedirs(os.path.join(ROOT, "hf/assets/brand"), exist_ok=True)
_sh.copy(BRAND_LOGO, os.path.join(ROOT, "hf/assets/brand/logo_round.png"))
WM_OPACITY = 0.6

# ---------- credits data ----------
PIX = {}
FPID = {l.split('\t')[0] for l in open(os.path.join(ROOT, 'artifacts/freepik.tsv'))}
for line in open(os.path.join(ROOT, "artifacts/pixabay.tsv")):
    f = line.rstrip("\n").split("\t")
    if len(f) > 3 and f[1] not in PIX:
        PIX[f[1]] = (f[2], "ai generated" in f[3].lower())
SRC = {}
USERS = {}
AIGEN = set()
used_px = []
for v in vid_els:
    name = os.path.basename(v["file"])[:-4]
    pid = SRC.get(name) or (re.sub(r"\D", "", name) if re.fullmatch(r"p\d+[a-z]?", name) else None)
    if pid and pid not in used_px and pid not in FPID:
        used_px.append(pid)
px_rows = []
for pid in sorted(used_px, key=int):
    user = USERS.get(pid) or PIX.get(pid, ("?", False))[0]
    ai = pid in AIGEN or PIX.get(pid, ("", False))[1]
    px_rows.append((pid, user, ai))
json.dump({"pixabay": px_rows}, open(os.path.join(ROOT, "artifacts/credits.json"), "w"), ensure_ascii=False, indent=1)

# ---------- HTML helpers ----------
def esc(s):
    return html.escape(s, quote=True)

def win(key):
    for w in windows:
        if w[0] == key:
            return w
    raise KeyError(key)

# ---------- root index.html ----------
els, tw = [], []
for i, v in enumerate(vid_els):
    vid = f"v{i:02d}"
    d = round(v["en"] - v["st"], 3)
    z = 3
    els.append(f'<video id="{vid}" class="clip footage" src="{v["file"]}" muted playsinline data-start="{v["st"]}" '
               f'data-duration="{d}" data-media-start="{v["ms"]}" data-track-index="{3 + (i % 2) if not v["dive"] else 0}" style="z-index:{z}"></video>')
    if v["fade_in"] and not v["dive"]:
        tw.append(f'tl.fromTo("#{vid}", {{opacity:0}}, {{opacity:1, duration:{XF}, ease:"none"}}, {v["st"]});')
    if v["fade_out"]:
        fo = 0.9 if v["dive"] else XF
        tw.append(f'tl.to("#{vid}", {{opacity:0, duration:{fo}, ease:"none"}}, {round(v["en"] - fo, 3)});')
    # varied camera moves on every shot (on top of the Ken Burns in the AI clips), so nothing sits still
    if not v["dive"]:
        mv = [("{scale:1.0, x:0}", "{scale:1.10, x:0}"), ("{scale:1.12, x:0}", "{scale:1.02, x:0}"),
              ("{scale:1.10, x:50}", "{scale:1.10, x:-50}"), ("{scale:1.10, x:-50}", "{scale:1.10, x:50}"),
              ("{scale:1.04, y:20}", "{scale:1.14, y:-20}")][i % 5]
        tw.append(f'tl.fromTo("#{vid}", {mv[0]}, {{...{mv[1]}, duration:{d}, ease:"sine.inOut"}}, {v["st"]});')

# narration
for sid, a, b, vo in windows:
    if vo is None:
        continue
    els.append(f'<audio id="vo-{sid}" class="clip" src="assets/audio/{sid}.wav" data-start="{round(vo,3)}" '
               f'data-duration="{round(AUD[sid],3)}" data-track-index="9" data-volume="1"></audio>')

# natural ambience bed in place of music: (file name in assets/amb without .wav, start s, duration s, volume)
# prep files with media_prep.sh amb; ~0.2-0.3 under narration, ~0.45 where there is no voice
AMBIENCE = []
for i, (nm, st, du, vol) in enumerate(AMBIENCE):
    els.append(f'<audio id="amb{i}" class="clip" src="assets/amb/{nm}.wav" data-start="{st}" '
               f'data-duration="{du}" data-track-index="{11 + i % 2}" data-volume="{vol}"></audio>')

SFX_EV = []   # (time, kind) spot effects: gust, clash, fire, march, stone
# natural sound bed (in place of music)
import hashlib
AMB_DIR = os.path.join(HF, "assets/amb"); os.makedirs(AMB_DIR, exist_ok=True)
amb_windows = [(k, a, b) for k, a, b, _ in windows] + [("CREDITS", CRED_START, TOTAL)]
ai_ = 0
for k, a, b in amb_windows:
    for name, vol in AMB_SEC.get(k, []):
        st = max(0.0, a - 0.75); du = round(b - st + (0.75 if k != "CREDITS" else 0), 2)
        offset = (hash(k) % 40) if False else (int(hashlib.md5(k.encode()).hexdigest(), 16) % 30)
        fn = f"{name}_{k}.wav"
        out = os.path.join(AMB_DIR, fn)
        if not os.path.exists(out):
            subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-ss", str(offset), "-stream_loop", "-1", "-i", os.path.join(ROOT, "assets/sfx", name + ".mp3"),
                "-t", str(du), "-af", f"aformat=channel_layouts=stereo,aresample=48000,highpass=f=60,loudnorm=I=-24:TP=-3:LRA=11,afade=t=in:d=1.5,afade=t=out:st={du-1.5}:d=1.5",
                "-c:a", "pcm_s16le", out])
        els.append(f'<audio id="amb{ai_}" class="clip" src="assets/amb/{fn}" data-start="{round(st,3)}" data-duration="{du}" '
                   f'data-track-index="{11 + ai_ % 3}" data-volume="{vol}"></audio>')
        ai_ += 1

# overlays (z 6)
ov = []
# chapter cards
for sid, a, b, vo in windows:
    if sid not in CHAPTER_NO:
        continue
    no = CHAPTER_NO[sid]
    t0, t1 = round(a + 0.25, 3), round(min(a + 5.2, b - 0.3), 3)
    cid = f"ch-{sid}"
    ov.append(f'<div id="{cid}" class="clip chapter" data-start="{t0}" data-duration="{round(t1 - t0, 3)}" data-track-index="6">'
              f'<div class="ch-shade"></div><div class="ch-panel"><div class="ch-eb">الفصل {ORD[no]}</div>'
              f'<div class="ch-hd">{esc(TEXT[sid]["title"])}</div><div class="ch-rule"></div></div></div>')
    tw += [f'tl.fromTo("#{cid} .ch-shade", {{opacity:0}}, {{opacity:1, duration:0.6}}, {t0});',
           f'tl.fromTo("#{cid} .ch-eb", {{clipPath:"inset(-20% -5% -20% 106%)"}}, {{clipPath:"inset(-20% -5% -20% 0%)", duration:0.7, ease:"power3.out"}}, {t0 + 0.2});',
           f'tl.fromTo("#{cid} .ch-hd", {{clipPath:"inset(-20% -5% -20% 106%)", y:16}}, {{clipPath:"inset(-20% -5% -20% 0%)", y:0, duration:0.8, ease:"power3.out"}}, {t0 + 0.4});',
           f'tl.fromTo("#{cid} .ch-rule", {{scaleX:0}}, {{scaleX:1, duration:0.7, ease:"power2.out"}}, {t0 + 0.9});',
           f'tl.to("#{cid}", {{opacity:0, duration:0.5, ease:"power1.in"}}, {round(t1 - 0.5, 3)});']

# title block
_, ta, tb, _ = win("TITLE")
ov.append(f'<div id="title" class="clip" data-start="{round(ta,3)}" data-duration="{round(tb-ta,3)}" data-track-index="6">'
          f'<div class="ti-shade"></div><div class="ti-box"><div class="ti-eb">فيلم وثائقي</div>'
          f'<div class="ti-name">البيروني</div><div class="ti-rule"></div><div class="ti-sub">الذي قاس الأرض من قمة جبل</div></div></div>')
tw += [f'tl.fromTo("#title .ti-shade", {{opacity:0}}, {{opacity:1, duration:0.8}}, {ta});',
       f'tl.fromTo("#title .ti-eb", {{opacity:0, y:12}}, {{opacity:1, y:0, duration:0.8, ease:"power2.out"}}, {ta + 0.4});',
       f'tl.fromTo("#title .ti-name", {{opacity:0, scale:0.94}}, {{opacity:1, scale:1, duration:1.4, ease:"power2.out"}}, {ta + 0.7});',
       f'tl.fromTo("#title .ti-rule", {{scaleX:0}}, {{scaleX:1, duration:0.9, ease:"power2.out"}}, {ta + 1.6});',
       f'tl.fromTo("#title .ti-sub", {{clipPath:"inset(-20% -5% -20% 106%)"}}, {{clipPath:"inset(-20% -5% -20% 0%)", duration:1.0, ease:"power3.out"}}, {ta + 2.0});',
       f'tl.to("#title .ti-box", {{opacity:0, duration:0.7, ease:"power1.in"}}, {tb - 0.9});',
       f'tl.to("#title .ti-shade", {{opacity:0, duration:0.7}}, {tb - 0.8});']

# quote cards: (section, start offset in narration, end offset, text, source)
# (section, cue word where the card starts (or seconds), end seconds or None, text, source)
QUOTES = [
    ('s05', 'العلم', None, '«العلمُ من أشرف الولاياتِ · يأتيه كلُّ الورى ولا ياتي»', 'أنشده خوارزمشاه · معجم الأدباء لياقوت الحموي'),
    ('s08', 'كنت', 'ثم', '«كنتُ أقف من منجّميهم مقام التلميذ من الأستاذ»', 'البيروني · تحقيق ما للهند'),
    ('s08', 'ليس', 'نقل', '«وليس الكتاب كتاب حجاجٍ وجدل… وإنما هو كتاب حكاية، فأورد كلام الهند على وجهه»', 'البيروني · تحقيق ما للهند'),
    ('s10', 'فقستُ', 'ووجد', '«فقستُ على ذروته ملتقى السماء والأرض في المنظر»', 'البيروني · القانون المسعودي'),
    ('s11', 'إذ', 'قال', '«إذ كانت آلاتهم أدقّ، وتعبهم في تحصيله أشدّ وأشقّ»', 'البيروني · القانون المسعودي'),
    ('s12', 'فهذه', 'فهم', '«فهذه بادية العرب، وقد كانت بحرًا فانكبس»', 'البيروني · تحديد نهايات الأماكن'),
    ('s13', 'لا', 'إلا', '«ولا يكاد يفارق يده القلم، وعينه النظر، وقلبه الفكر»', 'معجم الأدباء لياقوت الحموي'),
    ('s14', 'أودّع', 'فأعادها', '«أودّع الدنيا وأنا عالمٌ بهذه المسألة، ألا يكون خيرًا من أن أخلّيها وأنا جاهلٌ بها؟»', 'البيروني · معجم الأدباء لياقوت الحموي'),
]
_WT = json.load(open(os.path.join(ROOT, "artifacts/word_times.json")))
def cue_time(sid, cue):
    if not isinstance(cue, str):
        return cue
    cue, _, nth = cue.lstrip("@").partition("#"); nth = int(nth or 0); k = 0
    for w, a, b in _WT[sid]:
        if w.startswith(cue):
            if k == nth:
                return max(0.0, a - 0.3)
            k += 1
    raise SystemExit(f"cue {cue!r} not found in {sid}")
QUOTES = [(sid, cue_time(sid, so), (cue_time(sid, eo) - 0.05 if isinstance(eo, str) else eo), txt, src) for sid, so, eo, txt, src in QUOTES]
for qi, (sid, so, eo, txt, src) in enumerate(QUOTES):
    _, a, b, vo = win(sid)
    t0 = round(vo + so, 3)
    t1 = round(vo + eo, 3) if eo else round(b - 0.2, 3)
    qid = f"q{qi}"
    ov.append(f'<div id="{qid}" class="clip quote" data-start="{t0}" data-duration="{round(t1 - t0, 3)}" data-track-index="7">'
              f'<div class="q-shade"></div><div class="q-box"><div class="q-txt">{esc(txt).replace("&lt;br&gt;", "<br>")}</div><div class="q-rule"></div>'
              f'<div class="q-src">{esc(src)}</div></div></div>')
    tw += [f'tl.fromTo("#{qid} .q-shade", {{opacity:0}}, {{opacity:1, duration:0.7}}, {t0});',
           f'tl.fromTo("#{qid} .q-txt", {{opacity:0, y:18}}, {{opacity:1, y:0, duration:1.0, ease:"power2.out"}}, {t0 + 0.3});',
           f'tl.fromTo("#{qid} .q-rule", {{scaleX:0}}, {{scaleX:1, duration:0.7, ease:"power2.out"}}, {t0 + 0.9});',
           f'tl.fromTo("#{qid} .q-src", {{opacity:0}}, {{opacity:1, duration:0.7}}, {t0 + 1.2});',
           f'tl.to("#{qid}", {{opacity:0, duration:0.5, ease:"power1.in"}}, {round(t1 - 0.5, 3)});']

# Quran recitation sections (kind "quran", audio from quran_clip.py): a verse card for the whole
# recitation, Basmala line first, then the verses with their numbers, the surah reference and reciter.
# No subtitles and no ambience under it (leave the section out of AMB_SEC).
BASMALA_TXT = "بِسْمِ ٱللَّهِ ٱلرَّحْمَٰنِ ٱلرَّحِيمِ"
for qn, (sid, a, b, vo) in enumerate([w for w in windows if TEXT.get(w[0], {}).get("kind") == "quran"]):
    info = json.load(open(os.path.join(ROOT, TEXT[sid]["quran"])))
    verses = " ".join(f'{v["text"]}\u00a0\uFD3F{str(v["n"]).translate(AR_DIG)}\uFD3E' for v in info["verses"])
    t0, t1 = round(vo - 0.4, 3), round(b - 0.2, 3)
    if info.get("sadaqa_start"):   # the card leaves before the narrator's «صدق الله العظيم»
        t1 = round(vo + info["sadaqa_start"] - 0.3, 3)
    qid = f"qr{qn}"
    bas = f'<div class="q-src" style="margin-bottom:18px">{BASMALA_TXT}</div>' if info.get("basmala") else ""
    ov.append(f'<div id="{qid}" class="clip quote quran" data-start="{t0}" data-duration="{round(t1 - t0, 3)}" data-track-index="7">'
              f'<div class="q-shade"></div><div class="q-box">{bas}<div class="q-txt">{esc(verses)}</div><div class="q-rule"></div>'
              f'<div class="q-src">{esc(info["reference"])} · تلاوة الشيخ {esc(info["reciter_ar"])}</div></div></div>')
    tw += [f'tl.fromTo("#{qid} .q-shade", {{opacity:0}}, {{opacity:1, duration:0.7}}, {t0});',
           f'tl.fromTo("#{qid} .q-box", {{opacity:0, y:14}}, {{opacity:1, y:0, duration:1.0, ease:"power2.out"}}, {t0 + 0.2});',
           f'tl.fromTo("#{qid} .q-rule", {{scaleX:0}}, {{scaleX:1, duration:0.7, ease:"power2.out"}}, {t0 + 0.8});',
           f'tl.to("#{qid}", {{opacity:0, duration:0.6, ease:"power1.in"}}, {round(t1 - 0.6, 3)});']

# kinetic callouts: a year or number stamps onto the screen on its cue word (section, cue, nth match, big, small)
KINETIC = [
    ('s02', 'اثنتين', 0, '٣٦٢هـ', 'مولده في خوارزم'),
    ('s04', 'سبعٍ', 0, '٣٨٧هـ', 'كسوف القمر'),
    ('s09', 'ستةً', 0, '٥٦ ⅔ ميلًا', 'طول الدرجة الواحدة'),
    ('s11', 'ستة', 0, '≈ ٦٣٤٠ كم', 'نصف القطر عند البيروني'),
    ('s11', 'ستة', 1, '٦٣٧١ كم', 'القيمة المعروفة اليوم'),
    ('s14', 'أربعين', 0, '٤٤٠هـ', 'وفاته في غزنة'),
]
def cue_n(sid, cue, nth):
    k = 0
    for w, a, b in _WT[sid]:
        if w.startswith(cue):
            if k == nth:
                return a
            k += 1
    raise SystemExit(f"kinetic cue {cue!r} not found in {sid}")
for ki, (sid, cue, nth, big, small) in enumerate(KINETIC):
    _, a, b, vo = win(sid)
    t0 = round(vo + cue_n(sid, cue, nth) - 0.15, 3); t1 = round(t0 + 2.6, 3)
    kid = f"kin{ki}"
    low = any(sh["kind"] in ("tac", "map") and sh["start"] - 0.5 <= t0 <= sh["end"] for sh in shots)
    ov.append(f'<div id="{kid}" class="clip kin{" low" if low else ""}" data-start="{t0}" data-duration="{round(t1 - t0, 3)}" data-track-index="7">'
              f'<div class="kin-big">{esc(big)}</div><div class="kin-rule"></div><div class="kin-sm">{esc(small)}</div></div>')
    tw += [f'tl.fromTo("#{kid} .kin-big", {{opacity:0, scale:1.8, filter:"blur(12px)"}}, {{opacity:1, scale:1, filter:"blur(0px)", duration:0.45, ease:"power3.out"}}, {t0});',
           f'tl.fromTo("#{kid} .kin-rule", {{scaleX:0}}, {{scaleX:1, duration:0.5, ease:"power2.out"}}, {t0 + 0.3});',
           f'tl.fromTo("#{kid} .kin-sm", {{opacity:0, y:14}}, {{opacity:1, y:0, duration:0.5, ease:"power2.out"}}, {t0 + 0.45});',
           f'tl.to("#{kid}", {{opacity:0, y:-20, duration:0.45, ease:"power1.in"}}, {round(t1 - 0.45, 3)});']

# chapter transition: a warm flash and a short wind gust at each chapter start
for fi, (sid, a, b, vo) in enumerate(windows):
    if sid not in CHAPTER_NO:
        continue
    t0 = round(a, 3)
    ov.append(f'<div id="fl{fi}" class="clip flash" data-start="{t0}" data-duration="0.9" data-track-index="5"></div>')
    tw += [f'tl.fromTo("#fl{fi}", {{opacity:0}}, {{opacity:0.55, duration:0.12, ease:"power2.out"}}, {t0});',
           f'tl.to("#fl{fi}", {{opacity:0, duration:0.7, ease:"power2.in"}}, {round(t0 + 0.12, 3)});']
    SFX_EV.append((max(0.0, t0 - 0.6), "gust"))

# closing line (s17)
_, ca, cb, cvo = win("s14")
cvo = round(cvo + _pin("s14", "@وبقي") + 0.1, 3)   # closing card on the last line only
ov.append(f'<div id="closing" class="clip" data-start="{round(cvo,3)}" data-duration="{round(cb-cvo,3)}" data-track-index="6">'
          f'<div class="ti-shade"></div><div class="ti-box"><div class="cl-txt">البيروني</div><div class="ti-name">إلى آخر نفَسٍ يسأل</div></div></div>')
tw += [f'tl.fromTo("#closing .ti-shade", {{opacity:0}}, {{opacity:1, duration:0.8}}, {cvo});',
       f'tl.fromTo("#closing .cl-txt", {{opacity:0}}, {{opacity:1, duration:0.9}}, {cvo + 0.3});',
       f'tl.fromTo("#closing .ti-name", {{opacity:0, scale:0.95}}, {{opacity:1, scale:1, duration:1.4, ease:"power2.out"}}, {cvo + 1.0});',
       f'tl.to("#closing .ti-box", {{opacity:0, duration:0.8}}, {cb - 0.9});']

# credits
cr = []
def sec(title, lines):
    cr.append(f'<div class="cr-sec"><div class="cr-h">{esc(title)}</div>' + "".join(f'<div class="cr-l">{l}</div>' for l in lines) + "</div>")
sec("التعليق الصوتي", ["صوت مولَّد بالذكاء الاصطناعي"])
sec("المراجع التاريخية", ["معجم الأدباء، لياقوت الحموي", "القانون المسعودي، للبيروني", "تحقيق ما للهند، للبيروني", "تحديد نهايات الأماكن، للبيروني", "الجماهر في معرفة الجواهر، للبيروني"])
px_lines = []
for pid, user, ai in px_rows:
    px_lines.append(f'<span class="lat">{esc(user)} — Pixabay #{pid}{" (AI-generated by creator)" if ai else ""}</span>')
sec("لقطات الفيديو الحقيقية", ['<span class="lat">Pixabay · Pixabay Content License</span>'] + px_lines)
FP = [l.rstrip("\n").split("\t") for l in open(os.path.join(ROOT, "artifacts/freepik.tsv")).readlines()[1:] if l.strip()]
FP and sec("لقطات Freepik", ["لقطات من Freepik"] + [f'<span class="lat">{esc(a)} — Freepik #{i}</span>' for i, a, *_ in FP])
PP = [l.rstrip("\n").split("\t") for l in open(os.path.join(ROOT, "artifacts/pixabay_photos.tsv")).readlines()[1:] if l.strip()]
PP and sec("صور فوتوغرافية", ['<span class="lat">Pixabay · Pixabay Content License</span>'] + [f'<span class="lat">{esc(u)} — Pixabay #{i}</span>' for i, u, *_ in PP])
sec("صور أخرى للأماكن والأشياء", ["مولَّدة بالذكاء الاصطناعي"])
sec("الخرائط", ['<span class="lat">Esri, Maxar, Earthstar Geographics </span>', "بمعالجةٍ لونية، وبحر آرال كما كان قديمًا"])
sec("التلاوة", ["تلاوة الشيخ محمد اللحيدان (CC BY)", 'القناة الرسمية: <span class="lat">youtube.com/@Alluhaydan</span>'])
sec("تنبيه", ["يحتوي هذا الفيلم على صوت وصور مولَّدة بالذكاء الاصطناعي.",
              "لا يظهر فيه تصوير لأي نبي أو صحابي، والمشاهد التوضيحية أشكال هندسية.",
              "الفيلم بلا موسيقى؛ الخلفية أصوات طبيعية فقط. الأقوال المنقولة من المصادر المذكورة بتصرف يسير."])
CRED_HTML = "".join(cr)
els.append(f'<div id="credits" class="clip" data-start="{round(CRED_START - 0.6,3)}" data-duration="{round(TOTAL - CRED_START + 0.6,3)}" data-track-index="8">'
           f'<img id="cr-bg" src="assets/map/region.jpg" alt="" /><div id="cr-dim"></div>'
           f'<div id="cr-roll" data-layout-allow-overflow><div class="cr-title">المصادر والحقوق</div><div class="cr-name">البيروني · العالم الموسوعي</div>{CRED_HTML}'
           f'<div class="cr-end">والله أعلم</div></div></div>')
els.append('<img id="wm" src="assets/brand/logo_round.png" alt="" />')
tw += [f'const WM_OP = {WM_OPACITY};', f'tl.fromTo("#wm", {{opacity:0}}, {{opacity:WM_OP, duration:1.0}}, 1.5);',
       f'tl.to("#wm", {{opacity:0, duration:0.8}}, {round(CRED_START - 1.4,3)});']
for _s in shots:   # the watermark also steps aside on the region map and the opening dive
    if _s["kind"] in ("map", "dive") and _s["start"] > 1.5:
        tw += [f'tl.to("#wm", {{opacity:0, duration:0.4}}, {round(_s["start"] - 0.2, 3)});',
               *([] if any(o["kind"] in ("tac", "map", "dive") and _s["end"] - 0.5 <= o["start"] <= _s["end"] + 1.0 for o in shots) or _s["end"] + 0.4 >= CRED_START - 1.4 else [f'tl.to("#wm", {{opacity:WM_OP, duration:0.6}}, {round(_s["end"] + 0.4, 3)});'])]
tw += [f'tl.fromTo("#credits", {{opacity:0}}, {{opacity:1, duration:1.2}}, {round(CRED_START - 0.6,3)});',
       f'tl.fromTo("#cr-bg", {{scale:1.0}}, {{scale:1.12, duration:{CREDITS_LEN}, ease:"none"}}, {round(CRED_START - 0.6,3)});',
       f'tl.fromTo("#cr-roll", {{y:1080}}, {{y:()=>-(document.querySelector("#cr-roll").offsetHeight - 760), duration:{CREDITS_LEN - 3.0}, ease:"none"}}, {round(CRED_START + 0.4,3)});']

# ---------- burned-in subtitles, timed from word alignment ----------
WT = json.load(open(os.path.join(ROOT, "artifacts/word_times.json")))
cues = []
for sid, a, b, vo in windows:
    if vo is None:
        continue
    words = WT[sid]
    cur = []
    def flush():
        if cur:
            txt = " ".join(w[0] for w in cur)
            cues.append([vo + cur[0][1], vo + cur[-1][2], txt])
    P = ".،:؟!؛"
    for k, w in enumerate(words):
        cur.append(w)
        n = sum(len(x[0]) + 1 for x in cur)
        # does the clause end within the next two words (keep short tails with their line)?
        tail = 0; ends_soon = False
        for x in words[k + 1:k + 3]:
            tail += len(x[0]) + 1
            if x[0][-1] in P:
                ends_soon = n + tail <= 62; break
        if w[0][-1] == "." or (w[0][-1] in P and n >= 20) or (n >= 42 and not ends_soon):
            flush(); cur = []
    flush()
# tidy timing: min duration, no overlaps, small hold after the last word
for i, c in enumerate(cues):
    c[1] = max(c[1] + 0.25, c[0] + 0.9)
    if i + 1 < len(cues):
        c[1] = min(c[1], cues[i + 1][0] - 0.12)   # the next line starts 0.08 s early: no overlap
    c[0] = max(0.0, c[0] - 0.08)
sub_divs, sub_tw = [], []
for i, (t0, t1, txt) in enumerate(cues):
    sub_divs.append(f'<div id="sc{i}" class="sc"><span>{esc(txt)}</span></div>')
    sub_tw.append(f'tl.set("#sc{i}", {{opacity:1}}, {round(t0,3)}); tl.set("#sc{i}", {{opacity:0}}, {round(t1,3)});')
SUBS = f"""<template>
  <style>
    @font-face {{ font-family: "Amiri"; src: url("assets/fonts/Amiri-Bold.ttf"); font-weight: 700; }}
    #root {{ position: absolute; inset: 0; direction: rtl; }}
    .sc {{ position: absolute; left: 160px; right: 160px; bottom: 54px; text-align: center; opacity: 0; }}
    .sc span {{ display: inline-block; font-family: "Amiri", serif; font-weight: 700; font-size: 46px; line-height: 1.5; color: #fbf4e4;
      background: rgba(10,6,2,.62); padding: 4px 26px 8px; border-radius: 8px; text-shadow: 0 2px 6px rgba(0,0,0,.6); }}
  </style>
  <div id="root" data-composition-id="subs" data-width="1920" data-height="1080">
    {"".join(sub_divs)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join("    " + x for x in sub_tw).lstrip()}
    tl.set({{}}, {{}}, {round(CRED_START,3)});
    window.__timelines["subs"] = tl;
  </script>
</template>
"""
open(os.path.join(HF, "compositions/subs.html"), "w").write(SUBS)
els.append(f'<div id="subs" data-composition-id="subs" data-composition-src="compositions/subs.html" data-start="0" data-duration="{round(CRED_START,3)}" '
           f'data-track-index="10" data-track-kind="graphics" data-width="1920" data-height="1080" style="z-index:7"></div>')
def ts(x):
    h = int(x // 3600); m = int(x % 3600 // 60); s_ = x % 60
    return f"{h:02d}:{m:02d}:{s_:06.3f}".replace(".", ",")
open(os.path.join(ROOT, "artifacts/biruni.ar.srt"), "w").write(
    "\n".join(f"{i+1}\n{ts(a)} --> {ts(b)}\n{t}\n" for i, (a, b, t) in enumerate(cues)))
print("subtitle cues", len(cues))

# ---------- tactical battle maps (armies as geometric symbols) ----------
if any(sh['kind'] == 'tac' for sh in shots):
    import tactics
    TAC_PX = tactics.plates()
tac_divs, tac_list = [], []
for i, s in enumerate(shots):
    if s["kind"] != "tac":
        continue
    nxt = shots[i + 1] if i + 1 < len(shots) else None
    t0 = round(s["start"], 3)
    t1 = round(s["end"] + (XF if nxt is not None and nxt["kind"] not in ("map", "tac") else 0), 3)
    cid = f"tac{len(tac_list)}"
    # act times written as "@word[#n][+sec]" are resolved against the narration, so each move lands on its word
    _vo = win(s["key"])[3]; _d = t1 - t0; _sc = tactics.SCENES[s["scene"]]; _acts = []
    for _a in _sc["acts"]:
        if isinstance(_a[0], str):
            _tag, _, _plus = _a[0].partition("+")
            _abs = _vo + _pin(s["key"], _tag) + float(_plus or 0) - 0.1
            _f = (_abs - t0 - 0.4) / (_d - 1.6)
            if _f < -0.02 or _f > 1.0:
                print(f"WARNING tac cue {_a[0]} outside {s['scene']}: {_f:.2f}")
            _a = (round(min(0.97, max(0.0, _f)), 4),) + tuple(_a[1:])
        _acts.append(_a)
    _sc["acts"] = sorted(_acts, key=lambda x: x[0])
    open(os.path.join(HF, f"compositions/{cid}.html"), "w").write(
        tactics.tac_html(s["scene"], round(t1 - t0, 3), TAC_PX[s["scene"]]).replace(f'tac_{s["scene"]}"', f'{cid}"'))
    tac_divs.append(f'<div id="{cid}" data-composition-id="{cid}" data-composition-src="compositions/{cid}.html" data-start="{t0}" '
                    f'data-duration="{round(t1 - t0, 3)}" data-track-index="2" data-track-kind="graphics" data-width="1920" data-height="1080" style="z-index:2"></div>')
    tac_list.append([cid, s["scene"], round(t1 - t0, 3), _sc["acts"]])
    # the channel watermark steps aside while a battle map (with its legend in the same corner) is on screen
    _nxt = any(o["kind"] in ("tac", "map", "dive") and t1 - 0.5 <= o["start"] <= t1 + 1.0 for o in shots)
    tw += [f'tl.to("#wm", {{opacity:0, duration:0.4}}, {round(t0 - 0.2, 3)});'] + ([] if _nxt or t1 >= CRED_START - 1.4 else [
           f'tl.to("#wm", {{opacity:WM_OP, duration:0.6}}, {round(t1, 3)});'])   # resolved acts, reused by build_vertical
    for et, ek in tactics.tac_events(s["scene"], round(t1 - t0, 3)):
        SFX_EV.append((round(t0 + et, 3), ek))
# spot effects: (file, length s, volume)
FX = {"gust": ("fx_gust", 3.0, 0.14), "clash": ("fx_gust", 3.0, 0.14), "fire": ("fx_burn", 7.0, 0.14),
      "march": ("fx_gust", 3.0, 0.10), "stone": ("fx_gust", 3.0, 0.12), "sword": ("fx_sword", 2.2, 0.16),
      "arrows": ("fx_arrows", 2.6, 0.16)}
for fi, (st, kind) in enumerate(sorted(SFX_EV)):
    name, ln, vol = FX[kind]
    ln = round(min(ln, CRED_START - st), 2)
    off = (fi * 7) % 20 if kind in ("march", "fire") else (0.5 if kind == "arrows" else 0)
    fn = f"{name}_{fi}.wav"; out = os.path.join(AMB_DIR, fn)
    off = off % max(0.1, dur(os.path.join(ROOT, "assets/sfx", name + ".mp3")) - ln)   # short sources: keep the cut inside the file
    if not os.path.exists(out):
        subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-ss", str(off), "-i", os.path.join(ROOT, "assets/sfx", name + ".mp3"), "-t", str(ln),
            "-af", f"aformat=channel_layouts=stereo,aresample=48000,highpass=f=50,loudnorm=I=-20:TP=-2:LRA=11,afade=t=in:d=0.08,afade=t=out:st={max(0.1, ln-1.0)}:d=1.0",
            "-c:a", "pcm_s16le", out])
    els.append(f'<audio id="fx{fi}" class="clip" src="assets/amb/{fn}" data-start="{round(st,3)}" data-duration="{ln}" '
               f'data-track-index="{14 + fi % 4}" data-volume="{vol}"></audio>')
print("spot effects", len(SFX_EV))
json.dump(tac_list, open(os.path.join(ROOT, "artifacts/tac_shots.json"), "w"))

# ---------- Quran: nothing else is heard during a recitation (set by the user) ----------
import re as _re
_QW = [(vo - 0.6, vo + AUD[sid] + 0.4) for sid, a, b, vo in windows
       if vo is not None and TEXT.get(sid, {}).get("kind") == "quran"]
if _QW:
    _kept = []
    for e in els:
        m = _re.match(r'<audio id="(amb|fx)[^"]*".*?data-start="([\d.]+)" data-duration="([\d.]+)"', e)
        if not m:
            _kept.append(e); continue
        st, du = float(m.group(2)), float(m.group(3)); en = st + du
        for qs, qe in _QW:
            if st >= qs and st < qe:          # starts inside the recitation: move it after
                du = en - qe - 0.01; st = qe + 0.01
            elif st < qs < en:                # runs into the recitation: end it before
                du = qs - st - 0.01
            en = st + du
        if du < 0.3:
            print("quran guard: dropped", m.group(0)[:40]); continue
        e = e.replace(f'data-start="{m.group(2)}" data-duration="{m.group(3)}"', f'data-start="{round(st,3)}" data-duration="{round(du,3)}"')
        _kept.append(e)
    els = _kept
    for e in els:   # final check
        m = _re.match(r'<audio id="(amb|fx)[^"]*".*?data-start="([\d.]+)" data-duration="([\d.]+)"', e)
        if m and any(float(m.group(2)) < qe and float(m.group(2)) + float(m.group(3)) > qs for qs, qe in _QW):
            raise SystemExit("quran guard: a sound still overlaps a recitation: " + e[:80])
    print("quran guard: recitations", [(round(a, 1), round(b, 1)) for a, b in _QW], "are silent apart from the reciter")

INDEX = f"""<!doctype html>
<html lang="ar" dir="rtl">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      @font-face {{ font-family: "Amiri"; src: url("assets/fonts/Amiri-Bold.ttf"); font-weight: 700; }}
      @font-face {{ font-family: "Amiri"; src: url("assets/fonts/Amiri-Regular.ttf"); font-weight: 400; }}
      @font-face {{ font-family: "Aref Ruqaa"; src: url("assets/fonts/ArefRuqaa-Bold.ttf"); font-weight: 700; }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: #0d0904; }}
      #root {{ position: relative; width: 100%; height: 100%; overflow: hidden; }}
      .footage {{ position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; object-fit: cover; }}
      .chapter, .quote, #title, #closing {{ position: absolute; inset: 0; z-index: 6; direction: rtl; }}
      .ch-shade {{ opacity: 0; position: absolute; inset: 0; background: linear-gradient(to left, rgba(13,9,4,.82) 0%, rgba(13,9,4,.45) 30%, rgba(13,9,4,0) 52%); }}
      .ch-panel {{ position: absolute; right: 140px; bottom: 170px; display: flex; flex-direction: column; align-items: flex-start; gap: 6px; }}
      .ch-eb {{ font-family: "Amiri", serif; font-weight: 700; color: #e2b85c; font-size: 40px; text-shadow: 0 2px 14px rgba(0,0,0,.7); }}
      .ch-hd {{ font-family: "Amiri", serif; font-weight: 700; color: #f3e9d2; font-size: 120px; line-height: 1.3; text-shadow: 0 3px 24px rgba(0,0,0,.75); }}
      .ch-rule {{ width: 260px; height: 3px; background: #d4ad57; transform-origin: 100% 50%; }}
      .ti-shade {{ opacity: 0; position: absolute; inset: 0; background: radial-gradient(ellipse 70% 60% at 50% 50%, rgba(13,9,4,.55) 0%, rgba(13,9,4,.8) 100%); }}
      .ti-box {{ position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 10px; text-align: center; }}
      .ti-eb {{ font-family: "Amiri", serif; font-weight: 400; color: #e2b85c; font-size: 42px; }}
      .ti-name {{ font-family: "Aref Ruqaa", serif; font-weight: 700; color: #f0c766; font-size: 170px; line-height: 1.45; text-shadow: 0 4px 34px rgba(0,0,0,.8); }}
      .ti-rule {{ width: 380px; height: 3px; background: #d4ad57; }}
      .ti-sub {{ font-family: "Amiri", serif; font-weight: 700; color: #f3e9d2; font-size: 64px; text-shadow: 0 2px 18px rgba(0,0,0,.7); }}
      .cl-txt {{ font-family: "Amiri", serif; font-weight: 400; color: #f3e9d2; font-size: 54px; }}
      .q-shade {{ opacity: 0; position: absolute; inset: 0; background: rgba(13,9,4,.62); }}
      .quran .q-shade {{ background: rgba(13,9,4,.46); }}
      .quran .q-src {{ color: #f1d08a; }}
      .q-box {{ position: absolute; left: 240px; right: 240px; top: 0; bottom: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 22px; text-align: center; }}
      .q-txt {{ text-wrap: balance; font-family: "Amiri", serif; font-weight: 700; color: #f3e9d2; font-size: 66px; line-height: 1.6; text-shadow: 0 3px 22px rgba(0,0,0,.8); }}
      .q-rule {{ width: 200px; height: 3px; background: #d4ad57; }}
      .q-src {{ font-family: "Amiri", serif; font-weight: 400; color: #e2b85c; font-size: 38px; }}
      .kin {{ position: absolute; left: 0; right: 0; top: 120px; z-index: 7; display: flex; flex-direction: column; align-items: center; gap: 6px; direction: rtl; pointer-events: none; }}
      .kin::before {{ content: ""; position: absolute; left: 50%; top: 50%; width: 900px; height: 400px; margin: -200px 0 0 -450px; z-index: -1; background: radial-gradient(closest-side, rgba(10,6,2,.94), rgba(10,6,2,.8) 60%, rgba(10,6,2,0)); }}
      .kin.low {{ top: auto; bottom: 190px; }}
      .kin-big {{ font-family: "Amiri", serif; font-weight: 700; color: #f2c65e; font-size: 96px; line-height: 1.25; text-shadow: 0 4px 26px rgba(0,0,0,.9), 0 0 2px rgba(0,0,0,.9); }}
      .kin-rule {{ width: 220px; height: 3px; background: #d4ad57; box-shadow: 0 2px 10px rgba(0,0,0,.6); }}
      .kin-sm {{ font-family: "Amiri", serif; font-weight: 700; color: #f3e9d2; font-size: 42px; text-shadow: 0 2px 16px rgba(0,0,0,.9); }}
      .flash {{ position: absolute; inset: 0; z-index: 5; background: radial-gradient(ellipse at 50% 50%, #fff3d0 0%, #f0c060 60%, #b07020 100%); opacity: 0; }}
      #wm {{ position: absolute; left: 36px; top: 30px; width: 88px; height: 88px; z-index: 9; opacity: 0; pointer-events: none; filter: drop-shadow(0 2px 6px rgba(0,0,0,.6)); }}
      #credits {{ position: absolute; inset: 0; z-index: 8; overflow: hidden; background: #0d0904; direction: rtl; }}
      #cr-bg {{ position: absolute; inset: 0; width: 1920px; height: 1080px; object-fit: cover; opacity: .38; transform-origin: 50% 50%; }}
      #cr-dim {{ position: absolute; inset: 0; background: radial-gradient(ellipse 60% 80% at 50% 50%, rgba(13,9,4,.55), rgba(13,9,4,.92)); }}
      #cr-roll {{ position: absolute; left: 360px; right: 360px; top: 0; text-align: center; }}
      .cr-title {{ font-family: "Aref Ruqaa", serif; font-weight: 700; color: #f0c766; font-size: 110px; line-height: 1.5; }}
      .cr-name {{ font-family: "Amiri", serif; font-weight: 400; color: #e2b85c; font-size: 40px; margin-bottom: 70px; }}
      .cr-sec {{ margin-bottom: 64px; }}
      .cr-h {{ font-family: "Amiri", serif; font-weight: 700; color: #e2b85c; font-size: 46px; margin-bottom: 14px; }}
      .cr-l {{ font-family: "Amiri", serif; font-weight: 400; color: #f3e9d2; font-size: 38px; line-height: 1.55; }}
      .cr-l .lat {{ font-family: "Inter", "Helvetica Neue", Arial, sans-serif; font-size: 30px; direction: ltr; unicode-bidi: isolate; color: rgba(243,233,210,.92); }}
      .cr-end {{ font-family: "Aref Ruqaa", serif; font-weight: 700; color: #f0c766; font-size: 80px; margin-top: 40px; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1920" data-height="1080">
      <div id="map" data-composition-id="map" data-composition-src="compositions/map.html"
        data-start="0" data-duration="{round(CRED_START,3)}" data-track-index="1" data-track-kind="graphics"
        data-width="1920" data-height="1080" style="z-index:2"></div>
      {chr(10).join('      ' + e for e in tac_divs).lstrip()}
      {chr(10).join('      ' + e for e in els).lstrip()}
      {chr(10).join('      ' + e for e in ov).lstrip()}
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      {chr(10).join('      ' + x for x in tw).lstrip()}
      tl.set({{}}, {{}}, {TOTAL});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
open(os.path.join(HF, "index.html"), "w").write(INDEX)

# ---------- map composition ----------
def P(k):
    return PTS[k]

pins_svg, routes_svg, mtw = [], [], []
shown = set()
route_n = 0
for s in shots:
    if s["kind"] != "map":
        continue
    a, b = s["start"], s["end"]
    n_st = len(s["stops"])
    seg = (b - a) / n_st
    for j, (pt, frm, sc) in enumerate(s["stops"]):
        t0 = a + j * seg
        x, y = P(pt)
        fx, fy = (760, 600) if y > 600 else (900, 520)
        mtw.append(f'move({round(t0 + 0.1,3)}, {round(min(1.8, seg - 0.4),3)}, cam({x}, {y}, {sc}, {fx}, {fy}));')
        if frm:
            fxp, fyp = P(frm)
            route_n += 1
            mx, my = (fxp + x) / 2, (fyp + y) / 2
            # bow the route a little
            dx, dy = x - fxp, y - fyp
            cx, cy = mx - dy * 0.15, my + dx * 0.15
            routes_svg.append(f'<path id="r{route_n}" class="route" pathLength="100" d="M{fxp},{fyp} Q{round(cx,1)},{round(cy,1)} {x},{y}" />')
            mtw.append(f'tl.to("#r{route_n}", {{opacity:0, duration:0.4}}, {round(b + 0.6,3)});')
            mtw.append(f'draw("#r{route_n}", {round(t0 + 0.3,3)}, {round(min(1.4, seg - 0.8),3)});')
        pid = "p-" + pt
        if pt not in shown:
            shown.add(pt)
            name, yr = LBL[pt]
            right = pt in RIGHT
            yrs = f' <tspan class="yr">{yr}</tspan>' if yr else ""
            pins_svg.append(f'<g transform="translate({x},{y})"><g id="{pid}"><circle class="ring" r="10" /><circle class="core" r="10" />'
                            f'<text id="l-{pt}" class="lbl" x="{(24 if right else -24) * (1 if pt in LABEL_ABOVE else -1)}" y="{-26 if pt in LABEL_ABOVE else 12}" text-anchor="{"start" if right else "end"}">{name}{yrs}</text></g></g>')
            mtw.append(f'pin("#{pid}", {round(t0 + min(1.6, seg - 0.6),3)});')
        else:
            mtw.append(f'burst("#{pid}", {round(t0 + 1.0,3)});')
            mtw.append(f'tl.to("#l-{pt}", {{opacity:1, duration:0.4}}, {round(t0 + 0.8,3)});')
        # label only while this map moment is on screen; the dot stays
        mtw.append(f'tl.to("#l-{pt}", {{opacity:0, duration:0.4}}, {round(b + 0.6,3)});')

MAP = f"""<template>
  <style>
    @font-face {{ font-family: "Amiri"; src: url("assets/fonts/Amiri-Bold.ttf"); font-weight: 700; }}
    #root {{ position: absolute; inset: 0; overflow: hidden; background: #0d0904; }}
    #map-cam {{ position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; }}
    #map-img {{ position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; }}
    #map-svg {{ position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; overflow: visible; }}
    .route {{ fill: none; stroke: #e8c46a; stroke-width: 4; stroke-linecap: round; stroke-dasharray: 100 120; stroke-dashoffset: 110;
      filter: drop-shadow(0 0 6px rgba(0,0,0,.7)); }}
    .core {{ fill: #f6d27a; stroke: #2a1a06; stroke-width: 3; }}
    .ring {{ fill: none; stroke: #f6d27a; stroke-width: 3; }}
    .lbl {{ font-family: "Amiri", serif; font-weight: 700; font-size: 34px; fill: #f3e9d2; paint-order: stroke; stroke: rgba(20,12,4,.92);
      stroke-width: 9px; stroke-linejoin: round; }}
    .yr {{ fill: #f2c65e; font-size: 30px; }}
    #map-grade {{ position: absolute; inset: 0; pointer-events: none;
      background: radial-gradient(ellipse 75% 70% at 45% 50%, rgba(0,0,0,0) 40%, rgba(10,6,2,.55) 100%), linear-gradient(rgba(40,24,6,.18), rgba(40,24,6,.18)); }}
    #map-credit {{ position: absolute; left: 40px; bottom: 26px; font: 15px/1 "Inter", sans-serif; color: rgba(243,233,210,.8);
      background: rgba(10,6,2,.55); padding: 6px 10px; border-radius: 4px; direction: ltr; }}
  </style>
  <div id="root" data-composition-id="map" data-width="1920" data-height="1080">
    <div id="map-cam">
      <img id="map-img" src="assets/map/region.jpg" alt="" />
      <svg id="map-svg" viewBox="0 0 1920 1080">
        {chr(10).join('        ' + r for r in routes_svg).lstrip()}
        {chr(10).join('        ' + p for p in pins_svg).lstrip()}
      </svg>
    </div>
    <div id="map-grade" data-layout-ignore></div>
    <div id="map-credit" data-layout-ignore>Imagery: Esri, Maxar, Earthstar Geographics</div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    const cam = (px, py, s, fx, fy) => {{
      const clamp = (v, lo) => Math.min(0, Math.max(lo, v));
      return {{ x: clamp(fx - px * s, 1920 - 1920 * s), y: clamp(fy - py * s, 1080 - 1080 * s), scale: s }};
    }};
    const move = (t, d, c) => tl.to("#map-cam", {{ ...c, duration: d, ease: "power2.inOut" }}, t);
    const draw = (id, t, d) => tl.fromTo(id, {{ strokeDashoffset: 110 }}, {{ strokeDashoffset: 0, duration: d, ease: "power1.inOut" }}, t);
    const pin = (id, t) => {{
      tl.fromTo(id, {{ scale: 0, opacity: 0, transformOrigin: "0px 0px" }}, {{ scale: 1, opacity: 1, duration: 0.45, ease: "back.out(2.2)" }}, t);
      tl.fromTo(id + " .ring", {{ attr: {{ r: 10 }}, opacity: 0.9 }}, {{ attr: {{ r: 46 }}, opacity: 0, duration: 1.2, ease: "power2.out" }}, t + 0.15);
    }};
    const burst = (id, t) => tl.fromTo(id + " .ring", {{ attr: {{ r: 10 }}, opacity: 1 }}, {{ attr: {{ r: 70 }}, opacity: 0, duration: 1.4, ease: "power2.out" }}, t);
    gsap.set("#map-cam", {{ x: 0, y: 0, scale: 1, transformOrigin: "0px 0px" }});
    gsap.set(".route", {{ strokeDashoffset: 110 }});
    gsap.set("#map-svg g[id^=p-]", {{ opacity: 0 }});
    {chr(10).join('    ' + m for m in mtw).lstrip()}
    tl.set({{}}, {{}}, {round(CRED_START,3)});
    window.__timelines["map"] = tl;
  </script>
</template>
"""
open(os.path.join(HF, "compositions/map.html"), "w").write(MAP)

print("TOTAL", TOTAL, "credits at", round(CRED_START, 2), "shots", len(vid_els), "map moments", sum(1 for s in shots if s["kind"] == "map"))
for w in windows:
    print(w[0], round(w[1], 2), round(w[2], 2), w[3] and round(w[3], 2))
print("pixabay", px_rows)
