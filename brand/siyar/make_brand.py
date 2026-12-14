"""Channel brand kit: logo options, profile picture, watermark, YouTube banner, Facebook cover, video thumbnails.
Usage: python make_brand.py            -> writes everything to out/
Edit NAME / NAMES / THUMBS below and run again. Rendered with headless Chromium (transparent PNGs where needed)."""
import os, subprocess

ROOT = os.path.dirname(os.path.abspath(__file__))
A = "file://" + os.path.join(ROOT, "assets")
OUT = os.path.join(ROOT, "out"); os.makedirs(OUT, exist_ok=True)
CHROME = os.environ.get("CHROME", "/opt/pw-browsers/chromium-1243/chrome-linux64/chrome")

NAME = {"ar": "سِيَر", "en": "SIYAR", "tag_ar": "سِيَرُ من صنعوا التاريخ", "tag_en": "Lives that shaped history", "fs": 0.235}
NAMES = [  # logo options shown side by side
    {"ar": "أثر", "en": "ATHAR"},
    {"ar": "سِيَر", "en": "SIYAR", "fs": 0.235},
    {"ar": "رِواق", "en": "RIWAQ"},
]
THUMBS = [
    {"id": "omar", "bg": "bg_omar.png", "pos": "70% 50%", "name": "عمر بن الخطاب", "hook": "حكم من الشام إلى العراق", "hook2": "بثوبٍ مرقّع"},
    {"id": "khalid", "bg": "bg_khalid.png", "pos": "60% 50%", "name": "خالد بن الوليد", "hook": "سيف الله المسلول", "hook2": ""},
    {"id": "saladin", "bg": "bg_saladin.png", "pos": "50% 50%", "name": "صلاح الدين", "hook": "الطريق إلى القدس", "hook2": "١١٨٧م"},
]
GOLD, GOLD2, CREAM, DARK = "#e2b85c", "#f0c766", "#f3e9d2", "#0d0904"

CSS = f"""
@font-face {{ font-family: Amiri; src: url({A}/Amiri-Bold.ttf); font-weight: 700; }}
@font-face {{ font-family: Amiri; src: url({A}/Amiri-Regular.ttf); font-weight: 400; }}
@font-face {{ font-family: Ruqaa; src: url({A}/ArefRuqaa-Bold.ttf); font-weight: 700; }}
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
html, body {{ background: transparent; overflow: hidden; }}
.rtl {{ direction: rtl; }}
"""


def arch(w, color=GOLD, inner=True, star=True):
    """Pointed arch (a mihrab / riwaq doorway) used as the mark."""
    h = w * 1.38
    s = f'<svg width="{w}" height="{h}" viewBox="0 -16 200 276" xmlns="http://www.w3.org/2000/svg">'
    s += f'<path d="M24 256 V128 Q24 52 100 14 Q176 52 176 128 V256" fill="none" stroke="{color}" stroke-width="9" stroke-linecap="round"/>'
    if inner:
        s += f'<path d="M44 256 V134 Q44 74 100 42 Q156 74 156 134 V256" fill="none" stroke="{color}" stroke-width="3" opacity=".7"/>'
    if star:  # small eight-pointed star at the apex
        s += f'<g transform="translate(100 -2) scale(.9)" fill="{color}"><rect x="-7" y="-7" width="14" height="14"/><rect x="-7" y="-7" width="14" height="14" transform="rotate(45)"/></g>'
    return s + "</svg>"


def shot(name, html, w, h, transparent=True):
    p = os.path.join(OUT, name + ".html")
    open(p, "w").write(f"<!doctype html><html><head><meta charset=utf-8><style>{CSS}</style></head>"
                       f"<body style='width:{w}px;height:{h}px'>{html}</body></html>")
    out = os.path.join(OUT, name + ".png")
    subprocess.run([CHROME, "--headless", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files",
                    *(["--default-background-color=00000000"] if transparent else []), f"--window-size={w},{h}",
                    "--virtual-time-budget=2500", f"--screenshot={out}", "file://" + p], check=True, capture_output=True)
    os.remove(p); print("wrote", os.path.relpath(out, ROOT))


def profile(n, size=800):
    """Square profile picture; everything sits inside the circle YouTube/TikTok/Facebook crop to."""
    return f"""<div style="width:{size}px;height:{size}px;background:radial-gradient(circle at 50% 42%, #2a1d0c 0%, {DARK} 70%);
      position:relative;display:flex;align-items:center;justify-content:center">
      <div style="position:absolute;left:50%;top:{size*0.06}px;transform:translateX(-50%)">{arch(size*0.53)}</div>
      <div class=rtl style="position:absolute;left:0;right:0;top:{size*0.315}px;text-align:center;font-family:Ruqaa;font-weight:700;
        font-size:{size*n.get('fs', 0.25)}px;line-height:1.3;color:{GOLD2};text-shadow:0 6px 30px rgba(0,0,0,.6)">{n['ar']}</div>
      <div style="position:absolute;left:0;right:0;top:{size*0.655}px;text-align:center;font-family:Amiri;font-weight:700;
        font-size:{size*0.058}px;letter-spacing:{size*0.022}px;color:{CREAM}">{n['en']}</div>
    </div>"""


def watermark(h=150):
    """Burned-in channel mark for every video: arch + Arabic name + Latin name, cream with a soft shadow."""
    return f"""<div style="height:{h}px;display:flex;align-items:center;gap:{h*0.12}px;padding:0 {h*0.15}px;
      filter:drop-shadow(0 2px 6px rgba(0,0,0,.75))">
      <div>{arch(h*0.62, CREAM, inner=False)}</div>
      <div style="display:flex;flex-direction:column;align-items:center">
        <div class=rtl style="font-family:Ruqaa;font-weight:700;font-size:{h*0.48}px;line-height:1.05;color:{CREAM}">{NAME['ar']}</div>
        <div style="font-family:Amiri;font-weight:700;font-size:{h*0.15}px;letter-spacing:{h*0.05}px;color:{CREAM}">{NAME['en']}</div>
      </div></div>"""


def lockup(scale=1.0):
    s = scale
    return f"""<div style="display:flex;align-items:center;gap:{40*s}px;direction:ltr">
      <div>{arch(150*s)}</div>
      <div style="display:flex;flex-direction:column;align-items:flex-start">
        <div class=rtl style="font-family:Ruqaa;font-weight:700;font-size:{170*s}px;line-height:1.15;color:{GOLD2};text-shadow:0 6px 30px rgba(0,0,0,.6)">{NAME['ar']}</div>
        <div style="font-family:Amiri;font-weight:700;font-size:{44*s}px;letter-spacing:{16*s}px;color:{CREAM}">{NAME['en']}</div>
      </div></div>"""


def banner(w, h, safe_w, safe_h):
    """Three film stills blended behind a dark wash; logo and taglines inside the safe area every device shows."""
    imgs = "".join(f'<div style="flex:1;background:url({A}/{b}) center/cover"></div>' for b in ("bg_hattin.png", "bg_iliya.png", "bg_khalid.png"))
    return f"""<div style="width:{w}px;height:{h}px;position:relative;background:{DARK};overflow:hidden">
      <div style="position:absolute;inset:0;display:flex;filter:sepia(.35) saturate(.9) brightness(.55)">{imgs}</div>
      <div style="position:absolute;inset:0;background:radial-gradient(ellipse {safe_w*0.75}px {safe_h*1.1}px at 50% 50%, rgba(13,9,4,.88) 0%, rgba(13,9,4,.55) 60%, rgba(13,9,4,.25) 100%)"></div>
      <div style="position:absolute;left:{(w-safe_w)/2}px;top:{(h-safe_h)/2}px;width:{safe_w}px;height:{safe_h}px;
        display:flex;align-items:center;justify-content:center;gap:{safe_h*0.18}px">
        {lockup(safe_h/520)}
        <div style="width:3px;height:{safe_h*0.62}px;background:{GOLD};opacity:.8"></div>
        <div style="display:flex;flex-direction:column;align-items:center;gap:{safe_h*0.03}px">
          <div class=rtl style="font-family:Amiri;font-weight:700;font-size:{safe_h*0.17}px;color:{CREAM}">{NAME['tag_ar']}</div>
          <div class=rtl style="font-family:Amiri;font-weight:400;font-size:{safe_h*0.085}px;color:{GOLD}">وثائقيات عن التاريخ الإسلامي والعلماء وحكايات الخير</div>
          <div style="font-family:Amiri;font-weight:400;font-size:{safe_h*0.075}px;color:{CREAM};opacity:.85;letter-spacing:2px">{NAME['tag_en']} · Islamic history documentaries</div>
        </div></div></div>"""


def thumb(t, w=1280, h=720):
    """Video thumbnail: the film's place image, a dark wash on the text side, the name in gold calligraphy, a short hook."""
    hook2 = f'<div class=rtl style="font-family:Amiri;font-weight:700;font-size:64px;color:{GOLD2};line-height:1.2">{t["hook2"]}</div>' if t["hook2"] else ""
    return f"""<div style="width:{w}px;height:{h}px;position:relative;overflow:hidden;background:{DARK}">
      <div style="position:absolute;inset:0;background:url({A}/{t['bg']}) {t['pos']}/cover;filter:contrast(1.12) saturate(1.1) brightness(.95)"></div>
      <div style="position:absolute;inset:0;background:linear-gradient(to left, rgba(13,9,4,.92) 0%, rgba(13,9,4,.8) 34%, rgba(13,9,4,.15) 62%, rgba(13,9,4,0) 100%)"></div>
      <div style="position:absolute;inset:0;box-shadow:inset 0 0 160px rgba(0,0,0,.7)"></div>
      <div class=rtl style="position:absolute;right:60px;top:0;bottom:0;width:640px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;gap:6px">
        <div style="font-family:Ruqaa;font-weight:700;font-size:{120 if len(t['name']) > 10 else 140}px;line-height:1.35;color:{GOLD2};text-shadow:0 6px 26px #000, 0 0 3px #000">{t['name']}</div>
        <div style="width:300px;height:5px;background:{GOLD};margin:4px 0 14px"></div>
        <div style="font-family:Amiri;font-weight:700;font-size:62px;line-height:1.25;color:#fff;text-shadow:0 4px 18px #000">{t['hook']}</div>
        {hook2}
      </div>
      <div style="position:absolute;left:34px;top:30px;opacity:.92">{watermark(84)}</div>
    </div>"""


import sys
if __name__ == "__main__" and sys.argv[1:] == ["profile"]:
    shot("profile_800", profile(NAME, 800), 800, 800, False)
    shot("profile_circle_preview", f'<div style="width:800px;height:800px;background:#fff;display:flex;align-items:center;justify-content:center"><div style="width:700px;height:700px;border-radius:50%;overflow:hidden;transform:scale(1)"><div style="transform:scale(.875);transform-origin:0 0">{profile(NAME, 800)}</div></div></div>', 800, 800, False)
    sys.exit()
if __name__ == "__main__" and not sys.argv[1:]:
    # 1) three logo options side by side (circle preview = how the platforms crop the profile picture)
    opts = "".join(f"""<div style="display:flex;flex-direction:column;align-items:center;gap:22px">
        <div style="width:520px;height:520px;border-radius:50%;overflow:hidden">{profile(n, 520)}</div>
        <div style="font-family:Amiri;font-weight:700;font-size:40px;color:{CREAM}">{n['ar']} · {n['en'].title()}</div></div>""" for n in NAMES)
    shot("logo_options", f'<div style="width:1860px;height:700px;background:#1b1714;display:flex;align-items:center;justify-content:space-evenly">{opts}</div>', 1860, 700, False)
    # 2) the chosen name
    shot("profile_800", profile(NAME, 800), 800, 800, False)
    shot("logo_full_transparent", f'<div style="width:1400px;height:520px;display:flex;align-items:center;justify-content:center">{lockup(1.0)}</div>', 1400, 520)
    shot("watermark", watermark(150), 520, 150)
    shot("youtube_banner_2560x1440", banner(2560, 1440, 1546, 423), 2560, 1440, False)
    shot("facebook_cover_1640x624", banner(1640, 624, 1300, 400), 1640, 624, False)
    for t in THUMBS:
        shot(f"thumb_{t['id']}", thumb(t), 1280, 720, False)


# ---------- v2: Higgsfield logo + Higgsfield backgrounds ----------
HEAD = "مكتبتك إلى عبق التاريخ"
SUB = "تاريخٌ حقيقي من مصادره · سِيَر من صنعوا الحضارة"
EN = "TRUE HISTORY · TOLD FROM THE SOURCES"


def banner2(w, h, safe_w, safe_h, bg, pos="center"):
    """Background art fills the frame; logo and words sit in the safe band every device shows."""
    k = safe_h / 423
    return f"""<div style="width:{w}px;height:{h}px;position:relative;overflow:hidden;background:{DARK}">
      <div style="position:absolute;inset:0;background:url({A}/{bg}) {pos}/cover;filter:saturate(1.05)"></div>
      <div style="position:absolute;left:0;right:0;top:{(h-safe_h)/2 - safe_h*0.35}px;height:{safe_h*1.7}px;
        background:linear-gradient(to bottom, rgba(13,9,4,0) 0%, rgba(13,9,4,.72) 22%, rgba(13,9,4,.78) 78%, rgba(13,9,4,0) 100%)"></div>
      <div style="position:absolute;left:{(w-safe_w)/2}px;top:{(h-safe_h)/2}px;width:{safe_w}px;height:{safe_h}px;
        display:flex;align-items:center;justify-content:center;gap:{60*k}px;direction:ltr">
        <img src="{A}/logo_round.png" style="width:{360*k}px;height:{360*k}px;filter:drop-shadow(0 10px 30px rgba(0,0,0,.7))">
        <div class=rtl style="display:flex;flex-direction:column;align-items:center;text-align:center;gap:{6*k}px">
          <div style="font-family:Ruqaa;font-weight:700;font-size:{112*k}px;line-height:1.35;color:{GOLD2};text-shadow:0 5px 26px #000">{HEAD}</div>
          <div style="width:{420*k}px;height:{3*k}px;background:{GOLD};margin:{4*k}px 0 {10*k}px"></div>
          <div style="font-family:Amiri;font-weight:700;font-size:{48*k}px;color:{CREAM};text-shadow:0 3px 14px #000">{SUB}</div>
          <div style="font-family:Amiri;font-weight:700;font-size:{30*k}px;letter-spacing:{6*k}px;color:{GOLD};margin-top:{8*k}px">{EN}</div>
        </div></div></div>"""


if __name__ == "__main__" and sys.argv[1:] == ["banners"]:
    for bg, tag in (("banner_library.jpg", "library"), ("banner_desk.jpg", "desk"), ("banner_city.jpg", "city")):
        shot(f"youtube_banner_{tag}", banner2(2560, 1440, 1546, 423, bg), 2560, 1440, False)
        shot(f"facebook_cover_{tag}", banner2(1640, 624, 1500, 420, bg), 1640, 624, False)
