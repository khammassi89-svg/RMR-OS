"""Footage variety guard (user rules 2026-12-18 and 2026-12-19).
  Each clip once per film. Clips from earlier films are allowed for at most 25% of the film's distinct real
  clips, never one from the previous 3 films, never one already in 3 or more films.
  python footage_check.py check <build.py> [pixabay.tsv] [freepik.tsv] [--film N]   exit 1 if a rule is broken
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

REUSE_SHARE, RECENT, MAX_FILMS = 0.25, 3, 3

def check(build, px=None, fp=None, film=None):
    rows = ledger()
    films = collections.defaultdict(set)
    for r in rows:
        if str(r["film"]).isdigit(): films[(r["source"], r["id"])].add(int(r["film"]))
    film = int(film) if film else max([f for v in films.values() for f in v] or [0]) + 1
    plan = re.findall(r'\("v",\s*"([pf])(\d+)[a-z]?"', open(build).read())
    bad, reused = [], []
    for kind, cid in sorted(set(plan)):
        key = ("pixabay" if kind == "p" else "freepik", cid)
        if key not in films: continue
        reused.append(f"{kind}{cid}")
        prev = sorted(films[key])
        if any(film - RECENT <= f < film for f in prev):
            bad.append(f"{kind}{cid}: used in film(s) {prev}, inside the last {RECENT} films")
        if len(prev) >= MAX_FILMS:
            bad.append(f"{kind}{cid}: already in {len(prev)} films (max {MAX_FILMS - 1} before this one)")
    for (kind, cid), n in collections.Counter(plan).items():
        if n > 1: bad.append(f"{kind}{cid}: used {n} times in this film (max 1)")
    distinct = len(set(plan)); limit = int(distinct * REUSE_SHARE)
    if len(reused) > limit:
        bad.append(f"{len(reused)} reused clips out of {distinct} (max {limit} = 25%)")
    print(f"film {film}: {distinct} distinct real clips, {len(plan)} placements, "
          f"{len(reused)} reused (max {limit}): {' '.join(reused) or '-'}")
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
    if a and a[0] == "check":
        film = a[a.index("--film") + 1] if "--film" in a else None
        pos = [x for x in a[1:] if x != "--film" and x != film]
        sys.exit(0 if check(*pos[:3], film=film) else 1)
    elif a and a[0] == "add": add(*a[1:5])
    else: print(__doc__)
