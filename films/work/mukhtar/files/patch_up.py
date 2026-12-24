"""Re-render only some seconds of a finished cut and lay them over the old render (audio kept as it is).
Use when shots were swapped but no timing changed. Start detached (setsid -f): a render dies with its parent.
Usage: python patch_render.py <hf|hf-v> renders/film.mp4 renders/film_new.mp4 0-3.6 23.6-31 ...
A patch file left from an earlier run is reused: delete renders/patch_* after changing a clip again.
Ranges must cover the crossfades (0.5 s) around the changed shots."""
import os, subprocess, sys
comp, old, new, rng = sys.argv[1], *map(os.path.abspath, sys.argv[2:4]), [tuple(map(float, r.split("-"))) for r in sys.argv[4:]]
FPS = 30
env = dict(os.environ, CHROME="/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell")
parts = []
for a, b in rng:
    a, b = round(a * FPS) / FPS, round(b * FPS) / FPS
    p = os.path.abspath(f"renders/patch_{comp}_{a:.3f}-{b:.3f}.mp4"); parts.append((p, a, b))
    if not os.path.exists(p):
        subprocess.run(["npx", "--yes", "hyperframes@0.10.36", "render", "-q", "delivery", "--start", f"{a:.6f}", "--end", f"{b:.6f}", "-o", p],
                       cwd=comp, env=env, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("rendered", a, b, flush=True)
cmd = ["ffmpeg", "-y", "-v", "error", "-i", old]
for p, *_ in parts: cmd += ["-i", p]
fc, last = [], "0:v"
for i, (p, a, b) in enumerate(parts, 1):
    fc.append(f"[{i}:v]setpts=PTS-STARTPTS+{a:.6f}/TB[p{i}]")
    fc.append(f"[{last}][p{i}]overlay=eof_action=pass:enable='between(t,{a - .004:.4f},{b - .02:.4f})'[o{i}]"); last = f"o{i}"
subprocess.run(cmd + ["-filter_complex", ";".join(fc), "-map", f"[{last}]", "-map", "0:a", "-c:v", "libx264", "-b:v", "7500k", "-maxrate", "11000k", "-bufsize", "16000k", "-preset", "veryfast",
                      "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                      "-c:a", "copy", "-movflags", "+faststart", new], check=True)
print("DONE", new, flush=True)
