"""YouTube Shorts teaser cut from the finished 9:16 render.
Usage: python make_short.py short.json
short.json: {"src": "...tiktok.mp4", "out": "...short.mp4", "fonts": "hf-v/assets/fonts",
             "segments": [[t0, t1], ...], "hook": ["line1", "line2"], "hook_len": 3.5,
             "title": "...", "subtitle": "...", "cta": ["...", "..."], "end_len": 5}
Segments are cut on whole sentences (word_times), joined with 0.2 s audio fades;
the hook is drawn over the first seconds and the end card is the last frame, blurred, with the call to action."""
import json, os, subprocess, sys, tempfile
CHROME = os.environ.get("CHROME", "/opt/pw-browsers/chromium-1243/chrome-linux64/chrome")

C = json.load(open(sys.argv[1]))
ROOT = os.path.dirname(os.path.abspath(sys.argv[1]))
fonts = os.path.abspath(os.path.join(ROOT, C["fonts"]))
tmp = tempfile.mkdtemp(prefix="short_")
W, H = 1080, 1920
CSS = f"""@font-face{{font-family:Amiri;src:url(file://{fonts}/Amiri-Bold.ttf)}}
@font-face{{font-family:Ruqaa;src:url(file://{fonts}/ArefRuqaa-Bold.ttf)}}
html,body{{margin:0;width:{W}px;height:{H}px;background:transparent;direction:rtl}}
.c{{position:absolute;left:60px;right:60px;text-align:center;color:#f4e6c8;font-family:Amiri}}"""


def png(html, name):
    p = os.path.join(tmp, name + ".html"); open(p, "w").write(f"<html><head><style>{CSS}</style></head><body>{html}</body></html>")
    out = os.path.join(tmp, name + ".png")
    subprocess.run([CHROME, "--headless", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files",
                    "--default-background-color=00000000", f"--window-size={W},{H}", "--virtual-time-budget=1500",
                    f"--screenshot={out}", "file://" + p], check=True, capture_output=True)
    return out


hook = png(f"""<div class=c style="top:{C.get("hook_top", 250)}px;font-size:74px;line-height:1.45;text-shadow:0 4px 24px #000,0 0 6px #000">
<span style="background:rgba(13,9,4,.5);border-radius:18px;padding:4px 26px;box-decoration-break:clone;-webkit-box-decoration-break:clone">{'<br>'.join(C['hook'])}</span></div>""", "hook")
end = png(f"""<div class=c style="top:620px;font-family:Ruqaa;font-size:120px;color:#e9c77a;text-shadow:0 4px 30px #000">{C['title']}</div>
<div class=c style="top:800px;font-size:58px;opacity:.9">{C['subtitle']}</div>
<div class=c style="top:940px;height:2px;left:390px;right:390px;background:#e9c77a"></div>
<div class=c style="top:1000px;font-size:66px;line-height:1.6;text-shadow:0 3px 18px #000">{'<br>'.join(C['cta'])}</div>""", "end")

# 1) cut the segments
parts = []
for i, (a, b) in enumerate(C["segments"]):
    o = os.path.join(tmp, f"seg{i}.mp4"); d = b - a
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-i", C["src"], "-t", str(d),
                    "-af", f"afade=in:d=0.2,afade=out:st={d-0.08}:d=0.08", "-c:v", "libx264", "-crf", "16", "-preset", "medium",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", o], check=True)
    parts.append(o)
# 2) end card: an animated subscribe card (end_video, rendered from hf-end/) with tap clicks and quiet ambience,
#    or else the last frame blurred with the static call to action
# the end card takes its sound from the credits (ambience only); from the last segment on, narration would run under the card
a_end = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", C["src"]], capture_output=True, text=True).stdout) - 13; endv = os.path.join(tmp, "end.mp4")
if C.get("end_video"):
    ev = os.path.join(ROOT, C["end_video"])
    el = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", ev],
                              capture_output=True, text=True).stdout)
    taps = C.get("taps", [])
    click = "anoisesrc=d=0.06:c=white:a=0.5,highpass=f=1800,lowpass=f=6000,afade=out:d=0.06"
    fc = f"[1:a]volume=0.5,afade=in:d=0.3,afade=out:st={el-1.5}:d=1.5[amb]"
    mix = "[amb]"
    for i, t in enumerate(taps):
        fc += f";{click},adelay={int(t*1000)}|{int(t*1000)},volume=0.9[c{i}]"; mix += f"[c{i}]"
    fc += f";{mix}amix=inputs={len(taps)+1}:normalize=0:duration=first,aformat=channel_layouts=stereo[a]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", ev, "-ss", str(a_end), "-t", str(el), "-i", C["src"],
                    "-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-crf", "16",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", str(el), endv], check=True)
else:
    last = os.path.join(tmp, "last.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-sseof", "-0.1", "-i", parts[-1], "-frames:v", "1", last], check=True)
    el = C.get("end_len", 5)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", str(el), "-i", last, "-loop", "1", "-t", str(el), "-i", end,
                    "-ss", str(a_end), "-t", str(el), "-i", C["src"],
                    "-filter_complex", f"[0]gblur=sigma=28,eq=brightness=-0.22,format=yuv420p[bg];[bg][1]overlay,fade=in:d=0.4,format=yuv420p[v];"
                                       f"[2:a]volume=0.6,afade=in:d=0.3,afade=out:st={el-1.5}:d=1.5[a]",
                    "-map", "[v]", "-map", "[a]", "-r", "30", "-c:v", "libx264", "-crf", "16", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", endv], check=True)
parts.append(endv)
# 3) join, hook on top for the first seconds, loudness to -14 LUFS
lst = os.path.join(tmp, "list.txt"); open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
hl = C.get("hook_len", 3.5)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", hook,
                "-filter_complex", f"[0:v]fps=30,setpts=PTS-STARTPTS[b];[b][1]overlay=enable='lt(t,{hl})':format=auto,"
                                   f"fade=in:d=0.3,format=yuv420p[v];[0:a]loudnorm=I=-14:TP=-1.5:LRA=11[a]",
                "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "18", "-preset", "slow", "-profile:v", "high",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", C["out"]], check=True)
print("short:", C["out"])
