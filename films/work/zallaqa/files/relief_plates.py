"""Usage: python relief_plates.py <scene> [<scene> ...]
For tactical scenes over modern cities (Uhud, Yamama, al-Quds): build the plate from Esri World Shaded Relief
(terrain only, no roads or buildings), tinted to sand, with only the colour of a heavily blurred satellite plate.
Same centre and extent as the satellite plate, so tactics' pixel mapping stays valid."""
import math, os, sys
from PIL import Image, ImageFilter, ImageOps
ROOT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ROOT)
import make_map, tactics
make_map.URL = "https://server.arcgisonline.com/ArcGIS/rest/services/World_Shaded_Relief/MapServer/tile/{z}/{y}/{x}"
make_map.CACHE = os.path.join(ROOT, "raw/tiles_relief"); os.makedirs(make_map.CACHE, exist_ok=True)
ZMAX = 13
for name in (sys.argv[1:] or ["uhud", "yamama"]):
    sc = tactics.SCENES[name]
    for v, (W, H) in {"": (1920, 1080), "_v": (1080, 1920)}.items():
        zf = sc.get("vzoom", sc["zoom"] - 0.3) if v else sc["zoom"]
        zm = min(ZMAX, math.ceil(zf) + 1)
        k = 2 ** (zf - zm)
        tmp = os.path.join(ROOT, f"raw/relief_{name}{v}.png")
        make_map.plate(*(sc.get("vcenter", sc["center"]) if v else sc["center"]), zm, round(W / k), round(H / k), out=tmp)
        rel = Image.open(tmp).convert("L").resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.2))
        rel = ImageOps.autocontrast(rel, cutoff=1)
        col = ImageOps.colorize(rel, black=(92, 70, 44), white=(232, 206, 160), mid=(176, 142, 96))
        sat_f = os.path.join(ROOT, f"hf/assets/map/tac_{name}{v}_raw.jpg")
        if os.path.exists(sat_f):
            sat = Image.open(sat_f).convert("RGB").resize((W, H)).filter(ImageFilter.MedianFilter(15)).filter(ImageFilter.GaussianBlur(14))
            col = Image.blend(col, sat, 0.22)
        out = os.path.join(ROOT, f"hf/assets/map/tac_{name}{v}.jpg")
        col.save(out, quality=92); print("relief", os.path.basename(out))
