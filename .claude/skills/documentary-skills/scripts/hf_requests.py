#!/usr/bin/env python3
"""Free images through Claude chat (Higgsfield unlimited works there, not in Claude Code).

1) make:   python hf_requests.py make <slug> images.json
   images.json: [{"name": "ai_makkah", "prompt": "...", "aspect": "16:9"}, ...]
   (map restyles: add "ref_url": "<cloudfront url of the uploaded Esri plate>")
   Writes films/automation/image_requests/<slug>.md, the message the user pastes into an
   ordinary Claude chat that has the Higgsfield connector, and <slug>.json (the request).

2) match:  python hf_requests.py match <slug> generations.json [--download DIR]
   generations.json: the items of one or more show_generations pages (a JSON list).
   A generation belongs to the request when its prompt is exactly the requested prompt;
   prints found/missing and, with --download, saves each newest match as DIR/<name>.png.
"""
import json, os, subprocess, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))
REQ = os.path.join(ROOT, "films/automation/image_requests")

HEAD = """# طلب صور مجانية · {slug}

انسخ الرسالة التالية كما هي في محادثة Claude عادية (claude.ai أو تطبيق الجوال) فيها موصل Higgsfield، ثم اتركها تعمل. الوكيل يجد الصور وحده في حسابك ويكمل الفيلم.

---

Use the Higgsfield connector to generate the {n} images below on my plan's UNLIMITED allowance only.
Rules:
- generate_image_batch (at most 12 jobs per call), model "nano_banana_2", resolution "2k", use_unlim: true on every job.
- Use each prompt EXACTLY as written, character for character (my agent finds the images by their prompt). Aspect ratio as given.
- If a job is refused for unlimited, do NOT retry with credits: skip it and tell me which ones.
- Jobs with a reference: first media_import_url the given URL, then pass it in medias with role "image_references".
- Wait with jobs_wait until all are done, then reply only "done: N images".

{items}
"""


def make(slug, path):
    items = json.load(open(path))
    os.makedirs(REQ, exist_ok=True)
    lines = []
    for i, it in enumerate(items, 1):
        ref = f"\n   reference: {it['ref_url']}" if it.get("ref_url") else ""
        lines.append(f"{i}. aspect {it.get('aspect', '16:9')}{ref}\n   prompt: {it['prompt']}")
    open(os.path.join(REQ, f"{slug}.md"), "w").write(HEAD.format(slug=slug, n=len(items), items="\n".join(lines)))
    json.dump(items, open(os.path.join(REQ, f"{slug}.json"), "w"), ensure_ascii=False, indent=1)
    print("wrote", os.path.join(REQ, f"{slug}.md"), len(items), "images")


def match(slug, gens_path, dl=None):
    items = json.load(open(os.path.join(REQ, f"{slug}.json")))
    gens = json.load(open(gens_path))
    by_prompt = {}
    for g in sorted(gens, key=lambda g: g.get("createdAt", 0)):
        if g.get("status") == "completed" and g.get("type") == "image":
            by_prompt[(g.get("params") or {}).get("prompt", "").strip()] = g
    found, missing = {}, []
    for it in items:
        g = by_prompt.get(it["prompt"].strip())
        if g:
            found[it["name"]] = {"id": g["id"], "model": g.get("model"), "url": g["results"]["rawUrl"]}
        else:
            missing.append(it["name"])
    if dl:
        os.makedirs(dl, exist_ok=True)
        for name, f in found.items():
            out = os.path.join(dl, name + ".png")
            if not os.path.exists(out):
                subprocess.run(["curl", "-sL", "--fail", "-o", out, f["url"]], check=True)
    print(json.dumps({"found": len(found), "missing": missing, "images": found}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    if len(sys.argv) >= 4 and sys.argv[1] == "make":
        make(sys.argv[2], sys.argv[3])
    elif len(sys.argv) >= 4 and sys.argv[1] == "match":
        dl = sys.argv[sys.argv.index("--download") + 1] if "--download" in sys.argv else None
        match(sys.argv[2], sys.argv[3], dl)
    else:
        sys.exit(__doc__)
