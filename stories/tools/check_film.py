"""Checks film.json against stories/RULES.md: python3 check_film.py FILM.json"""
import json
import sys


def problems(f):
    out = []
    if f.get("version") not in ("A", "B") or f.get("version_chosen_by_user") is not True:
        out.append("version: the user has not chosen A or B for this film")
    if f.get("script_approved") is not True:
        out.append("script: not approved by the user")
    if f.get("music") is not False:
        out.append("music: must be false")
    for p in f.get("people", []):
        kind, name = p.get("kind"), p.get("name") or "(no name)"
        if kind not in ("prophet", "companion", "non_muslim_opponent", "anonymous"):
            out.append(f"people: {name} has unknown kind {kind!r}")
        elif p.get("drawn") and kind in ("prophet", "companion"):
            out.append(f"people: {name} is a {kind} and may not be drawn")
        elif p.get("drawn") and kind == "non_muslim_opponent" and not p.get("status_source"):
            out.append(f"people: no source that {name} never became Muslim")
    if not f.get("claims"):
        out.append("claims: empty")
    for c in f.get("claims", []):
        text = c.get("text", "")[:40]
        src = [s for s in c.get("sources", []) if s.get("ref") and s.get("url")]
        if c.get("grade") not in ("quran", "sahih", "hasan", "history"):
            out.append(f"claim '{text}': grade missing or not accepted")
        if len(src) < (2 if c.get("grade") == "history" else 1):
            out.append(f"claim '{text}': not enough sources")
        if c.get("checked") is not True:
            out.append(f"claim '{text}': source page not opened")
    for q in f.get("quotes", []):
        if not q.get("source"):
            out.append(f"quote '{q.get('text', '')[:40]}': no source")
        if q.get("speaker_kind") == "prophet" and (q.get("voiced") is not False or q.get("shown_as") != "text"):
            out.append("quote: words of a Prophet are text only, never voiced")
    return out


if __name__ == "__main__":
    found = problems(json.load(open(sys.argv[1], encoding="utf-8")))
    print("\n".join(found) or "OK")
    sys.exit(bool(found))
