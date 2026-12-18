"""Footage variety guard (user rule 2026-12-18): no real clip from an earlier film, each clip once per film.
  python footage_check.py check <build.py> [pixabay.tsv] [freepik.tsv]   exit 1 if a rule is broken
  python footage_check.py add <film_no> <slug> <pixabay.tsv> [freepik.tsv] add a published film's clips to the ledger
Ledger: films/automation/footage_used.tsv (film, slug, source, id, used_in_films, tags)."""
import collections, csv, os, re, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))
LEDGER = os.path.join(ROOT, "films/automation/footage_used.tsv")

def ledger():
    return list(csv.DictReader(open(LEDGER), delimiter="\t")) if os.path.exists(LEDGER) else []

def tsv_ids(path, source):
    out = {}
    if path and os.path.exists(path):
        for row in csv.reader(open(path), delimiter="\t"):
            if not row or row[0] in ("name", "id"): continue
            cid = row[1] if source == "pixabay" and len(row) > 1 else re.sub(r"\D", "", row[0])
            if cid.isdigit(): out[cid] = row[3][:80] if len(row) > 3 else ""
    return out

def check(build, px=None, fp=None):
    used = {(r["source"], r["id"]): r["slug"] for r in ledger()}
    text = open(build).read()
    plan = re.findall(r'\("v",\s*"([pf])(\d+)"', text)
    bad = []
    for kind, cid in sorted(set(plan)):
        src = "pixabay" if kind == "p" else "freepik"
        if (src, cid) in used: bad.append(f"{kind}{cid}: already used in film '{used[(src, cid)]}'")
    for (kind, cid), n in collections.Counter(plan).items():
        if n > 1: bad.append(f"{kind}{cid}: used {n} times in this film (max 1)")
    for src, path in (("pixabay", px), ("freepik", fp)):
        for cid in tsv_ids(path, src):
            if (src, cid) in used and f"{src[0]}{cid}" not in " ".join(b.split(":")[0] for b in bad):
                bad.append(f"{src[0]}{cid}: in {os.path.basename(path)} but already used in '{used[(src, cid)]}'")
    print(f"{len(set(plan))} distinct real clips, {len(plan)} placements")
    for b in bad: print("BROKEN:", b)
    print("OK" if not bad else f"{len(bad)} problem(s)")
    return not bad

def add(film, slug, px, fp=None):
    rows = ledger(); have = {(r["slug"], r["source"], r["id"]) for r in rows}
    for src, path in (("pixabay", px), ("freepik", fp)):
        for cid, tags in tsv_ids(path, src).items():
            if (slug, src, cid) not in have:
                rows.append(dict(film=film, slug=slug, source=src, id=cid, used_in_films="", tags=tags))
    cnt = collections.Counter((r["source"], r["id"]) for r in rows)
    with open(LEDGER, "w", newline="") as f:
        w = csv.DictWriter(f, ["film", "slug", "source", "id", "used_in_films", "tags"], delimiter="\t")
        w.writeheader()
        for r in rows: r["used_in_films"] = cnt[(r["source"], r["id"])]; w.writerow(r)
    print(f"ledger: {len(rows)} rows, {len(cnt)} unique clips")

if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "check": sys.exit(0 if check(*a[1:4]) else 1)
    elif a and a[0] == "add": add(*a[1:5])
    else: print(__doc__)
