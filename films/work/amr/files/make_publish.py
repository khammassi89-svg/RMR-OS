#!/usr/bin/env python3
"""Write artifacts/youtube_description.txt and artifacts/publish/publish.json for the Amr ibn al-As film."""
import json, os, re
ROOT = os.path.dirname(os.path.abspath(__file__))
A = lambda *p: os.path.join(ROOT, "artifacts", *p)
S = json.load(open(A("script.json")))
# chapter starts from the build log windows (seconds)
log = open("/tmp/claude-0/build.log").read()
starts = {m.group(1): float(m.group(2)) for m in re.finditer(r"^(s\d+q?|TITLE) ([\d.]+) ", log, re.M)}
def mmss(t): return f"{int(t // 60)}:{int(t % 60):02d}"
ch = ["0:00 المقدمة: ألسنا في مصر؟"] + [f"{mmss(starts[s['id']])} {s['title']}" for s in S if s.get("title") and s["id"] != "s01"]
refs = ["صحيح مسلم", "سنن الترمذي", "فتوح مصر والمغرب، لابن عبد الحكم", "السيرة النبوية، لابن هشام", "الطبقات الكبرى، لابن سعد",
        "تاريخ الرسل والملوك، للطبري", "سير أعلام النبلاء، للذهبي", "البداية والنهاية، لابن كثير"]
used = {r[0] for r in json.load(open(A("credits.json")))["pixabay"]}
px = [l.rstrip("\n").split("\t") for l in open(A("pixabay.tsv")) if l.strip()]
px = [f"- {f[2]} — https://pixabay.com/videos/id-{f[1]}/" for f in px if f[1] in used]
hook = ("رسالة من عمر بن الخطاب تأمره بالرجوع إن لم يكن قد دخل مصر… فلم يفتحها القائد حتى بلغ العريش، ثم قال لمن معه: ألسنا في مصر؟ "
        "إنه عمرو بن العاص، داهية العرب وفاتح مصر وباني الفسطاط.")
tags = ["#عمرو_بن_العاص", "#فتح_مصر", "#الصحابة", "#التاريخ_الإسلامي", "#سير"]
siyar = "سِيَر | Siyar — مكتبتك إلى عبق التاريخ"
disc = ("يحتوي الفيلم على صوت وصور مولَّدة بالذكاء الاصطناعي. لا يظهر فيه تصوير لأي نبي أو صحابي، والمعارك ممثلة بأشكال هندسية على الخرائط. "
        "الفيلم بلا موسيقى؛ الخلفية أصوات طبيعية فقط.")
desc = "\n".join([hook, "", "الفصول:", *ch, "", "المراجع:", *[f"- {r}" for r in refs], "",
    "التلاوة: تلاوة الشيخ محمد ديبيروف (سورة يوسف: ٩٩) · المصدر: way2quran.com", "",
    "لقطات الفيديو الحقيقية (Pixabay Content License):", *px, "",
    "صور الأماكن والأشياء: مولَّدة بالذكاء الاصطناعي.", "الخرائط: Esri, Maxar, Earthstar Geographics، مُحسَّنة بالذكاء الاصطناعي.", disc, "",
    siyar, " ".join(tags)])
open(A("youtube_description.txt"), "w").write(desc + "\n")
pub = {
 "youtube_video": {"title": "عمرو بن العاص · فاتح مصر وباني الفسطاط | فيلم وثائقي كامل", "description": desc,
   "tags": ["عمرو بن العاص", "فاتح مصر", "قصة عمرو بن العاص", "سيرة عمرو بن العاص", "فتح مصر", "حصن بابليون", "فتح الإسكندرية",
            "الفسطاط", "مسجد عمرو بن العاص", "داهية العرب", "الزبير بن العوام", "عمر بن الخطاب", "المقوقس", "خليج أمير المؤمنين",
            "الصحابة", "التاريخ الإسلامي", "فيلم وثائقي", "سير", "Amr ibn al-As", "Conquest of Egypt", "Islamic history", "documentary"],
   "category": 27, "language": "ar", "made_for_kids": False, "synthetic_media": True, "srt": "artifacts/amr.ar.srt", "file": "renders/amr.mp4"},
 "youtube_short": {"title": "رسالة تأمره بالرجوع… فقال: ألسنا في مصر؟ #Shorts", "file": "renders/amr-short.mp4", "related_video": "youtube_video",
   "hook": "رسالة من عمر بن الخطاب تأمره بالرجوع إن لم يكن قد دخل مصر… فقال القائد: ألسنا في مصر؟",
   "keywords": "عمرو بن العاص · فاتح مصر · حصن بابليون · الفسطاط", "hashtags": "#عمرو_بن_العاص #فتح_مصر #سير"},
 "tiktok": {"caption": "رسالة من عمر تأمره بالرجوع… فقال: ألسنا في مصر؟ قصة فاتح مصر 🌙 #عمرو_بن_العاص #تاريخ_إسلامي #الصحابة #فتح_مصر #وثائقي #fyp",
   "file": "renders/amr_tiktok.mp4"},
 "facebook": {"title": "عمرو بن العاص · فاتح مصر وباني الفسطاط | فيلم وثائقي",
   "description": "\n\n".join([hook,
     "فيلم وثائقي عن عمرو بن العاص رضي الله عنه: تجارته إلى مصر قبل الإسلام، وسفارته إلى النجاشي، وإسلامه و«الإسلام يهدم ما كان قبله»، "
     "ثم الطريق إلى مصر من العريش إلى الفرما وبلبيس، وحصار حصن بابليون مع الزبير بن العوام، وصلح الإسكندرية، وقصة اليمامة التي سُمّيت بها الفسطاط، "
     "وخليج أمير المؤمنين في عام الرمادة. من مصادره: صحيح مسلم، وسنن الترمذي، وفتوح مصر لابن عبد الحكم، وتاريخ الطبري.",
     siyar + "\n#عمرو_بن_العاص #التاريخ_الإسلامي #سير",
     "يحتوي الفيلم على صوت وصور مولَّدة بالذكاء الاصطناعي، وبلا موسيقى؛ والتلاوة بصوت الشيخ محمد ديبيروف (way2quran.com)."]),
   "file": "renders/amr.mp4"},
}
assert len(pub["youtube_video"]["title"]) < 70 and len(pub["tiktok"]["caption"]) < 150 and len(pub["youtube_short"]["title"]) < 100
json.dump(pub, open(A("publish", "publish.json"), "w"), ensure_ascii=False, indent=1)
print("\n".join(ch)); print(len(desc), "chars")
