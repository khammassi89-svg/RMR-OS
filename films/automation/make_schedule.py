"""Builds films/automation/schedule.json and SCHEDULE.md from films/LIBRARY.md.
Release slots: Tuesday and Friday 18:00 Mecca time (Asia/Riyadh, UTC+3).
Per film: YouTube film + Facebook on the release day, YouTube Short the next day, TikTok (manual) on the release day.
Seasonal anchors pin a film to a date; the other slots rotate through the library sections so the channel stays varied.
Films marked ⚠️ (extra verification, contemporary people) are kept for the second half.
Usage: python3 make_schedule.py [start_date YYYY-MM-DD]"""
import json, re, sys, datetime as dt, os
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.join(HERE, "..", "LIBRARY.md")
films, sec = {}, None
for line in open(LIB, encoding="utf-8"):
    m = re.match(r"^## (\d+)\.", line)
    if m: sec = int(m.group(1)); continue
    m = re.match(r"^\| (\d+) \| ([^|]+)\|", line)
    if m and sec and sec >= 2:
        films[int(m.group(1))] = {"id": int(m.group(1)), "title": m.group(2).strip(), "section": sec, "warn": "⚠️" in line}
SECTIONS = {2: "الصحابة", 3: "السيرة", 4: "القادة", 5: "مدن وحضارات", 6: "العلماء", 7: "ابتكارات", 8: "حكايات الخير"}
# films already made: published or ready to publish (slug, status)
READY = [("saladin", "صلاح الدين الأيوبي · محرّر القدس", "2026-12-14", "published"),
         ("omar", "عمر بن الخطاب · الفاروق", "2026-12-18", "ready"),
         ("khalid", "خالد بن الوليد · سيف الله المسلول", "2026-12-22", "ready_needs_short")]
ANCHORS = {  # date -> film id (Hijri dates converted with hijridate, may shift a day with moon sighting)
    "2027-01-05": 44,  # 27 Rajab 1448, Isra and Mi'raj -> Jerusalem through the ages
    "2027-02-09": 82,  # Ramadan 1448 starts 2027-02-08: waqf, the lasting charity
    "2027-02-12": 13,  # Khadija (died in Ramadan)
    "2027-02-16": 92,  # Bir Ruma, sadaqa jariya
    "2027-02-19": 99,  # al-Mu'akhat
    "2027-02-23": 19,  # 17 Ramadan = 2027-02-24, Badr
    "2027-02-26": 21,  # 20 Ramadan = 2027-02-27, the conquest of Mecca
    "2027-03-02": 97,  # Haseki Sultan soup kitchen in Jerusalem
    "2027-03-05": 95,  # al-Sabil, water for the city (last Ramadan Friday)
    "2027-05-14": 85,  # Arafah 2027-05-15: Zubayda, water for the pilgrims
    "2027-06-04": 18,  # Hijri new year 1449 = 2027-06-06: the Hijra
}
ROT = [2, 4, 6, 8, 7, 5, 3]
start = dt.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else dt.date(2026, 12, 25)
used = set(ANCHORS.values()); queue = {s: [f for f in sorted(films) if films[f]["section"] == s and f not in used] for s in ROT}
slots, d = [], start
while len([1 for s in slots]) < len(films):
    if d.weekday() in (1, 4): slots.append(d)  # Tue, Fri
    d += dt.timedelta(days=1)
half = len(slots) // 2; plan = []; ri = 0
for i, day in enumerate(slots):
    k = day.isoformat()
    if k in ANCHORS: fid = ANCHORS[k]
    else:
        fid = None
        for _ in range(len(ROT) * 2):
            s = ROT[ri % len(ROT)]; ri += 1
            cand = [f for f in queue[s] if (i >= half or not films[f]["warn"])]
            if cand: fid = cand[0]; queue[s].remove(fid); break
        if fid is None:
            rest = [f for s in ROT for f in queue[s]]
            if not rest: break
            fid = rest[0]; queue[films[fid]["section"]].remove(fid)
    f = films[fid]
    plan.append({"slot": i + 1, "release": k, "short": (day + dt.timedelta(days=1)).isoformat(), "film": fid, "title": f["title"],
                 "section": SECTIONS[f["section"]], "anchor": k in ANCHORS, "warn": f["warn"],
                 "produce_by": (day - dt.timedelta(days=2)).isoformat(), "status": "planned"})
out = {"timezone": "Asia/Riyadh", "release_time": "18:00", "facebook_time": "20:00", "short_time": "18:00 (next day)",
       "days": ["Tuesday", "Friday"], "ready": [dict(slug=a, title=b, release=c, status=s) for a, b, c, s in READY], "plan": plan}
json.dump(out, open(os.path.join(HERE, "schedule.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
md = ["# جدول النشر · قناة سِيَر", "",
      "يُنشر فيلمان كل أسبوع: الثلاثاء والجمعة الساعة 18:00 بتوقيت مكة.",
      "- **يوم الإصدار:** الفيلم على يوتيوب، ثم فيسبوك الساعة 20:00، وتيك توك تنشره أنت يدويًا في اليوم نفسه.",
      "- **اليوم التالي:** الشورت على يوتيوب الساعة 18:00.",
      "- **📌 المناسبات:** موعد الفيلم ثابت في موسمه (الإسراء، رمضان، الحج، رأس السنة الهجرية). التواريخ الهجرية تقريبية، وقد تتقدم أو تتأخر يومًا حسب رؤية الهلال.",
      "- **⚠️ تحقق إضافي:** الأفلام التي تحتاج تحققًا إضافيًا من الروايات مؤجلة إلى النصف الثاني من الجدول.",
      "- **إعادة التوليد:** يُعاد توليد الملف بالأمر `python3 films/automation/make_schedule.py`، ويحدّث الوكيل عمود الحالة بعد كل فيلم.", "",
      "## أفلام جاهزة", "", "| الفيلم | الإصدار | الحالة |", "|---|---|---|"]
st = {"published": "✅ منشور", "ready": "جاهز للنشر", "ready_needs_short": "جاهز، ينقصه الشورت"}
md += [f"| {b} | {c} | {st[s]} |" for a, b, c, s in READY]
md += ["", "## الجدول", "", "| # | الإصدار (ثلاثاء/جمعة) | الفيلم | القسم | الحالة |", "|---|---|---|---|---|"]
for p in plan:
    md.append(f"| {p['slot']} | {p['release']} | {p['film']}. {p['title']}{' 📌' if p['anchor'] else ''}{' ⚠️' if p['warn'] else ''} | {p['section']} | {p['status']} |")
open(os.path.join(HERE, "SCHEDULE.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
print(len(plan), "slots,", plan[0]["release"], "→", plan[-1]["release"])
