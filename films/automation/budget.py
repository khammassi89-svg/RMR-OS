"""Token budget for the Siyar film agent.
  python3 budget.py measure [transcript.jsonl]   weighted tokens used by a session (default: newest transcript)
  python3 budget.py log <slug> <units> [note]     add a finished run to usage_log.csv
  python3 budget.py status                        this week's use, the 95% allowance, and how many films still fit
  python3 budget.py gate                          exit 0 if one more film fits this week and today, else exit 1
  python3 budget.py calibrate <pct_before> <pct_after> <units>   set weekly_limit_units from the Usage page
Weighted tokens = input + 1.25 cache_write + 0.1 cache_read + 5 output, so the number follows what the run costs."""
import csv, datetime as dt, glob, json, os, sys
from zoneinfo import ZoneInfo

def riyadh_today():
    return dt.datetime.now(ZoneInfo("Asia/Riyadh")).date()   # the channel's day, not UTC
HERE = os.path.dirname(os.path.abspath(__file__)); CFG = os.path.join(HERE, "budget.json"); LOG = os.path.join(HERE, "usage_log.csv")
cfg = json.load(open(CFG))

def measure(path=None):
    if not path:
        c = glob.glob(os.path.expanduser("~/.claude/projects/*/*.jsonl")); path = max(c, key=os.path.getmtime)
    seen, t = set(), dict(inp=0, cw=0, cr=0, out=0)
    for line in open(path):
        try: o = json.loads(line)
        except Exception: continue
        m = o.get("message") or {}
        if o.get("type") == "assistant" and m.get("usage") and m.get("id") not in seen:
            seen.add(m["id"]); u = m["usage"]
            t["inp"] += u.get("input_tokens", 0); t["cw"] += u.get("cache_creation_input_tokens", 0)
            t["cr"] += u.get("cache_read_input_tokens", 0); t["out"] += u.get("output_tokens", 0)
    t["units"] = round(t["inp"] + 1.25 * t["cw"] + 0.1 * t["cr"] + 5 * t["out"]); return t

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
def week_start(d):  # the plan's weekly limit resets on cfg["week_starts"]
    return d - dt.timedelta(days=(d.weekday() - DAYS.index(cfg.get("week_starts", "Friday"))) % 7)

def rows():
    return list(csv.DictReader(open(LOG))) if os.path.exists(LOG) else []

def status():
    today = riyadh_today(); ws = week_start(today); share = cfg["project_share"]
    ov = cfg.get("share_override")   # one-week permission from the user, ends at "until" (Mecca time)
    if ov and dt.datetime.now(ZoneInfo("Asia/Riyadh")) < dt.datetime.fromisoformat(ov["until"]):
        share = ov["share"]; ws = dt.date.fromisoformat(ov["week_start"])
    r = rows(); week = [x for x in r if dt.date.fromisoformat(x["date"]) >= ws]; day = [x for x in r if x["date"] == today.isoformat()]
    pr = cfg.get("promo")   # e.g. Holiday 2026: usage counts half from/to (Mecca dates)
    f = lambda x: pr["factor"] if pr and pr["from"] <= x["date"] <= pr["to"] else 1
    mr = cfg.get("manual_reset")   # the user pressed "reset limits": count only later rows, plus the Usage page's % at that moment
    if mr and ws.isoformat() <= mr["after_date"]:
        week = [x for x in week if x["date"] > mr["after_date"]]
    used = int(sum(int(x["units"]) * f(x) for x in week)) + (mr["baseline_counted"] if mr and ws.isoformat() <= mr["after_date"] else 0)
    limit = cfg["weekly_limit_units"] or cfg["assumed_weekly_limit_units"]
    allow = int(limit * share); per = int(cfg["per_film_estimate_units"] * f(dict(date=today.isoformat())))
    films_done = sum(1 for x in week if x["kind"] == "film")
    fit = max(0, (allow - used) // per)
    return dict(week_start=ws.isoformat(), weekly_limit=limit, calibrated=bool(cfg["weekly_limit_units"]), project_allowance=allow,
                used_this_week=used, remaining=allow - used, per_film=per, films_this_week=films_done,
                films_that_still_fit=int(fit),
                films_today=sum(1 for x in day if x["kind"] == "film"), max_films_per_day=cfg["max_films_per_day"],
                films_per_week_possible=int(allow // per), share=share)

cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
if cmd == "measure":
    print(json.dumps(measure(sys.argv[2] if len(sys.argv) > 2 else None)))
elif cmd == "log":
    new = not os.path.exists(LOG); f = open(LOG, "a", newline=""); w = csv.writer(f)
    if new: w.writerow(["date", "slug", "kind", "units", "note"])
    kind = "publish" if sys.argv[2].startswith("publish:") else "other" if sys.argv[2].startswith("other:") else "film"
    w.writerow([riyadh_today().isoformat(), sys.argv[2], kind, int(float(sys.argv[3])), " ".join(sys.argv[4:])]); print("logged")
elif cmd == "status":
    print(json.dumps(status(), indent=1))
elif cmd == "gate":
    s = status(); ok = s["films_that_still_fit"] >= 1 and s["films_today"] < s["max_films_per_day"]
    print(json.dumps(dict(ok=ok, **s))); sys.exit(0 if ok else 1)
elif cmd == "calibrate":
    b, a, u = float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
    cfg["weekly_limit_units"] = int(u / ((a - b) / 100)); json.dump(cfg, open(CFG, "w"), indent=1, ensure_ascii=False)
    print("weekly_limit_units =", cfg["weekly_limit_units"], "->", status()["films_per_week_possible"], "films/week at 95%")
