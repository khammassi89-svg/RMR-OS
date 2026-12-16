"""Animated 'completing the square' for x^2 + 10x = 39 (al-Khwarizmi's own example). 14 s, 1920x1080, 30 fps."""
import subprocess, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
ROOT = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(ROOT, "hf/assets/fonts/Amiri-Bold.ttf")
f_big, f_mid, f_sm = ImageFont.truetype(F, 120), ImageFont.truetype(F, 64), ImageFont.truetype(F, 44)
bg = Image.open(os.path.join(ROOT, "assets/hf_images/mg_manuscript.png")).convert("RGB").resize((1920, 1080))
bg = ImageEnhance.Brightness(bg.filter(ImageFilter.GaussianBlur(18))).enhance(0.32)
VERT = os.environ.get("VERT") == "1"
U = 46 if VERT else 62
CX, CY = (960, 615) if VERT else (760, 560)
EX = 960 if VERT else 1480
EY = [100, 168, 236, 304] if VERT else [330, 470, 620, 780]
if VERT:
    f_big, f_mid, f_sm = ImageFont.truetype(F, 72), ImageFont.truetype(F, 50), ImageFont.truetype(F, 34)
GOLD, SAND, TEAL, INK = (226, 181, 92), (196, 150, 90), (86, 170, 168), (250, 242, 226)
AR = str.maketrans("0123456789.", "٠١٢٣٤٥٦٧٨٩٫")
def ar(s): return s.translate(AR)
def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def rect(d, x0, y0, x1, y1, fill, a, outline=INK):
    if a <= 0: return
    ov = Image.new("RGBA", (1920, 1080)); od = ImageDraw.Draw(ov)
    od.rectangle([x0, y0, x1, y1], fill=fill + (int(200 * a),), outline=outline + (int(255 * a),), width=3)
    d.alpha_composite(ov)
def text(d, xy, s, font, a, col=INK):
    if a <= 0: return
    ov = Image.new("RGBA", (1920, 1080)); od = ImageDraw.Draw(ov)
    od.text(xy, s, font=font, fill=col + (int(255 * a),), anchor="mm")
    d.alpha_composite(ov)
N = 14 * 30
ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080", "-r", "30", "-i", "-",
                       "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", os.path.join(ROOT, "hf/assets/video/ai_square_v.mp4" if VERT else "hf/assets/video/ai_square.mp4")], stdin=subprocess.PIPE)
x = 3 * U; h = 2.5 * U
for i in range(N):
    t = i / 30
    im = bg.convert("RGBA")
    a1 = ease((t - 0.3) / 0.8)                       # the square (mal)
    rect(im, CX - x / 2, CY - x / 2, CX + x / 2, CY + x / 2, GOLD, a1); text(im, (CX, CY), "؟", f_mid, a1 * (1 - ease((t - 11.8) / 0.4)))
    for k, (dx, dy) in enumerate([(0, -1), (1, 0), (0, 1), (-1, 0)]):   # four strips of 2.5 roots each
        a = ease((t - 1.6 - 0.35 * k) / 0.6)
        if dx == 0:
            y0 = CY - x / 2 - h if dy < 0 else CY + x / 2
            rect(im, CX - x / 2, y0, CX + x / 2, y0 + h, SAND, a); text(im, (CX, y0 + h / 2), ar("2.5"), f_sm, a)
        else:
            x0 = CX + x / 2 if dx > 0 else CX - x / 2 - h
            rect(im, x0, CY - x / 2, x0 + h, CY + x / 2, SAND, a); text(im, (x0 + h / 2, CY), ar("2.5"), f_sm, a)
    a = ease((t - 3.6) / 0.6); text(im, (EX, EY[0]), ar("39"), f_big, a, GOLD)
    for k, (sx, sy) in enumerate([(-1, -1), (1, -1), (1, 1), (-1, 1)]):  # four corner squares 2.5 x 2.5
        a = ease((t - 5.0 - 0.3 * k) / 0.5)
        x0 = CX + x / 2 if sx > 0 else CX - x / 2 - h; y0 = CY + x / 2 if sy > 0 else CY - x / 2 - h
        rect(im, x0, y0, x0 + h, y0 + h, TEAL, a); text(im, (x0 + h / 2, y0 + h / 2), ar("6.25"), f_sm, a)
    a = ease((t - 6.6) / 0.6); text(im, (EX, EY[1]), "+ " + ar("25"), f_big, a, TEAL)
    a = ease((t - 8.0) / 0.6); text(im, (EX, EY[2]), "= " + ar("64") + " = " + ar("8") + " × " + ar("8"), f_mid, a)
    a = ease((t - 9.4) / 0.6)
    if a > 0:
        ov = Image.new("RGBA", (1920, 1080)); od = ImageDraw.Draw(ov); S = 8 * U
        od.rectangle([CX - S / 2, CY - S / 2, CX + S / 2, CY + S / 2], outline=GOLD + (int(255 * a),), width=7)
        im.alpha_composite(ov); text(im, (CX, CY - S / 2 - 50), ar("8"), f_mid, a, GOLD)
    a = ease((t - 10.8) / 0.6); text(im, (EX, EY[3]), ar("8") + " − " + ar("5") + " = " + ar("3"), f_mid, a)
    a = ease((t - 11.8) / 0.7); text(im, (CX, CY), ar("3"), f_big, a, (255, 236, 190))
    if a > 0: rect(im, CX - x / 2, CY - x / 2, CX + x / 2, CY + x / 2, GOLD, 0.0)
    ff.stdin.write(im.convert("RGB").tobytes())
ff.stdin.close(); ff.wait()
