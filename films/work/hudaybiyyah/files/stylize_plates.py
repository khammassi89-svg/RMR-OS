"""Soften tactical satellite plates into a muted map look so modern roads and city grids do not read.
Run after tactics.plates() (and after build_vertical for the _v plates). Originals kept as *_raw.jpg."""
import glob, os, shutil, sys
from PIL import Image, ImageFilter, ImageEnhance
ROOT = os.path.dirname(os.path.abspath(__file__))
SKIP = {"route","envoys","treaty","sahil"}    # built from shaded relief by relief_plates.py
for f in glob.glob(os.path.join(ROOT, "hf/assets/map/tac_*.jpg")):
    if f.endswith("_raw.jpg") or ".esri." in f or ".check." in f:
        continue
    if os.path.exists(f[:-4] + ".esri.jpg"):   # AI-restyled plate (ai_map_plate.py): already clean, keep it sharp
        continue
    name = os.path.basename(f)[4:-4].replace("_v", "")
    if name in SKIP:
        continue
    raw = f[:-4] + "_raw.jpg"
    if not os.path.exists(raw):
        shutil.copy(f, raw)
    im = Image.open(raw).convert("RGB")
    if name in SKIP:
        continue
    im = im.filter(ImageFilter.GaussianBlur(1.4)); sat = 0.6
    im = ImageEnhance.Color(im).enhance(sat)
    warm = Image.new("RGB", im.size, (196, 160, 110))
    im = Image.blend(im, warm, 0.18)
    im.save(f, quality=92)
    print("styled", os.path.basename(f))
