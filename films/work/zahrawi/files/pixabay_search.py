"""Search the Pixabay video API and print id, user, tags, duration and the best file URL (TSV).
Usage: python pixabay_search.py "camel desert" ["horse"] ...   (PIXABAY_API_KEY in the environment)
Pixabay's Cloudflare refuses Python urllib's default client (403 / error 1010), so requests go through curl.
The key is never printed."""
import json, os, subprocess, sys, urllib.parse
K = os.environ["PIXABAY_API_KEY"]
for q in sys.argv[1:]:
    u = "https://pixabay.com/api/videos/?" + urllib.parse.urlencode({"key": K, "q": q, "per_page": 30, "safesearch": "true"})
    out = subprocess.run(["curl", "-s", "--fail", u], capture_output=True, text=True)
    if out.returncode:
        print(f"# {q}: request failed (curl exit {out.returncode})", file=sys.stderr); continue
    for h in json.loads(out.stdout).get("hits", []):
        v = h["videos"]; best = v.get("large", {}).get("url") or v.get("medium", {}).get("url")
        print("\t".join(str(x) for x in (h["id"], h["user"], h["tags"], h["duration"], best)))
