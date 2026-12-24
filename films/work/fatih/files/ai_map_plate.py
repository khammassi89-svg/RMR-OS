#!/usr/bin/env python3
"""Check and install an AI-restyled map plate (Higgsfield nano_banana_2, 4K).

The real Esri plate (make_map.py / tactics plates / relief_plates.py) stays the geographic
truth: the AI image is a restyle of it, so every pin, route and label keeps its pixel position.
This script verifies that the AI image kept the geography, then installs it in place of the
original (the original is kept as <name>.esri.<ext>).

    python ai_map_plate.py ORIGINAL AI_IMAGE [--keep-4k]

Checks (both must pass, else exit 1 and nothing is replaced):
  - edge alignment: phase correlation of the two gradient maps, shift under 3 px at plate size;
  - shape agreement: water-mask IoU >= 0.90 when the plate has sea (>2% water), else
    gradient-map correlation >= 0.35.
With --keep-4k the full-resolution AI image is also saved as <name>_4k.png for deep zooms.
"""
import argparse, os, shutil, sys
import cv2, numpy as np


def water(im):
    b, g, r = [im[..., i].astype(int) for i in range(3)]
    return ((b > r + 10) & (b > g - 5)).astype(np.uint8)


def grad(im):
    g = cv2.GaussianBlur(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), (0, 0), 3).astype(np.float32)
    m = cv2.magnitude(cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1))
    return (m - m.mean()) / (m.std() + 1e-6)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("original"); p.add_argument("ai")
    p.add_argument("--keep-4k", action="store_true")
    o = p.parse_args()
    a = cv2.imread(o.original); b = cv2.imread(o.ai)
    if a is None or b is None:
        sys.exit("cannot read an image")
    h, w = a.shape[:2]
    if abs(b.shape[1] / b.shape[0] - w / h) > 0.03:
        sys.exit(f"aspect mismatch: {b.shape[1]}x{b.shape[0]} vs {w}x{h}")
    b2 = cv2.resize(b, (w, h), interpolation=cv2.INTER_AREA)
    ga, gb = grad(a), grad(b2)
    (dx, dy), _ = cv2.phaseCorrelate(ga, gb)
    shift = (dx * dx + dy * dy) ** 0.5
    corr = float((ga * gb).mean())
    wa, wb = water(a), water(b2)
    sea = wa.mean() > 0.02
    iou = float((wa & wb).sum() / max(1, (wa | wb).sum())) if sea else None
    ok = shift < 3 and (iou >= 0.90 if sea else corr >= 0.35)
    print(f"shift={shift:.2f}px  grad_corr={corr:.2f}  water_iou={iou}  -> {'PASS' if ok else 'FAIL'}")
    if not ok:
        sys.exit(1)
    root, ext = os.path.splitext(o.original)
    if not os.path.exists(root + ".esri" + ext):
        shutil.copy2(o.original, root + ".esri" + ext)
    q = [cv2.IMWRITE_JPEG_QUALITY, 95] if ext.lower() in (".jpg", ".jpeg") else []
    cv2.imwrite(o.original, b2, q)
    if o.keep_4k:
        cv2.imwrite(root + "_4k.png", b)
    # diagnostic sheet: original | AI with the original coastline in red
    ov = b2.copy()
    edge = cv2.dilate(wa * 255, None) - wa * 255
    ov[edge > 0] = (0, 0, 255)
    cv2.imwrite(root + ".check.jpg", cv2.resize(np.hstack([a, ov]), (1920, int(1920 * h / (2 * w)))))
    print("installed", o.original, "(original kept as", root + ".esri" + ext + ")")


if __name__ == "__main__":
    main()
