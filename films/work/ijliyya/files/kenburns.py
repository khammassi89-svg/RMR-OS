"""Still -> Ken Burns clip, about 10x faster than ffmpeg zoompan and with no jitter (sub-pixel warp).
Usage: python kenburns.py in.png out.mp4 in|out|left|right [seconds=10]   (needs opencv: use OpenMontage/.venv)"""
import subprocess, sys
import cv2, numpy as np
src, out, d = sys.argv[1:4]; N = int(float(sys.argv[4] if len(sys.argv) > 4 else 10) * 30)
T = float(sys.argv[5]) if len(sys.argv) > 5 else 99
im = cv2.imread(src); assert im is not None, src
GR="eq=saturation=0.92:contrast=1.03,colorbalance=rs=0.04:gs=0.01:bs=-0.04:rm=0.03:bm=-0.03,vignette=PI/5"
r = subprocess.run(["ffmpeg","-v","error","-i",src,"-vf",GR,"-f","image2pipe","-c:v","png","-"],capture_output=True).stdout
im = cv2.imdecode(np.frombuffer(r, np.uint8), 1)
h, w = im.shape[:2]; k = max(1920 / w, 1080 / h)          # cover the frame, then zoom 1.00-1.12 on top
p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1920x1080", "-r", "30", "-i", "-", 
                      "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
for i in range(min(N, int(T * 30))):
    e = i / N
    z = k * {"in": 1 + .12 * e, "out": 1.12 - .12 * e}.get(d, 1.12)
    x = (w - 1920 / z) * {"left": 1 - e, "right": e}.get(d, .5); y = (h - 1080 / z) / 2
    M = np.float32([[z, 0, -x * z], [0, z, -y * z]])
    p.stdin.write(cv2.warpAffine(im, M, (1920, 1080), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).tobytes())
p.stdin.close(); assert p.wait() == 0
