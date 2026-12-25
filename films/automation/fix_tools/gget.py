import sys, requests
sys.path.insert(0, "/home/user/RMR-OS/films/automation")
from gdrive_upload import token
fid, out = sys.argv[1:]
with requests.get(f"https://www.googleapis.com/drive/v3/files/{fid}?alt=media", headers={"Authorization": f"Bearer {token()}"}, stream=True, timeout=600) as r:
    r.raise_for_status()
    with open(out, "wb") as f:
        for c in r.iter_content(1 << 22): f.write(c)
