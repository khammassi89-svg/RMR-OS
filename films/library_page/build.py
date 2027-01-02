# Builds films/library_page/index.html from films/LIBRARY.md and films/automation/schedule.json
import json, re, html, os
R = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(R))
md = open(os.path.join(ROOT, "films/LIBRARY.md")).read().split("\n")
plan = {i["film"]: i for i in json.load(open(os.path.join(ROOT, "films/automation/schedule.json")))["plan"]}
films, sec = {}, None
for l in md:
    m = re.match(r"^## (\d+)\. (.+)", l)
    if m: sec = (int(m.group(1)), m.group(2).strip()); continue
    if not sec or not l.startswith("|") or l.startswith("|---") or l.startswith("| #"): continue
    c = [x.strip() for x in l.strip().strip("|").split("|")]
    if not c[0].isdigit(): continue
    n = int(c[0])
    if sec[0] == 1:
        films.setdefault(n, {"n": n, "t": c[1], "s": "البدايات", "i": "", "r": ""}); continue
    films[n] = {"n": n, "t": c[1], "s": sec[1], "i": c[2], "r": c[3]}
out = []
for n in sorted(films):
    f = films[n]; p = plan.get(n, {})
    st = p.get("status") or ("published" if n <= 3 else "planned")
    f["st"] = {"published": "pub", "scheduled": "sch", "produced": "sch"}.get(st, "idea")
    f["d"] = p.get("release", "")
    f["u"] = p.get("youtube_url", "") if st == "published" else ""
    f["t"] = re.sub(r"[*⚠️]", "", f["t"]).strip()
    out.append(f)
data = json.dumps(out, ensure_ascii=False)
tpl = open(os.path.join(R, "template.html")).read()
open(os.path.join(R, "index.html"), "w").write(tpl.replace("/*DATA*/[]", data))
print(len(out), sum(f["st"] != "idea" for f in out))
