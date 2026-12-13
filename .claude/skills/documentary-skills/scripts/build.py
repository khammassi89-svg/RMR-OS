#!/usr/bin/env python3
"""Build the HyperFrames documentary 'Khalid ibn al-Walid' from a shot plan.

Writes hf/index.html and hf/compositions/map.html, plus artifacts/credits.json
and an SRT subtitle file.
"""
import json, os, subprocess, html

ROOT = os.path.dirname(os.path.abspath(__file__))
HF = os.path.join(ROOT, "hf")
SCRIPT = json.load(open(os.path.join(ROOT, "artifacts/script.json")))
TEXT = {s["id"]: s for s in SCRIPT}

def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))

AUD = {s["id"]: dur(os.path.join(HF, "assets/audio", s["id"] + ".wav")) for s in SCRIPT}

# ---------- map points (region plate z5.4, centre 40.6E 28.3N) ----------
PTS = json.load(open(os.path.join(ROOT, "artifacts/map_points.json")))
LBL = {"tikrit": ("تكريت", "٥٣٢هـ"), "mosul": ("الموصل", ""), "baalbek": ("بعلبك", ""), "damascus": ("دمشق", ""),
       "aleppo": ("حلب", "٥٧٩هـ"), "cairo": ("القاهرة", "٥٦٤هـ"), "alexandria": ("الإسكندرية", ""), "hattin": ("حطين", "٥٨٣هـ"),
       "tiberias": ("طبرية", ""), "quds": ("القدس", "٥٨٣هـ"), "acre": ("عكا", "٥٨٧هـ"), "arsuf": ("أرسوف", "٥٨٧هـ"),
       "ramla": ("الرملة", "٥٨٨هـ"), "karak": ("الكرك", ""), "aila": ("أيلة", "٥٧٨هـ")}
# label side: drawn to the right (start) for these points
RIGHT = {"tikrit", "mosul", "aleppo", "damascus", "baalbek", "karak", "tiberias"}
LABEL_ABOVE = {"hattin", "quds"}

# ---------- shot plan ----------
# ("v", file, weight[, media_start]) footage ; ("m", [stops], weight) map moment ; ("dive", w)
# a map stop: (point, from_point_or_None, scale)
PLAN = {
 "s01": [("v", "ai_n_hattin", 4), ("tac", "intro_lake", 11), ("v", "ai_quds", 5), ("v", "ai_n_tikrit", 4.5)],
 "TITLE": [("v", "f03_sunrise", 1)],
 "s02": [("dive", 6.0), ("m", [("tikrit", None, 1.35)], 3.5), ("v", "ai_n_tikrit", 5, 3), ("v", "p136317", 4),
         ("m", [("mosul", "tikrit", 1.3), ("baalbek", "mosul", 1.3), ("damascus", "baalbek", 1.4)], 6.5), ("v", "ai_n_mosul", 4.5), ("v", "ai_n_baalbek", 4.5), ("v", "ai_n_damascus", 5), ("v", "p140568", 4.5)],
 "s03": [("v", "p126801", 4), ("tac", "egypt_campaigns", 13), ("v", "ai_n_sinai", 5), ("v", "ai_n_cairo", 5), ("v", "p216244", 4.5)],
 "s04": [("tac", "cairo_entry", 10), ("v", "ai_n_zuwayla", 5), ("v", "ai_palace_hall", 5), ("v", "p14866", 4.5), ("v", "f03_sunrise", 4.5, 3)],
 "s05": [("v", "ai_scroll", 5), ("v", "ai_n_cairo", 4.5, 4), ("v", "ai_banner", 5), ("v", "ai_n_cairo_citadel", 5.5), ("v", "ai_nile", 4.5)],
 "s06": [("tac", "unification", 13), ("v", "ai_n_damascus", 4.5, 3), ("v", "ai_board_chess", 4.5), ("v", "ai_n_mosul", 4.5, 3)],
 "s07": [("v", "ai_n_karak", 4.5), ("tac", "karak_raids", 12.5), ("v", "ai_n_aila", 4.5), ("v", "ai_redsea", 4)],
 "s08": [("m", [("tiberias", "damascus", 1.7)], 3.5), ("tac", "hattin_march", 13), ("v", "ai_n_jordan", 4.5), ("v", "ai_well", 4.5), ("v", "ai_n_tiberias", 4.5)],
 "s09": [("m", [("hattin", "tiberias", 1.9)], 3), ("tac", "hattin_battle", 12), ("v", "ai_n_hattin", 5, 3), ("v", "ai_tent", 6), ("v", "ai_board_hattin", 4.5)],
 "s10": [("v", "ai_n_acre", 4), ("m", [("quds", "hattin", 1.7)], 3.5), ("tac", "quds_siege", 12), ("v", "ai_quds", 5, 3), ("v", "ai_board_siege", 4.5)],
 "s11": [("v", "p182137", 4.5), ("v", "ai_quds_gate", 5), ("v", "ai_rosewater", 5.5), ("v", "ai_n_aqsa_in", 5.5), ("v", "ai_minbar", 5.5), ("v", "ai_quds", 4.5, 1)],
 "s12": [("tac", "acre_arsuf", 13), ("v", "ai_n_acre", 4.5, 3), ("v", "ai_n_arsuf", 5), ("v", "ai_board_coast", 4.5)],
 "s13": [("tac", "ramla_truce", 10), ("v", "ai_scroll", 5, 3), ("v", "p153484", 5), ("v", "p182137", 4.5, 4)],
 "s14": [("m", [("damascus", "ramla", 1.5)], 3.5), ("v", "f03_sunrise", 4.5, 6), ("v", "ai_n_damascus", 5, 2), ("v", "ai_coins", 6), ("v", "p14866", 4.5, 4), ("v", "ai_n_tomb", 6.5)],
 "s15": [("v", "f10_end", 1)],
}

# natural sound bed per window (in place of music): name in assets/sfx, volume under narration
AMB_SEC = {
 "s01": [("wind_light", 0.34), ("crickets", 0.10)], "TITLE": [("wind_heavy", 0.50)],
 "s02": [("creek", 0.26), ("wind_light", 0.12)], "s03": [("wind_heavy", 0.26)], "s04": [("pigeons", 0.32), ("wind_light", 0.12)], "s05": [("pigeons", 0.30)],
 "s06": [("wind_light", 0.30)], "s07": [("wind_light", 0.22), ("waves", 0.22)],
 "s08": [("wind_heavy", 0.26), ("crickets", 0.20)], "s09": [("thunder", 0.28), ("tent", 0.16)],
 "s10": [("wind_light", 0.28), ("thunder", 0.10)], "s11": [("stream_birds", 0.28)], "s12": [("waves", 0.28), ("thunder", 0.14)],
 "s13": [("stream_birds", 0.24)], "s14": [("wind_light", 0.24)], "s15": [("wind_light", 0.34)], "CREDITS": [("wind_light", 0.42)],
}

CHAPTER_NO = {}
n = 0
for s in SCRIPT:
    if s["title"]:
        n += 1
        CHAPTER_NO[s["id"]] = n
AR_DIG = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")
ORD = ["", "الأول", "الثاني", "الثالث", "الرابع", "الخامس", "السادس", "السابع", "الثامن", "التاسع", "العاشر",
       "الحادي عشر", "الثاني عشر", "الثالث عشر"]

# ---------- timing ----------
GAP = 1.0
PRE = 1.3        # chapter card lead before narration
XF = 0.5         # crossfade
TITLE_LEN = 6.5
CREDITS_LEN = 44.0

windows = []     # (key, vis_start, vis_end, vo_start)
t = 0.0
order = [s["id"] for s in SCRIPT]
for i, sid in enumerate(order):
    pre = PRE if TEXT[sid]["title"] else 0.8
    if sid == "s15":
        pre = 1.2
    vo = t + pre
    end = vo + AUD[sid] + GAP
    if sid == "s15":
        end = vo + AUD[sid] + 2.6
    windows.append((sid, t, end, vo))
    t = end
    if sid == "s01":
        windows.append(("TITLE", t, t + TITLE_LEN, None))
        t += TITLE_LEN
CRED_START = t
TOTAL = round(CRED_START + CREDITS_LEN, 2)

# ---------- expand shots ----------
shots = []  # dict(kind, file, start, end, mstart)
for key, a, b, vo in windows:
    plan = PLAN[key]
    W = sum(p[2] if p[0] in ("v", "m", "tac") else p[1] for p in plan)
    x = a
    for p in plan:
        w = p[2] if p[0] in ("v", "m", "tac") else p[1]
        d = (b - a) * w / W
        if p[0] == "dive":
            shots.append(dict(kind="dive", file="assets/map/dive.mp4", start=x, end=x + d, ms=0, key=key))
        elif p[0] == "m":
            shots.append(dict(kind="map", stops=p[1], start=x, end=x + d, key=key))
        elif p[0] == "tac":
            shots.append(dict(kind="tac", scene=p[1], start=x, end=x + d, key=key))
        else:
            shots.append(dict(kind="v", file=f"assets/video/{p[1]}.mp4", start=x, end=x + d, ms=p[3] if len(p) > 3 else 0, key=key))
        x += d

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
            raise SystemExit(f"shot too long for {s['file']}: {en-st:.2f}s > {srcdur:.2f}s")
    prev_map = i > 0 and shots[i - 1]["kind"] == "map"
    vid_els.append(dict(file=s["file"], st=round(st, 3), en=round(en, 3), ms=round(s["ms"], 3),
                        fade_in=i > 0, fade_out=fade_out, dive=s["kind"] == "dive", key=s["key"]))

# credits background must cover the last shot's tail: last footage ends at CRED_START

# ---------- credits data ----------
PIX = {}
for tsv in ("artifacts/pixabay_khalid.tsv", "artifacts/pixabay_saladin.tsv"):
    for line in open(os.path.join(ROOT, tsv)):
        f = line.rstrip("\n").split("\t")
        if len(f) > 3 and f[1] not in PIX:
            PIX[f[1]] = (f[2], "ai generated" in f[3].lower())
SRC = {"f01_horse": "6574", "f02_mount": "70577", "f03_sunrise": "26085", "f05_gallop": "206140", "f06_dune": "389949",
       "f07_camels": "112040", "f08_dust": "365000", "f09_ruins": "33241", "f10_end": "38270", "v_kaaba": "198048",
       "v_medina": "198163"}
USERS = {"6574": "Yoniteck", "70577": "Amirirani", "26085": "TeeFarm", "206140": "SkyScapeDrone", "389949": "doktorkleinmusic",
         "112040": "Eaktas06", "365000": "doktorkleinmusic", "33241": "caelan", "38270": "AndersonCampos",
         "198048": "muhammadarhamamin77800", "198163": "muhammadarhamamin77800", "198164": "muhammadarhamamin77800",
         "198162": "muhammadarhamamin77800"}
AIGEN = {"365000"}
used_px = []
for v in vid_els:
    name = os.path.basename(v["file"])[:-4]
    pid = SRC.get(name) or (name[1:] if name.startswith("p") and name[1:].isdigit() else None)
    if pid and pid not in used_px:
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
          f'<div class="ti-name">صلاح الدين الأيوبي</div><div class="ti-rule"></div><div class="ti-sub">محرّر القدس</div></div></div>')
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
    ("s03", "وقال", None, "«فسِرتُ معه كأنما أُساق إلى الموت»", "الكامل في التاريخ لابن الأثير"),
    ("s13", "وكتب", None, "«ولقد كان حبُّ الجهاد والشغف به قد استولى على قلبه وسائر جوانحه استيلاءً عظيمًا»", "النوادر السلطانية لابن شداد"),
    ("s14", "ويقول", None, "«ولم يخلّف ملكًا ولا دارًا ولا عقارًا ولا بستانًا ولا قرية ولا مزرعة»", "النوادر السلطانية لابن شداد"),
]
_WT = json.load(open(os.path.join(ROOT, "artifacts/word_times.json")))
def cue_time(sid, cue):
    if not isinstance(cue, str):
        return cue
    for w, a, b in _WT[sid]:
        if w.startswith(cue):
            return max(0.0, a - 0.3)
    raise SystemExit(f"cue {cue!r} not found in {sid}")
QUOTES = [(sid, cue_time(sid, so), eo, txt, src) for sid, so, eo, txt, src in QUOTES]
for qi, (sid, so, eo, txt, src) in enumerate(QUOTES):
    _, a, b, vo = win(sid)
    t0 = round(vo + so, 3)
    t1 = round(vo + eo, 3) if eo else round(b - 0.2, 3)
    qid = f"q{qi}"
    ov.append(f'<div id="{qid}" class="clip quote" data-start="{t0}" data-duration="{round(t1 - t0, 3)}" data-track-index="7">'
              f'<div class="q-shade"></div><div class="q-box"><div class="q-txt">{esc(txt)}</div><div class="q-rule"></div>'
              f'<div class="q-src">{esc(src)}</div></div></div>')
    tw += [f'tl.fromTo("#{qid} .q-shade", {{opacity:0}}, {{opacity:1, duration:0.7}}, {t0});',
           f'tl.fromTo("#{qid} .q-txt", {{opacity:0, y:18}}, {{opacity:1, y:0, duration:1.0, ease:"power2.out"}}, {t0 + 0.3});',
           f'tl.fromTo("#{qid} .q-rule", {{scaleX:0}}, {{scaleX:1, duration:0.7, ease:"power2.out"}}, {t0 + 0.9});',
           f'tl.fromTo("#{qid} .q-src", {{opacity:0}}, {{opacity:1, duration:0.7}}, {t0 + 1.2});',
           f'tl.to("#{qid}", {{opacity:0, duration:0.5, ease:"power1.in"}}, {round(t1 - 0.5, 3)});']

# kinetic callouts: a year or number stamps onto the screen on its cue word (section, cue, nth match, big, small)
KINETIC = [
    ("s01", "ثلاث", 0, "٥٨٣هـ", "حطين"), ("s01", "إحدى", 0, "٩١ سنة", "والقدس في يد الصليبيين"),
    ("s02", "اثنتين", 0, "٥٣٢هـ", "مولد يوسف بن أيوب · تكريت"),
    ("s03", "ثلاث", 0, "٣ حملات", "إلى مصر"),
    ("s04", "أربع", 0, "٥٦٤هـ", "وزيرًا في القاهرة"), ("s04", "الحادية", 0, "٣١ سنة", "عمر الوزير الجديد"),
    ("s05", "سبع", 0, "٥٦٧هـ", "نهاية الدولة الفاطمية"), ("s05", "مئتي", 0, "+٢٠٠ سنة", "من حكم الفاطميين"),
    ("s06", "تسع", 0, "٥٦٩هـ", "وفاة نور الدين"),
    ("s07", "ثمان", 0, "٥٧٨هـ", "حملة البحر الأحمر"),
    ("s09", "وانتهى", 0, "٢٤ ربيع الآخر ٥٨٣هـ", "يوم حطين"),
    ("s10", "السابع", 0, "٢٧ رجب ٥٨٣هـ", "فتح القدس"),
    ("s11", "آلاف", 0, "آلاف", "أُعتقوا بلا فدية"),
    ("s12", "سبع", 0, "٥٨٧هـ", "سقوط عكا"),
    ("s13", "ثمان", 0, "٥٨٨هـ", "صلح الرملة"),
    ("s14", "صفر", 0, "صفر ٥٨٩هـ", "وفاة صلاح الدين"), ("s14", "وأربعين", 0, "٤٧ درهمًا", "كل ما ترك في خزانته"),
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
    kid = f"k{ki}"
    low = any(sh["kind"] == "tac" and sh["scene"] != "ramla_truce" and sh["start"] - 0.5 <= t0 <= sh["end"] for sh in shots)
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

# closing line (s15)
_, ca, cb, cvo = win("s15")
ov.append(f'<div id="closing" class="clip" data-start="{round(cvo,3)}" data-duration="{round(cb-cvo,3)}" data-track-index="6">'
          f'<div class="ti-shade"></div><div class="ti-box"><div class="cl-txt">رحمه الله</div><div class="ti-name">صلاح الدين الأيوبي</div></div></div>')
tw += [f'tl.fromTo("#closing .ti-shade", {{opacity:0}}, {{opacity:1, duration:0.8}}, {cvo});',
       f'tl.fromTo("#closing .cl-txt", {{opacity:0}}, {{opacity:1, duration:0.9}}, {cvo + 0.3});',
       f'tl.fromTo("#closing .ti-name", {{opacity:0, scale:0.95}}, {{opacity:1, scale:1, duration:1.4, ease:"power2.out"}}, {cvo + 1.0});',
       f'tl.to("#closing .ti-box", {{opacity:0, duration:0.8}}, {cb - 0.9});']

# credits
cr = []
def sec(title, lines):
    cr.append(f'<div class="cr-sec"><div class="cr-h">{esc(title)}</div>' + "".join(f'<div class="cr-l">{l}</div>' for l in lines) + "</div>")
sec("التعليق الصوتي", ["صوت مولَّد بالذكاء الاصطناعي"])
sec("المراجع التاريخية", ["النوادر السلطانية والمحاسن اليوسفية، لابن شداد", "الفتح القسي في الفتح القدسي، للعماد الأصفهاني",
                          "الكامل في التاريخ، لابن الأثير", "كتاب الروضتين في أخبار الدولتين، لأبي شامة", "وفيات الأعيان، لابن خلكان",
                          "البداية والنهاية، لابن كثير", "سير أعلام النبلاء، للذهبي"])
px_lines = []
for pid, user, ai in px_rows:
    px_lines.append(f'<span class="lat">{esc(user)} — Pixabay #{pid}{" (AI-generated by creator)" if ai else ""}</span>')
sec("لقطات الفيديو الحقيقية", ['<span class="lat">Pixabay · Pixabay Content License</span>'] + px_lines)
sec("صور الأماكن والأشياء المولَّدة", ["مشاهد تمثيلية للأماكن والجماد مولَّدة بالذكاء الاصطناعي", '<span class="lat">Higgsfield · Soul</span>'])
SFX = [l.rstrip("\n").split("\t") for l in open(os.path.join(ROOT, "artifacts/sfx.tsv"))][1:]
used_sfx = sorted({n for v in AMB_SEC.values() for n, _ in v} | {"fx_flare", "fx_stampede", "fx_burn", "fx_stone", "fx_gust"})
sec("المؤثرات الصوتية الطبيعية", ['<span class="lat">Epidemic Sound (via Higgsfield)</span>'] +
    [f'<span class="lat">{esc(t)}</span>' for n, t, _ in SFX if n in used_sfx])
sec("الخرائط", ['<span class="lat">Esri World Imagery — Esri, Maxar, Earthstar Geographics</span>'])
sec("الخطوط", ['<span class="lat">Amiri · Aref Ruqaa — SIL Open Font License 1.1</span>'])
sec("تنبيه", ["يحتوي هذا الفيلم على صوت وصور مولَّدة بالذكاء الاصطناعي.",
              "لا يظهر فيه تصوير لأي نبي أو صحابي، ولا صور لبشر أو كائنات حية؛ الجيوش ممثلة بأشكال هندسية على الخرائط.",
              "الفيلم بلا موسيقى؛ الخلفية أصوات طبيعية فقط. الأقوال المنقولة من المصادر المذكورة بتصرف يسير."])
CRED_HTML = "".join(cr)
els.append(f'<div id="credits" class="clip" data-start="{round(CRED_START - 0.6,3)}" data-duration="{round(TOTAL - CRED_START + 0.6,3)}" data-track-index="8">'
           f'<img id="cr-bg" src="assets/map/region.jpg" alt="" /><div id="cr-dim"></div>'
           f'<div id="cr-roll" data-layout-allow-overflow><div class="cr-title">المصادر والحقوق</div><div class="cr-name">صلاح الدين يوسف بن أيوب · محرّر القدس</div>{CRED_HTML}'
           f'<div class="cr-end">والله أعلم</div></div></div>')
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
        if w[0][-1] == "." or (w[0][-1] in P and n >= 18) or (n >= 42 and not ends_soon):
            flush(); cur = []
    flush()
# tidy timing: min duration, no overlaps, small hold after the last word
for i, c in enumerate(cues):
    c[1] = max(c[1] + 0.25, c[0] + 0.9)
    if i + 1 < len(cues):
        c[1] = min(c[1], cues[i + 1][0] - 0.04)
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
open(os.path.join(ROOT, "artifacts/salah-al-din.ar.srt"), "w").write(
    "\n".join(f"{i+1}\n{ts(a)} --> {ts(b)}\n{t}\n" for i, (a, b, t) in enumerate(cues)))
print("subtitle cues", len(cues))

# ---------- tactical battle maps (armies as geometric symbols) ----------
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
    open(os.path.join(HF, f"compositions/{cid}.html"), "w").write(
        tactics.tac_html(s["scene"], round(t1 - t0, 3), TAC_PX[s["scene"]]).replace(f'tac_{s["scene"]}"', f'{cid}"'))
    tac_divs.append(f'<div id="{cid}" data-composition-id="{cid}" data-composition-src="compositions/{cid}.html" data-start="{t0}" '
                    f'data-duration="{round(t1 - t0, 3)}" data-track-index="2" data-track-kind="graphics" data-width="1920" data-height="1080" style="z-index:2"></div>')
    tac_list.append([cid, s["scene"], round(t1 - t0, 3)])
    for et, ek in tactics.tac_events(s["scene"], round(t1 - t0, 3)):
        SFX_EV.append((round(t0 + et, 3), ek))
# spot effects: (file, length s, volume)
FX = {"gust": ("fx_gust", 3.0, 0.30), "clash": ("fx_flare", 4.3, 0.42), "fire": ("fx_burn", 7.0, 0.30),
      "march": ("fx_stampede", 4.5, 0.20), "stone": ("fx_stone", 3.5, 0.30)}
for fi, (st, kind) in enumerate(sorted(SFX_EV)):
    name, ln, vol = FX[kind]
    ln = round(min(ln, CRED_START - st), 2)
    off = (fi * 7) % 20 if kind in ("march", "fire") else 0
    fn = f"{name}_{fi}.wav"; out = os.path.join(AMB_DIR, fn)
    if not os.path.exists(out):
        subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-ss", str(off), "-i", os.path.join(ROOT, "assets/sfx", name + ".mp3"), "-t", str(ln),
            "-af", f"aformat=channel_layouts=stereo,aresample=48000,highpass=f=50,loudnorm=I=-20:TP=-2:LRA=11,afade=t=in:d=0.08,afade=t=out:st={max(0.1, ln-1.0)}:d=1.0",
            "-c:a", "pcm_s16le", out])
    els.append(f'<audio id="fx{fi}" class="clip" src="assets/amb/{fn}" data-start="{round(st,3)}" data-duration="{ln}" '
               f'data-track-index="{14 + fi % 4}" data-volume="{vol}"></audio>')
print("spot effects", len(SFX_EV))
json.dump(tac_list, open(os.path.join(ROOT, "artifacts/tac_shots.json"), "w"))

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
      .q-box {{ position: absolute; left: 240px; right: 240px; top: 0; bottom: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 22px; text-align: center; }}
      .q-txt {{ font-family: "Amiri", serif; font-weight: 700; color: #f3e9d2; font-size: 66px; line-height: 1.6; text-shadow: 0 3px 22px rgba(0,0,0,.8); }}
      .q-rule {{ width: 200px; height: 3px; background: #d4ad57; }}
      .q-src {{ font-family: "Amiri", serif; font-weight: 400; color: #e2b85c; font-size: 38px; }}
      .kin {{ position: absolute; left: 0; right: 0; top: 120px; z-index: 7; display: flex; flex-direction: column; align-items: center; gap: 6px; direction: rtl; pointer-events: none; }}
      .kin.low {{ top: auto; bottom: 190px; }}
      .kin-big {{ font-family: "Amiri", serif; font-weight: 700; color: #f2c65e; font-size: 96px; line-height: 1.25; text-shadow: 0 4px 26px rgba(0,0,0,.9), 0 0 2px rgba(0,0,0,.9); }}
      .kin-rule {{ width: 220px; height: 3px; background: #d4ad57; box-shadow: 0 2px 10px rgba(0,0,0,.6); }}
      .kin-sm {{ font-family: "Amiri", serif; font-weight: 700; color: #f3e9d2; font-size: 42px; text-shadow: 0 2px 16px rgba(0,0,0,.9); }}
      .flash {{ position: absolute; inset: 0; z-index: 5; background: radial-gradient(ellipse at 50% 50%, #fff3d0 0%, #f0c060 60%, #b07020 100%); opacity: 0; }}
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
            mtw.append(f'draw("#r{route_n}", {round(t0 + 0.3,3)}, {round(min(1.4, seg - 0.8),3)});')
        pid = "p-" + pt
        if pt not in shown:
            shown.add(pt)
            name, yr = LBL[pt]
            right = pt in RIGHT
            yrs = f' <tspan class="yr">{yr}</tspan>' if yr else ""
            pins_svg.append(f'<g transform="translate({x},{y})"><g id="{pid}"><circle class="ring" r="10" /><circle class="core" r="10" />'
                            f'<text id="l-{pt}" class="lbl" x="{24 if right else -24}" y="{-26 if pt in LABEL_ABOVE else 12}" text-anchor="{"start" if right else "end"}">{name}{yrs}</text></g></g>')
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
