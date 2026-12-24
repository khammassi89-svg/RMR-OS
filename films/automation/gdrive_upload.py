#!/usr/bin/env python3
"""Fallback video host for Upload-Post: the channel's Google Drive.

Used only when Upload-Post staging refuses a file (429 STAGING_MONTHLY_BYTES_LIMIT).
Credentials come from the environment (never printed): GDRIVE_CLIENT_ID,
GDRIVE_CLIENT_SECRET, GDRIVE_REFRESH_TOKEN (OAuth app "Siyar Uploader", scope drive.file:
it sees only the files it uploads itself).

  gdrive_upload.py upload FILE.mp4   -> prints JSON {id, url}; url is a direct download link
  gdrive_upload.py delete FILE_ID    -> deletes a file this tool uploaded (after publication)
  gdrive_upload.py check             -> verifies the credentials work (no upload)
"""
import mimetypes, json, os, sys
import requests

FOLDER_NAME = "Siyar uploads (temp)"
CHUNK = 64 * 1024 * 1024  # resumable upload chunk (multiple of 256 KiB)


def token():
    missing = [v for v in ("GDRIVE_CLIENT_ID", "GDRIVE_CLIENT_SECRET", "GDRIVE_REFRESH_TOKEN") if not os.environ.get(v)]
    if missing:
        sys.exit(f"missing environment variables: {', '.join(missing)}")
    r = requests.post("https://oauth2.googleapis.com/token", data={
        "client_id": os.environ["GDRIVE_CLIENT_ID"],
        "client_secret": os.environ["GDRIVE_CLIENT_SECRET"],
        "refresh_token": os.environ["GDRIVE_REFRESH_TOKEN"],
        "grant_type": "refresh_token"}, timeout=30)
    if r.status_code != 200:
        sys.exit(f"token refresh failed: HTTP {r.status_code} {r.json().get('error', '')}")
    return r.json()["access_token"]


def folder(h):
    q = f"name='{FOLDER_NAME}' and mimeType='application/vnd.google-apps.folder' and trashed=false"
    r = requests.get("https://www.googleapis.com/drive/v3/files", headers=h, params={"q": q, "fields": "files(id)"}, timeout=30)
    r.raise_for_status()
    files = r.json()["files"]
    if files:
        return files[0]["id"]
    r = requests.post("https://www.googleapis.com/drive/v3/files", headers=h, timeout=30,
                      json={"name": FOLDER_NAME, "mimeType": "application/vnd.google-apps.folder"})
    r.raise_for_status()
    return r.json()["id"]


def upload(path):
    h = {"Authorization": f"Bearer {token()}"}
    size = os.path.getsize(path)
    meta = {"name": os.path.basename(path), "parents": [folder(h)]}
    r = requests.post("https://www.googleapis.com/upload/drive/v3/files?uploadType=resumable&fields=id",
                      headers={**h, "X-Upload-Content-Type": mimetypes.guess_type(path)[0] or "video/mp4", "X-Upload-Content-Length": str(size)},
                      json=meta, timeout=60)
    r.raise_for_status()
    session = r.headers["Location"]
    with open(path, "rb") as f:
        start = 0
        while start < size:
            data = f.read(CHUNK)
            end = start + len(data) - 1
            for attempt in range(4):
                try:
                    r = requests.put(session, data=data, timeout=600,
                                     headers={"Content-Range": f"bytes {start}-{end}/{size}"})
                    break
                except requests.RequestException:
                    if attempt == 3:
                        raise
            if r.status_code not in (200, 201, 308):
                sys.exit(f"upload failed at byte {start}: HTTP {r.status_code}")
            start = end + 1
    fid = r.json()["id"]
    requests.post(f"https://www.googleapis.com/drive/v3/files/{fid}/permissions", headers=h, timeout=30,
                  json={"role": "reader", "type": "anyone"}).raise_for_status()
    # direct binary link (skips the "can't scan for viruses" page Drive shows for big files)
    url = f"https://drive.usercontent.google.com/download?id={fid}&export=download&confirm=t"
    print(json.dumps({"id": fid, "url": url, "bytes": size}))


def delete(fid):
    r = requests.delete(f"https://www.googleapis.com/drive/v3/files/{fid}",
                        headers={"Authorization": f"Bearer {token()}"}, timeout=30)
    print("deleted" if r.status_code == 204 else f"delete failed: HTTP {r.status_code}")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "upload" and len(sys.argv) == 3:
        upload(sys.argv[2])
    elif cmd == "delete" and len(sys.argv) == 3:
        delete(sys.argv[2])
    elif cmd == "check":
        h = {"Authorization": f"Bearer {token()}"}
        print("ok, folder", folder(h))
    else:
        sys.exit(__doc__)
