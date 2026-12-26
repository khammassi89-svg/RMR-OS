#!/usr/bin/env python3
"""Make a 9:16 (1080x1920) TikTok / Shorts / Reels version from the landscape build.

Runs build.py (which writes hf/), then rewrites the generated HTML into hf-v/:
root size, footage crop (object-fit: cover, centre), vertical-safe overlay and
subtitle positions, and a map camera that fills the tall frame.
Assets are shared with hf/ through symlinks.
"""
import os, re, subprocess, sys, shutil

ROOT = os.path.dirname(os.path.abspath(__file__))
HF, HV = os.path.join(ROOT, "hf"), os.path.join(ROOT, "hf-v")
W, H = 1080, 1920
K = H / 1080            # map plate scaled to fill the frame height
IMG_W = round(1920 * K)  # 3413

subprocess.check_call([sys.executable, os.path.join(ROOT, "build.py")], stdout=subprocess.DEVNULL)

os.makedirs(os.path.join(HV, "compositions"), exist_ok=True)
for f in ("hyperframes.json", "meta.json", "package.json", "AGENTS.md", "CLAUDE.md"):
    if os.path.exists(os.path.join(HF, f)):
        shutil.copy(os.path.join(HF, f), os.path.join(HV, f))
if not os.path.exists(os.path.join(HV, "assets")):
    os.symlink(os.path.join(HF, "assets"), os.path.join(HV, "assets"))

def sub(s, old, new, count=None):
    n = s.count(old)
    if n == 0 or (count is not None and n != count):
        raise SystemExit(f"pattern {old!r} found {n} times")
    return s.replace(old, new)

def dims(s):
    s = s.replace('data-width="1920" data-height="1080"', f'data-width="{W}" data-height="{H}"')
    return s.replace("width=1920, height=1080", f"width={W}, height={H}")

# ---------- index ----------
s = dims(open(os.path.join(HF, "index.html")).read())
css = {
    "html, body {{ margin: 0; width: 1920px; height: 1080px;": f"html, body {{ margin: 0; width: {W}px; height: {H}px;",
    ".footage { position: absolute; left: 0; top: 0; width: 1920px; height: 1080px;": f".footage {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px;",
    # chapter card: lower-middle, above the TikTok caption zone
    "background: linear-gradient(to left, rgba(13,9,4,.82) 0%, rgba(13,9,4,.45) 30%, rgba(13,9,4,0) 52%);":
        "background: linear-gradient(to bottom, rgba(13,9,4,.25) 0%, rgba(13,9,4,.82) 16%, rgba(13,9,4,.82) 30%, rgba(13,9,4,0) 46%);",
    ".ch-panel { position: absolute; right: 140px; bottom: 170px; display: flex; flex-direction: column; align-items: flex-start;":
        ".ch-panel { position: absolute; left: 70px; right: 70px; top: 300px; display: flex; flex-direction: column; align-items: center; text-align: center;",
    "font-size: 40px; text-shadow: 0 2px 14px": "font-size: 46px; text-shadow: 0 2px 14px",
    "font-size: 120px; line-height: 1.3;": "font-size: 124px; line-height: 1.3;",
    "transform-origin: 100% 50%; }": "transform-origin: 50% 50%; }",
    ".ti-name { font-family: \"Aref Ruqaa\", serif; font-weight: 700; color: #f0c766; font-size: 170px;":
        ".ti-name { font-family: \"Aref Ruqaa\", serif; font-weight: 700; color: #f0c766; font-size: 136px;",
    ".ti-box { position: absolute; inset: 0;": ".ti-box { position: absolute; left: 50px; right: 50px; top: 0; bottom: 120px;",
    ".ti-rule { width: 380px;": ".ti-rule { width: 320px;",
    ".q-box { position: absolute; left: 240px; right: 240px; top: 0; bottom: 0;": ".q-box { position: absolute; left: 80px; right: 80px; top: 0; bottom: 160px;",
    "font-size: 66px; line-height: 1.6;": "font-size: 64px; line-height: 1.6;",
    "#cr-bg { position: absolute; inset: 0; width: 1920px; height: 1080px;": f"#cr-bg {{ position: absolute; inset: 0; width: {W}px; height: {H}px;",
    "#cr-roll { position: absolute; left: 360px; right: 360px;": "#cr-roll { position: absolute; left: 70px; right: 70px;",
    "font-size: 110px; line-height: 1.5; }": "font-size: 100px; line-height: 1.5; }",
    "font-size: 30px; direction: ltr;": "font-size: 32px; direction: ltr;",
    ".kin { position: absolute; left: 0; right: 0; top: 120px;": ".kin { position: absolute; left: 40px; right: 40px; top: 720px;",
    ".kin.low { top: auto; bottom: 190px; }": ".kin.low { top: auto; bottom: 300px; }",
    # watermark: top-left, below the TikTok / Shorts top bar
    "#wm { position: absolute; left: 36px; top: 30px; width: 88px; height: 88px;": "#wm { position: absolute; left: 40px; top: 230px; width: 104px; height: 104px;",
    "color: #f2c65e; font-size: 96px; line-height: 1.25;": "color: #f2c65e; font-size: 88px; line-height: 1.25; text-align: center;",
}
for a, b in css.items():
    s = sub(s, a.replace("{{", "{"), b)
# chapter card should not carry a right-aligned rule
s = sub(s, 'tl.fromTo("#cr-roll", {y:1080}', f'tl.fromTo("#cr-roll", {{y:{H}}}')
s = sub(s, 'offsetHeight - 760)', 'offsetHeight - 1500)')
# artifacts/focus.json {clip name: subject centre 0..1}: keep an off-centre subject inside the tall crop
FOC = os.path.join(ROOT, "artifacts/focus.json")
if os.path.exists(FOC):
    import json
    for n, c in json.load(open(FOC)).items():
        x = max(0, min(100, round((c * IMG_W - W / 2) / (IMG_W - W) * 100)))
        s = re.sub(rf'(src="assets/video/{re.escape(n)}\.mp4"[^>]*style=")', rf'\g<1>object-position:{x}% 50%;', s)
open(os.path.join(HV, "index.html"), "w").write(s)

# ---------- tactical battle maps: rebuilt for the tall frame ----------
import json
if os.path.exists(os.path.join(ROOT, "artifacts/tac_shots.json")) and json.load(open(os.path.join(ROOT, "artifacts/tac_shots.json"))):
    sys.path.insert(0, ROOT)
    import tactics
    TPX = tactics.plates(W, H)
    for ent in json.load(open(os.path.join(ROOT, "artifacts/tac_shots.json"))):
        cid, scene, d = ent[:3]
        if len(ent) > 3:   # word-cued acts already resolved to fractions by build.py
            tactics.SCENES[scene]["acts"] = [tuple(x) for x in ent[3]]
        open(os.path.join(HV, f"compositions/{cid}.html"), "w").write(
            tactics.tac_html(scene, d, TPX[scene], W, H).replace(f'tac_{scene}"', f'{cid}"'))

# ---------- subtitles: higher up, clear of the TikTok/Shorts UI ----------
s = dims(open(os.path.join(HF, "compositions/subs.html")).read())
s = sub(s, ".sc { position: absolute; left: 160px; right: 160px; bottom: 54px;", ".sc { position: absolute; left: 60px; right: 60px; bottom: 560px;")
s = sub(s, "font-size: 46px; line-height: 1.5;", "font-size: 54px; line-height: 1.45;")
open(os.path.join(HV, "compositions/subs.html"), "w").write(s)

# ---------- map: plate scaled to fill the height, camera recentred ----------
s = dims(open(os.path.join(HF, "compositions/map.html")).read())
for el in ("map-cam", "map-img", "map-svg"):
    s = sub(s, f"#{el} {{ position: absolute; left: 0; top: 0; width: 1920px; height: 1080px;",
            f"#{el} {{ position: absolute; left: 0; top: 0; width: {IMG_W}px; height: {H}px;")
s = sub(s, "font-size: 34px; fill: #f3e9d2;", "font-size: 27px; fill: #f3e9d2;")
s = sub(s, "#map-credit { position: absolute; left: 40px; bottom: 26px;", "#map-credit { position: absolute; left: 40px; top: 60px;")
s = sub(s, "return { x: clamp(fx - px * s, 1920 - 1920 * s), y: clamp(fy - py * s, 1080 - 1080 * s), scale: s };",
        f"return {{ x: clamp({W // 2} - px * {K:.6f} * s, {W} - {IMG_W} * s), y: clamp(900 - py * {K:.6f} * s, {H} - {H} * s), scale: s }};")
# start centred on Makkah instead of the plate's left edge
s = sub(s, 'gsap.set("#map-cam", { x: 0, y: 0, scale: 1,',
        f'gsap.set("#map-cam", {{ x: {round(W / 2 - 913.5 * K)}, y: 0, scale: 1,')
# labels above their pins so they stay clear of the subtitle band
s = re.sub(r'(class="lbl" x="-?\d+") y="-?\d+"', r'\1 y="-30"', s)
open(os.path.join(HV, "compositions/map.html"), "w").write(s)
print("vertical project written to", HV)
