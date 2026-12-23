import math, subprocess, os
from PIL import Image
from make_map import plate
ROOT = os.path.dirname(os.path.abspath(__file__))
C = (-4.9, 37.75); Z0, Z1 = 2.95, 7.25
levels = [2.95, 3.0, 4.0, 5.0, 6.0, 7.0, 7.25]
plates = {}
for z in levels:
    p = os.path.join(ROOT, f"raw/dive2_{z}.jpg")
    if not os.path.exists(p):
        plate(C[0], C[1], z + 1, W=3840, H=2160, out=p)  # 2x density: same framing as a 1920 view at z
    plates[z] = Image.open(p).convert("RGB")
N = 240
ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080", "-r", "30", "-i", "-",
                       "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", os.path.join(ROOT, "hf/assets/map/dive.mp4")], stdin=subprocess.PIPE)
for i in range(N):
    t = i / (N - 1); e = t * t * (3 - 2 * t)
    z = Z0 + (Z1 - Z0) * e
    src = max(l for l in levels if l <= z + 1e-9)
    s = 2 ** (z - src)                      # magnification of the 3840 plate
    w, h = 3840 / s, 2160 / s
    im = plates[src].crop((round((3840 - w) / 2), round((2160 - h) / 2), round((3840 + w) / 2), round((2160 + h) / 2))).resize((1920, 1080), Image.LANCZOS)
    ff.stdin.write(im.tobytes())
ff.stdin.close(); ff.wait()
# hold last frame equal to region plate framing
