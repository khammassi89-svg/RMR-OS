"""Save and restore a film's work so a run stopped by the 5-hour or weekly limit resumes where it stopped.
User rule 2026-12-19: a stopped film is continued from its last finished stage, never regenerated from zero.

  python3 checkpoint.py save <slug> <project_dir> <stage> [note]   copy the stage's outputs to films/work/<slug>/, commit, push
  python3 checkpoint.py restore <slug> <project_dir>               copy them back (opus -> wav) and print the stages done
  python3 checkpoint.py status [slug]                              stages done per film in progress
  python3 checkpoint.py done <slug>                                film scheduled: remove films/work/<slug>/ and push
  python3 checkpoint.py lock | unlock                              run lock with heartbeat (another live run -> exit 3)

Stages, in order: script, tts, align, footage, stills, maps, quran, ambience, build, qa, renders, scheduled.
Saved: artifacts/ text files, *.py at the project root, stills, map plates, narration/ambience/recitation audio
(as opus), never video: footage and Ken Burns clips are re-made from the logged ids and stills.
"""
import datetime as dt, glob, json, os, shutil, subprocess, sys
from zoneinfo import ZoneInfo

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
WORK = os.path.join(ROOT, "films/work")
LOCK = os.path.join(WORK, "LOCK.json")
BRANCH = "claude/cool-bohr-jbeom2"
STAGES = "script tts align footage stills maps quran ambience build qa renders scheduled".split()
KEEP = ["artifacts/**/*.json", "artifacts/**/*.md", "artifacts/**/*.tsv", "artifacts/**/*.srt", "artifacts/**/*.txt",
        "*.py", "assets/hf_images/*.png", "assets/hf_images/*.jpg", "assets/stills/**/*.png", "assets/stills/**/*.jpg",
        "hf/assets/map/*.jpg", "hf/assets/map/*.png", "hf/assets/audio/*.wav", "hf/assets/amb/*.wav",
        "hf/assets/quran/*.wav", "hf/assets/quran/*.mp3", "hf/assets/photos/*.jpg", "hf/assets/photos/*.png"]
MAX_FILE = 12 * 2**20


def now():
    return dt.datetime.now(ZoneInfo("Asia/Riyadh")).isoformat(timespec="minutes")


def git(*a):
    return subprocess.run(["git", "-C", ROOT, *a], capture_output=True, text=True)


def push(msg, paths):
    git("add", "-A", *paths)
    if git("diff", "--cached", "--quiet").returncode == 0:
        return print("nothing new to push")
    git("commit", "-q", "-m", msg)
    for i in range(4):
        if git("push", "-q", "origin", BRANCH).returncode == 0:
            return print("pushed:", msg)
        git("pull", "-q", "--no-edit", "origin", BRANCH)
    sys.exit("push failed 4 times: the checkpoint is committed locally only")


def progress(slug):
    p = os.path.join(WORK, slug, "progress.json")
    return json.load(open(p)) if os.path.exists(p) else {"slug": slug, "stages": {}}


def save(slug, proj, stage, note=""):
    assert stage in STAGES, f"stage must be one of {STAGES}"
    dst = os.path.join(WORK, slug, "files")
    n = 0
    for pat in KEEP:
        for f in glob.glob(os.path.join(proj, pat), recursive=True):
            if "/rejected/" in f or os.path.getsize(f) > MAX_FILE:
                continue
            rel = os.path.relpath(f, proj)
            out = os.path.join(dst, rel)
            os.makedirs(os.path.dirname(out), exist_ok=True)
            if f.endswith(".wav"):
                out = out[:-4] + ".opus"
                if not os.path.exists(out) or os.path.getmtime(out) < os.path.getmtime(f):
                    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f, "-c:a", "libopus", "-b:a", "96k", out], check=True)
            elif not os.path.exists(out) or os.path.getmtime(out) < os.path.getmtime(f):
                shutil.copy2(f, out)
            n += 1
    pr = progress(slug)
    pr["project_dir"] = proj
    pr["stages"][stage] = {"at": now(), "note": note}
    json.dump(pr, open(os.path.join(WORK, slug, "progress.json"), "w"), ensure_ascii=False, indent=1)
    heartbeat()
    push(f"checkpoint {slug}: {stage}", [os.path.join(WORK, slug), LOCK])
    print(f"{n} files saved; stages done: {' '.join(s for s in STAGES if s in pr['stages'])}")


def restore(slug, proj):
    src = os.path.join(WORK, slug, "files")
    for f in glob.glob(os.path.join(src, "**/*"), recursive=True):
        if os.path.isdir(f):
            continue
        out = os.path.join(proj, os.path.relpath(f, src))
        os.makedirs(os.path.dirname(out), exist_ok=True)
        if f.endswith(".opus"):
            out = out[:-5] + ".wav"
            if not os.path.exists(out):  # 24 kHz mono, as the TTS writes; ambience is re-normalised by media_prep
                subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f, "-ar", "24000", out], check=True)
        elif not os.path.exists(out):
            shutil.copy2(f, out)
    status(slug)


def status(slug=None):
    for d in sorted(glob.glob(os.path.join(WORK, slug or "*", "progress.json"))):
        pr = json.load(open(d))
        done = [s for s in STAGES if s in pr["stages"]]
        nxt = next((s for s in STAGES if s not in pr["stages"]), "-")
        print(f"{pr['slug']}: done {' '.join(done) or '-'} | next: {nxt}")


def done(slug):
    shutil.rmtree(os.path.join(WORK, slug), ignore_errors=True)
    push(f"checkpoint {slug}: scheduled, work files removed", [os.path.join(WORK, slug)])


def heartbeat():
    os.makedirs(WORK, exist_ok=True)
    json.dump({"session": os.environ.get("CLAUDE_CODE_REMOTE_SESSION_ID", "?"), "heartbeat": now()}, open(LOCK, "w"))


def lock():
    if os.path.exists(LOCK):
        d = json.load(open(LOCK))
        age = dt.datetime.now(ZoneInfo("Asia/Riyadh")) - dt.datetime.fromisoformat(d["heartbeat"])
        mine = d.get("session") == os.environ.get("CLAUDE_CODE_REMOTE_SESSION_ID", "?")
        if age < dt.timedelta(minutes=90) and not mine:
            print(f"another run is live (heartbeat {d['heartbeat']}): stop"); sys.exit(3)
    heartbeat()
    push("run lock", [LOCK])


def unlock():
    if os.path.exists(LOCK):
        os.remove(LOCK)
    push("run lock released", [LOCK])


if __name__ == "__main__":
    a = sys.argv[1:]
    fn = {"save": save, "restore": restore, "status": status, "done": done, "lock": lock, "unlock": unlock}.get(a[0] if a else "")
    fn(*a[1:]) if fn else print(__doc__)
