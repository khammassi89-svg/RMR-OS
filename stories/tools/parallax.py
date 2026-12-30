"""Moves still paintings with depth, drifting dust, haze and flickering light.

python3 parallax.py shots.json outdir     writes one silent 1080p clip per shot

shots.json is a list. Points are fractions of the 16:9 picture, 0 to 1.
  name, image, seconds
  crop [x, y, w]       optional 16:9 part of the picture to use as the whole frame
  center [x, y]        point the camera moves towards
  zoom [start, end]    extra scale of the nearest layer, e.g. [0.05, 0.3]
  pan [start, end]     sideways camera move in pixels at the nearest layer
  depth                "radial" (corridor), "ground" (needs horizon) or "flat"
  horizon              for "ground"
  layers               [{"poly": [[x, y], ...], "depth": 0..1}] near = 1
  light                {"poly": [...], "bgr": [b, g, r], "haze": 0..60, "flicker": 0..0.2}
  dust                 number of particles
"""
import json
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np

W, H, FPS = 1920, 1080, 24
IW, IH = 2400, 1350


def remap(img, x, y):
    return cv2.remap(img, np.asarray(x, np.float32), np.asarray(y, np.float32), cv2.INTER_LINEAR,
                     borderMode=cv2.BORDER_REFLECT)


def load(path, crop=None):
    img = cv2.imread(str(path))
    if img is None:
        raise SystemExit(f"cannot read {path}")
    h, w = img.shape[:2]
    if w * 9 > h * 16:
        cw = h * 16 // 9
        img = img[:, (w - cw) // 2:(w - cw) // 2 + cw]
    else:
        ch = w * 9 // 16
        img = img[(h - ch) // 2:(h - ch) // 2 + ch]
    if crop:
        h, w = img.shape[:2]
        x, y, k = crop
        if x + k > 1.0001 or y + k > 1.0001:
            raise SystemExit(f"crop {crop} leaves the picture")
        img = img[int(y * h):int((y + k) * h), int(x * w):int((x + k) * w)]
    big = img.shape[1] >= IW
    return cv2.resize(img, (IW, IH), interpolation=cv2.INTER_AREA if big else cv2.INTER_LANCZOS4)


def mask(poly, blur):
    m = np.zeros((IH, IW), np.float32)
    cv2.fillPoly(m, [(np.array(poly) * [IW, IH]).astype(np.int32)], 1.0)
    return cv2.GaussianBlur(m, (0, 0), blur)


def depth_map(shot):
    yy, xx = np.mgrid[0:IH, 0:IW].astype(np.float32)
    cx, cy = shot.get("center", [0.5, 0.5])
    kind = shot.get("depth", "flat")
    if kind == "radial":
        d = np.clip(np.hypot(xx / IW - cx, (yy / IH - cy) * 0.45) / 0.62, 0, 1) ** 0.8
    elif kind == "ground":
        hor = shot["horizon"]
        d = 0.12 + 0.88 * np.clip((yy / IH - hor) / (1 - hor), 0, 1)
    elif kind == "flat":
        d = np.full((IH, IW), 0.15, np.float32)
    else:
        raise SystemExit(f"unknown depth {kind!r}")
    for layer in shot.get("layers", []):
        m = mask(layer["poly"], 20)
        d = d * (1 - m) + layer["depth"] * m
    return cv2.GaussianBlur(d.astype(np.float32), (0, 0), 10)


def render(job):
    shot, base, out = job
    cv2.setNumThreads(1)
    rng = np.random.default_rng(shot.get("seed", 7))
    img, dep = load(Path(base) / shot["image"], shot.get("crop")), depth_map(shot)
    gy, gx = np.mgrid[0:H, 0:W].astype(np.float32)
    u, v = gx / W * IW, gy / H * IH
    vig = (1 - 0.28 * np.clip(((gx / W - .5) ** 2 + (gy / H - .5) ** 2) * 2, 0, 1))[..., None]
    boil = [[cv2.resize(rng.normal(size=(H // 14, W // 14)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
             for _ in range(2)] for _ in range(4)]
    light = shot.get("light")
    if light:
        lit, col = mask(light["poly"], 60), np.array(light.get("bgr", [140, 205, 255]), np.float32) / 255
        fog = sum(cv2.resize(rng.random((IH // c + 2, IW // c + 2)).astype(np.float32), (IW, IH),
                             interpolation=cv2.INTER_CUBIC) * k for c, k in ((260, .5), (120, .3), (50, .2)))
        fog = np.clip((fog - 0.42) * 3, 0, 1)
    n = int(shot.get("dust", 80))
    pos, vel = rng.uniform(0, 1, (n, 2)) * [W, H], np.c_[rng.uniform(-14, 14, n), rng.uniform(-26, -6, n)]
    rad, amp, ph = rng.uniform(1, 3.2, n), rng.uniform(.25, .9, n), rng.uniform(0, 6, n)
    (z0, z1), (p0, p1) = shot.get("zoom", [0.04, 0.15]), shot.get("pan", [0, 0])
    c = np.array(shot.get("center", [0.5, 0.5])) * [IW, IH]
    frames = round(shot["seconds"] * FPS)
    flick = np.interp(np.arange(frames), np.arange(0, frames + 3, 3), rng.normal(0, 1, len(np.arange(0, frames + 3, 3))))
    d = remap(dep, u, v)
    target = Path(out) / f"{shot['name']}.mp4"
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p",
                           str(target)], stdin=subprocess.PIPE)
    for i in range(frames):
        t, e = i / FPS, i / max(frames - 1, 1)
        e = e * e * (3 - 2 * e)
        twos = np.floor(t * 12) / 12  # painted effects move at 12 fps
        far = z0 * 0.6
        z = 1 + far + (z0 + (z1 - z0) * e - far) * d
        sx = c[0] + (u - c[0]) / z + (p0 + (p1 - p0) * e + 12 * np.sin(t * 1.1)) * d
        sy = c[1] + (v - c[1]) / z + (6 * np.sin(t * 1.6) + 2.2 * np.sin(t * 4.3)) * d
        b = boil[(i // 2) % 4]
        fr = remap(img, sx + b[0] * .75, sy + b[1] * .75).astype(np.float32)
        if light:
            m = remap(lit, sx, sy)
            fr *= (1 + m * light.get("flicker", 0.05) * (flick[i] + .5 * np.sin(t * 9)))[..., None]
            f = remap(fog, sx + twos * 55, sy + twos * 14)
            fr += (f * m * light.get("haze", 30))[..., None] * col
        lay = np.zeros((H, W), np.float32)
        q = (pos + vel * twos + np.c_[np.sin(twos * 1.3 + ph) * 8, np.cos(twos + ph) * 5]) % [W, H]
        for (x, y), r, a, f0 in zip(q, rad, amp, ph):
            cv2.circle(lay, (int(x * 8), int(y * 8)), int(r * 8), float(a * (.6 + .4 * np.sin(twos * 2 + f0))), -1,
                       cv2.LINE_AA, 3)
        fr += (cv2.GaussianBlur(lay, (0, 0), 1.1) * .7)[..., None] * np.array([120, 180, 235], np.float32)
        ff.stdin.write(np.clip(fr * vig, 0, 255).astype(np.uint8).tobytes())
    ff.stdin.close()
    if ff.wait():
        raise SystemExit(f"ffmpeg failed on {target}")
    return str(target)


if __name__ == "__main__":
    spec, outdir = Path(sys.argv[1]), Path(sys.argv[2])
    outdir.mkdir(parents=True, exist_ok=True)
    jobs = [(s, str(spec.parent), str(outdir)) for s in json.loads(spec.read_text(encoding="utf-8"))]
    with ProcessPoolExecutor(max_workers=4) as pool:
        for path in pool.map(render, jobs):
            print(path)
