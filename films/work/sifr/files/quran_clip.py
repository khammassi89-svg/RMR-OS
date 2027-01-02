#!/usr/bin/env python3
"""Cut a Quran recitation clip (verses A..B of a surah) for a film, with the Basmala first.

    python quran_clip.py --surah 8 --from 9 --to 10 --out hf/assets/audio/q01.wav \
        --reciter luhaydan|obada|alsayed|niazi|rizgar|allahony --source-mp3 src.mp3 --source-url https://www.youtube.com/watch?v=ID \
        [--no-basmala] [--json out.json]

Reciters since 2026-12-20 (the user's choice): qatami, muaiqly, luhaydan, from the reciter's own
YouTube channel under Creative Commons (see films/automation/reciters_cc.md). The source MP3 comes from
Firecrawl (scrape the watch URL with formats ["audio"], then curl the signed URL). The Basmala comes
from films/quran_cc/basmala/<reciter>.wav (prayer recordings say it silently).
The way2quran reciters below are kept only to rebuild older films; never use them in a new film.

Audio: way2quran.com (files on media.way2quran.com)
  minshawi           Muhammad Siddiq al-Minshawi, murattal, all 114 surahs
  minshawi-mujawwad  al-Minshawi, mujawwad, all 114 surahs
  dibirov            Muhammad Dibirov, 28 surahs (see DIBIROV); no Al-Fatiha
  mossad             Abdul Rahman Mossad, 20 surahs (see MOSSAD); no Al-Fatiha
Text: Uthmani text from the quran-json package on cdn.jsdelivr.net (used for alignment and the
on-screen verse card).

Verse boundaries come from faster-whisper word timestamps matched to the verse text.
The Basmala is Al-Fatiha 1:1 by the same reciter; Dibirov and Mossad have no Al-Fatiha here, so their
clips take the Basmala from the head of the same surah file.
Surah 9 (At-Tawbah) never gets a Basmala. The result is a 48 kHz stereo WAV, loudness
normalised to about -16 LUFS, with 0.4 s of silence before and after.
Prints a JSON summary (durations, verse text, reference) and writes it with --json.
"""
import argparse, difflib, json, os, re, subprocess, sys, unicodedata

W2Q = "https://media.way2quran.com"
RECITERS = {   # way2quran.com (the user's chosen source, 2026-12-16)
    "minshawi": W2Q + "/muhammad-siddiq-al-minshawi/hafs-an-asim/{s:03d}.mp3",
    "minshawi-mujawwad": W2Q + "/muhammad-siddiq-al-minshawi-(mujawd)/hafs-an-asim/{s:03d}.mp3",
    "dibirov": W2Q + "/muhammad-dybyrwf/hafs-an-asim/{s:03d}.mp3",
    "mossad": W2Q + "/abdul-rahman-musaad/hafs-an-asim/{s:03d}.mp3",
}
MOSSAD = {11, 15, 17, 25, 32, 49, 67, 73, 78, 87, 88, 93, 94, 95, 100, 101, 107, 112, 113, 114}
DIBIROV = {2, 12, 13, 17, 18, 19, 20, 24, 26, 27, 31, 32, 36, 37, 41, 44, 50, 53, 55, 56, 67, 68, 70, 72, 75, 76, 79, 89}
CC = {"qatami": ("ناصر القطامي", "https://www.youtube.com/@Alqtami"),
      "muaiqly": ("ماهر المعيقلي", "https://www.youtube.com/@almuaiqly10"),
      "luhaydan": ("محمد اللحيدان", "https://www.youtube.com/@Alluhaydan"),
      "sobhi": ("إسلام صبحي", "https://www.youtube.com/@islam_sobhi"),
      "obada": ("محمد عبادة", "https://www.youtube.com/@mohoobada"),
      "alsayed": ("أحمد السيد", "https://www.youtube.com/@alsayyed_ah"),
      "niazi": ("فهد عزيز نيازي", "https://www.youtube.com/@fahadazizniazi"),
      "rizgar": ("رزكار الكردي", "https://www.youtube.com/@rizgarkurdy"),
      "allahony": ("مصطفى اللاهوني", "https://www.youtube.com/@allahony")}
BASMALA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../films/quran_cc/basmala")
# The narrator's «صدق الله العظيم», said softly after every recitation (user rule 2026-12-20).
SADAQA_WAV = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../films/quran_cc/sadaqa.wav")
TEXT_URL = "https://cdn.jsdelivr.net/npm/quran-json@3.1.2/dist/chapters/{s}.json"
CACHE = os.path.expanduser("~/.cache/siyar-quran-w2q")
BASMALA = "بسم الله الرحمن الرحيم"
AR_DIG = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")


def sh(*a, **k):
    return subprocess.run(a, check=True, **k)


def fetch(url, path):
    if not os.path.exists(path) or os.path.getsize(path) < 1000:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        sh("curl", "-sL", "--fail", "-m", "300", "-o", path, url)
    return path


def norm(w):
    w = unicodedata.normalize("NFKD", w)
    w = "".join(c for c in w if not unicodedata.combining(c))
    w = re.sub(r"[ؐ-ًؚ-ٰٟۖ-ۭـ]", "", w)
    w = w.replace("ٱ", "ا").translate(str.maketrans("أإآىةۥۦ", "ااايه  "))
    return re.sub(r"[^ء-ي]", "", w)


def words_of(text):
    return [n for n in (norm(x) for x in text.split()) if n]


_model = None


def transcribe(mp3):
    global _model
    cache = mp3 + ".words.json"
    if os.path.exists(cache):
        return json.load(open(cache))
    from faster_whisper import WhisperModel
    if _model is None:
        _model = WhisperModel("small", device="cpu", compute_type="int8")
    segs, _ = _model.transcribe(mp3, language="ar", word_timestamps=True, beam_size=5,
                                vad_filter=False, condition_on_previous_text=True)
    out = [{"w": norm(w.word), "s": w.start, "e": w.end} for s in segs for w in s.words if norm(w.word)]
    json.dump(out, open(cache, "w"), ensure_ascii=False)
    return out


def span(heard, ref_words, ref_tags, want):
    """Times (start, end) of the reference words whose tag is in `want`."""
    sm = difflib.SequenceMatcher(None, [h["w"] for h in heard], ref_words, autojunk=False)
    hit = []
    for a, b, n in sm.get_matching_blocks():
        for i in range(n):
            if ref_tags[b + i] in want:
                hit.append(heard[a + i])
    if len(hit) < 1:
        return None
    return min(h["s"] for h in hit), max(h["e"] for h in hit), len(hit)


def cut(mp3, t0, t1, out):
    sh("ffmpeg", "-v", "error", "-y", "-ss", f"{max(0, t0):.2f}", "-to", f"{t1:.2f}", "-i", mp3,
       "-af", "afade=t=in:d=0.08,areverse,afade=t=in:d=0.25,areverse", "-ar", "48000", "-ac", "2", out)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--surah", type=int, required=True)
    p.add_argument("--from", dest="a", type=int, required=True)
    p.add_argument("--to", dest="b", type=int)
    p.add_argument("--reciter", required=True, choices=list(CC) + list(RECITERS))
    p.add_argument("--source-mp3", help="CC recitation audio (required for the CC reciters)")
    p.add_argument("--source-url", help="YouTube watch URL of that recitation, for the credits")
    p.add_argument("--basmala-wav", help="Basmala clip of the same reciter (default films/quran_cc/basmala/<reciter>.wav)")
    p.add_argument("--no-basmala", action="store_true")
    p.add_argument("--sadaqa-wav", help="narrator's «صدق الله العظيم» (default films/quran_cc/sadaqa.wav)")
    p.add_argument("--no-sadaqa", action="store_true", help="leave out «صدق الله العظيم» after the verses")
    p.add_argument("--out", required=True)
    p.add_argument("--json")
    p.add_argument("--exact", nargs=2, type=float, metavar=("START", "END"),
                   help="use this hand-checked cut of --source-mp3 (seconds) instead of the whisper match (short verses)")
    p.add_argument("--pad", type=float, default=0.35, help="seconds kept after the last word")
    o = p.parse_args()
    o.b = o.b or o.a
    s = o.surah
    avail = {"dibirov": DIBIROV, "mossad": MOSSAD}.get(o.reciter)
    if avail is not None and s not in avail:
        sys.exit(f"{o.reciter} is only available for surahs {sorted(avail)}; use --reciter minshawi")

    meta = json.loads(subprocess.run(["curl", "-sL", "--fail", TEXT_URL.format(s=s)],
                                     capture_output=True, check=True).stdout)
    verses = {v["id"]: v["text"] for v in meta["verses"]}
    if not (1 <= o.a <= o.b <= len(verses)):
        sys.exit(f"surah {s} has {len(verses)} verses")

    cc = o.reciter in CC
    if cc and not (o.source_mp3 and o.source_url):
        sys.exit("--source-mp3 and --source-url are required for " + o.reciter)
    if cc:   # videos that drew a copyright claim are never used again (films/automation/recitation_blocklist.tsv)
        import re
        bl = next((c for c in (os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../films/automation/recitation_blocklist.tsv"),
                               "/home/user/RMR-OS/films/automation/recitation_blocklist.tsv") if os.path.exists(c)), None)
        if not bl: sys.exit("films/automation/recitation_blocklist.tsv not found: check it by hand before using this source")
        vid = re.search(r"(?:v=|youtu\.be/|shorts/)([A-Za-z0-9_-]{11})", o.source_url)
        rows = [l.rstrip("\n").split("\t") for l in open(bl, encoding="utf-8")][1:]
        if vid and any(r[1:2] == [vid.group(1)] for r in rows):
            sys.exit(f"source video {vid.group(1)} is on recitation_blocklist.tsv (copyright claim): choose another video")
        if any(r[:2] == [o.reciter, "*"] and r[2] in (str(s), "*") for r in rows):
            sys.exit(f"surah {s} is blocked for {o.reciter} on recitation_blocklist.tsv: choose another reciter or verse")
    mp3 = o.source_mp3 if cc else fetch(RECITERS[o.reciter].format(s=s), f"{CACHE}/{o.reciter}/{s:03d}.mp3")
    if o.exact:
        t0, end, n = o.exact[0] + 0.25, o.exact[1], "exact"
    else:
        heard = transcribe(mp3)
        ref, tags = [], []
        if s not in (1, 9):  # recited Basmala at the head of the file
            ref += words_of(BASMALA); tags += [0] * 4
        for i, t in verses.items():
            w = words_of(t); ref += w; tags += [i] * len(w)
        sp = span(heard, ref, tags, set(range(o.a, o.b + 1)))
        if not sp:
            sys.exit("could not locate the verses in the recitation; check the numbers")
        t0, t1, n = sp
        nxt = span(heard, ref, tags, {o.b + 1})
        # end at the pause before the next verse, so an unrecognised last word is never cut off
        end = nxt[0] - 0.15 if nxt and 0 < nxt[0] - t1 < 6 else t1 + o.pad + 0.6
    tmp = o.out + ".tmp"
    os.makedirs(os.path.dirname(os.path.abspath(o.out)), exist_ok=True)
    parts = []

    with_b = not o.no_basmala and s != 9
    basmala_by = o.reciter
    if with_b and cc:
        bw = o.basmala_wav or os.path.join(BASMALA_DIR, o.reciter + ".wav")
        if not os.path.exists(bw):
            # user rule 2026-12-25: a reciter with no recorded Basmala gets the narrator's
            # «بسم الله الرحمن الرحيم» (channel voice), then the recitation starts
            bw = os.path.join(BASMALA_DIR, "narrator.wav"); basmala_by = "narrator"
            print(f"no Basmala recording for {o.reciter}: using the narrator's Basmala ({bw})")
        sh("ffmpeg", "-v", "error", "-y", "-i", bw, "-ar", "48000", "-ac", "2", tmp + ".b.wav")
        parts.append(tmp + ".b.wav")
        sh("ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
           "-t", "0.6", tmp + ".gap.wav")
        parts.append(tmp + ".gap.wav")
    elif with_b:
        if o.reciter in ("dibirov", "mossad"):
            bmp3, bref, btag = mp3, ref, tags      # Basmala at the head of his surah file
        else:
            bmp3 = fetch(RECITERS[o.reciter].format(s=1), f"{CACHE}/{o.reciter}/001.mp3")
            m1 = json.loads(subprocess.run(["curl", "-sL", "--fail", TEXT_URL.format(s=1)],
                                           capture_output=True, check=True).stdout)
            bref, btag = [], []
            for v in m1["verses"]:
                w = words_of(v["text"]); bref += w; btag += [0 if v["id"] == 1 else v["id"]] * len(w)
        bh = transcribe(bmp3)
        bs = span(bh, bref, btag, {0})
        b2 = span(bh, bref, btag, {2})
        if not bs:
            sys.exit("Basmala not found in the recitation")
        bend = b2[0] - 0.15 if b2 and 0 < b2[0] - bs[1] < 4 else bs[1] + 0.6
        cut(bmp3, bs[0] - 0.25, bend, tmp + ".b.wav")
        parts.append(tmp + ".b.wav")
        sh("ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
           "-t", "0.6", tmp + ".gap.wav")
        parts.append(tmp + ".gap.wav")

    cut(mp3, t0 - 0.25, end, tmp + ".v.wav")
    parts.append(tmp + ".v.wav")
    flt = "".join(f"[{i}:a]" for i in range(len(parts))) + f"concat=n={len(parts)}:v=0:a=1,"
    flt += "adelay=400|400,apad=pad_dur=0.4,loudnorm=I=-16:TP=-1.5:LRA=11"
    args = ["ffmpeg", "-v", "error", "-y"]
    for x in parts:
        args += ["-i", x]
    sh(*args, "-filter_complex", flt, "-ar", "48000", "-ac", "2", o.out)
    for x in parts:
        os.remove(x)
    sadaqa_start = None
    if not o.no_sadaqa:   # 0.8 s of silence, then the narrator's «صدق الله العظيم» at its own level
        sw = o.sadaqa_wav or SADAQA_WAV
        if not os.path.exists(sw):
            sys.exit(f"no «صدق الله العظيم» clip at {sw}; pass --sadaqa-wav <repo>/films/quran_cc/sadaqa.wav")
        rec = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                                    "csv=p=0", o.out], capture_output=True, text=True).stdout)
        sadaqa_start = round(rec + 0.8, 3)
        sh("ffmpeg", "-v", "error", "-y", "-i", o.out, "-i", sw, "-filter_complex",
           "[1:a]aresample=48000,aformat=channel_layouts=stereo,adelay=800|800[s];[0:a][s]concat=n=2:v=0:a=1,apad=pad_dur=0.6",
           "-ar", "48000", "-ac", "2", tmp + ".full.wav")
        os.replace(tmp + ".full.wav", o.out)

    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                                "csv=p=0", o.out], capture_output=True, text=True).stdout)
    names = {"minshawi": "محمد صديق المنشاوي", "minshawi-mujawwad": "محمد صديق المنشاوي (مجوّد)",
             "dibirov": "محمد ديبيروف", "mossad": "عبد الرحمن مسعد", **{k: v[0] for k, v in CC.items()}}
    info = {"out": o.out, "duration": round(dur, 2), "surah": s, "surah_name": meta["name"],
            "from": o.a, "to": o.b, "reciter": o.reciter, "reciter_ar": names[o.reciter],
            "basmala": with_b, "basmala_by": basmala_by if with_b else None, "matched_words": n, "sadaqa_start": sadaqa_start,
            "verses": [{"n": i, "text": verses[i]} for i in range(o.a, o.b + 1)],
            "reference": (f"سورة {meta['name']}: {o.a}" + (f"–{o.b}" if o.b > o.a else "")).translate(AR_DIG),
            "source_audio": o.source_url if cc else RECITERS[o.reciter].format(s=s),
            "license": "CC BY (YouTube)" if cc else "way2quran.com",
            "channel_url": CC[o.reciter][1] if cc else None}
    if o.json:
        json.dump(info, open(o.json, "w"), ensure_ascii=False, indent=1)
    print(json.dumps(info, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
