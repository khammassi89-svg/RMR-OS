"""Publishing package from artifacts/pub_cfg.json: youtube_description.txt and publish/publish.json.
Usage (in the project folder, after build.py): python gen_pub.py
Needs artifacts/chapters.json ([[seconds, title], ...]), written here from script.json and hf/index.html."""
import json, os, re

C = json.load(open("artifacts/pub_cfg.json")); slug = C["slug"]
S = json.load(open("artifacts/script.json"))
html = open("hf/index.html").read()
start = {}
for tag in re.findall(r"<audio[^>]*assets/audio/[^>]*>", html):
    start[re.search(r"assets/audio/(\w+)\.wav", tag)[1]] = float(re.search(r'data-start="([\d.]+)"', tag)[1])
rows = lambda f: [l.rstrip("\n").split("\t") for l in open(f"artifacts/{f}").readlines()[1:] if l.strip()] if os.path.exists(f"artifacts/{f}") else []
ts = lambda x: f"{int(x) // 60}:{int(x) % 60:02d}"
ch = [f"0:00 {C['intro']}"]
quran = []
for s in S:
    if s.get("kind") == "quran":
        q = json.load(open(s["quran"])); quran.append(q); ch.append(f"{ts(start[s['id']])} تلاوة: {q['reference']}")
    elif s["title"]:
        ch.append(f"{ts(max(0, start[s['id']] - 1.1))} {s['title']}")
if not S[-1]["title"]: ch.append(f"{ts(start[S[-1]['id']] - .7)} الخاتمة")
D = [C["hook"], "", "الفصول:", *ch, "", "المراجع:", *[f"- {r}" for r in C["refs"]], ""]
for q in quran:
    D += [f"التلاوة: تلاوة الشيخ {q['reciter_ar']} (CC BY) ({q['reference']})", f"- القناة الرسمية للشيخ: {q['channel_url']}",
          f"- مصدر التلاوة (CC BY): {q['source_audio']}", *([f"- مصدر البسملة (CC BY): {C['basmala_url']}"] if C.get("basmala_url") else []), ""]
D += ["لقطات الفيديو الحقيقية (Pixabay Content License):", *[f"- {r[2]} — {r[4]}" for r in rows("pixabay.tsv")], ""]
if rows("freepik.tsv"): D += ["لقطات من Freepik:", *[f"- {r[1]} — {r[3]}" for r in rows("freepik.tsv")], ""]
if rows("pixabay_photos.tsv"): D += ["صور فوتوغرافية (Pixabay Content License):", "، ".join(f"{r[1]} #{r[0]}" for r in rows("pixabay_photos.tsv")), ""]
D += [("صور أخرى للأماكن والأشياء" if rows("pixabay_photos.tsv") else "صور الأماكن والأشياء") + ": مولَّدة بالذكاء الاصطناعي.", "الخرائط: Esri, Maxar, Earthstar Geographics (بمعالجةٍ لونية، وبحر آرال كما كان قديمًا).",
      "يحتوي الفيلم على صوت وصور مولَّدة بالذكاء الاصطناعي. لا يظهر فيه تصوير لأي نبي أو صحابي أو صحابية. الفيلم بلا موسيقى؛ الخلفية أصوات طبيعية فقط.",
      "", "سِيَر | Siyar — مكتبتك إلى عبق التاريخ", C["tags_line"]]
desc = "\n".join(D)
if len(desc.encode()) > 4990: desc = desc.replace("https://pixabay.com", "pixabay.com")   # YouTube's limit is 5000 bytes, not characters
if len(desc.encode()) > 4990: desc = re.sub(r"^- (\S.*?) — (pixabay\.com)", r"\1 \2", desc, flags=re.M)   # many clips: shorter lines, same links
assert len(desc.encode()) < 5000, len(desc.encode())
assert len(C["title"]) + 20 < 100 and len(",".join(C["tags"])) < 480 and len(C["tiktok"]) <= 150, "title, tags or caption too long"
open("artifacts/youtube_description.txt", "w").write(desc)
rec = "\n\n" + "\n".join(f"التلاوة: الشيخ {q['reciter_ar']} (CC BY)، القناة الرسمية: {q['channel_url']}" for q in quran) if quran else ""
short = "\n".join([C["short_hook"], "", C["short_kw"], "صوت وصور أماكن مولَّدة بالذكاء الاصطناعي، بلا موسيقى.", "", C["short_tags"]])
pub = {
    "youtube_video": {"title": f"{C['title']} | فيلم وثائقي كامل", "description": desc, "tags": C["tags"], "category": "27", "language": "ar",
                      "made_for_kids": False, "synthetic_media": True, "srt": f"artifacts/{slug}.ar.srt", "file": f"renders/{slug}.mp4"},
    "youtube_short": {"title": f"{C['short_title']} #Shorts", "description": short, "file": f"renders/{slug}-short.mp4", "related_video": "youtube_video"},
    "tiktok": {"caption": C["tiktok"], "file": f"renders/{slug}_tiktok.mp4"},
    "facebook": {"title": f"{C['title']} | فيلم وثائقي", "file": f"renders/{slug}.mp4",
                 "description": f"{C['hook']}\n\n{C['fb_body']}{rec}\n\nالصوت وصور الأماكن مولَّدة بالذكاء الاصطناعي، بلا موسيقى.\nسِيَر | Siyar — مكتبتك إلى عبق التاريخ\n{C['short_tags']}"},
}
os.makedirs("artifacts/publish", exist_ok=True)
json.dump(pub, open("artifacts/publish/publish.json", "w"), ensure_ascii=False, indent=1)
print("description", len(desc), "chars;", len(ch), "chapters\n" + "\n".join(ch))
