#!/usr/bin/env python3
"""Esri World Imagery plate (1920x1080) at fractional zoom + pixel coords of places.
Also writes a wide plate for the opening dive."""
import math, io, json, os, sys, urllib.request
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
URL = "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
CACHE = os.path.join(ROOT, "raw/tiles"); os.makedirs(CACHE, exist_ok=True)

def world_px(lon, lat, z):
    n = 256 * 2 ** z
    x = (lon + 180) / 360 * n
    s = math.sin(math.radians(lat))
    y = (0.5 - math.log((1 + s) / (1 - s)) / (4 * math.pi)) * n
    return x, y

def tile(z, x, y):
    x %= 2 ** z
    p = os.path.join(CACHE, f"{z}_{x}_{y}.jpg")
    if not os.path.exists(p):
        req = urllib.request.Request(URL.format(z=z, x=x, y=y), headers={"User-Agent": "doc-map/1.0"})
        open(p, "wb").write(urllib.request.urlopen(req, timeout=30).read())
    return Image.open(p).convert("RGB")

def plate(clon, clat, zf, W=1920, H=1080, out=None):
    zt = math.ceil(zf)                 # fetch at the next integer zoom, then downscale
    k = 2 ** (zf - zt)
    cx, cy = world_px(clon, clat, zt)
    w, h = W / k, H / k
    x0, y0 = cx - w / 2, cy - h / 2
    tx0, ty0, tx1, ty1 = int(x0 // 256), int(y0 // 256), int((x0 + w) // 256), int((y0 + h) // 256)
    canvas = Image.new("RGB", ((tx1 - tx0 + 1) * 256, (ty1 - ty0 + 1) * 256))
    for tx in range(tx0, tx1 + 1):
        for ty in range(ty0, ty1 + 1):
            canvas.paste(tile(zt, tx, ty), ((tx - tx0) * 256, (ty - ty0) * 256))
    ox, oy = x0 - tx0 * 256, y0 - ty0 * 256
    img = canvas.crop((round(ox), round(oy), round(ox + w), round(oy + h))).resize((W, H), Image.LANCZOS)
    if out:
        img.save(out, quality=92)
    def px(lon, lat):
        x, y = world_px(lon, lat, zt)
        return [round((x - x0) * k, 1), round((y - y0) * k, 1)]
    return px

PLACES = {  # lon, lat
    "gharnata": (-3.59, 37.18), "qurtuba": (-4.78, 37.88), "ishbiliya": (-5.98, 37.39), "balansiya": (-0.38, 39.47), "malaqa": (-4.42, 36.72), "mariyya": (-2.46, 36.84),
    "wadiash": (-3.14, 37.30), "lushana": (-4.49, 37.41), "basta": (-2.77, 37.49), "malila": (-2.94, 35.29), "fas": (-4.98, 34.05), "tilimsan": (-1.31, 34.88),
}
if __name__ == "__main__":
    C = (-2.9, 36.7, 7.0)
    px = plate(*C, out=os.path.join(ROOT, "hf/assets/map/region.jpg"))
    pts = {k: px(*v) for k, v in PLACES.items()}
    json.dump(pts, open(os.path.join(ROOT, "artifacts/map_points.json"), "w"), indent=0)
    print(json.dumps(pts))
    # wide plates for the dive (same centre)
    for z in ():
        plate(C[0], C[1], z, out=os.path.join(ROOT, f"raw/wide_{z}.jpg"))
    # square tactical bases (1920x1920): the 16:9 and the 9:16 crops both come from one AI plate
    for n, lo, la, z in (("hama", -3.85, 37.12, 10.2), ("malaqa", -4.38, 36.72, 10.6), ("lushana", -4.30, 37.35, 10.2), ("hisar", -3.56, 37.10, 10.6)):
        plate(lo, la, z, 1920, 1920, out=os.path.join(ROOT, f"raw/sq_{n}.jpg"))
