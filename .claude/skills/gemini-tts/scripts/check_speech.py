#!/usr/bin/env python3
"""Transcribe audio files with Whisper (faster-whisper, local), so the words can be checked without listening.

usage: python3 -I check_speech.py [--lang ar] [--words] file.wav [file2.wav ...]
Installs faster-whisper on first use. Downloads the "small" model once (about 500 MB).
--words prints the start time of every word, for placing events on the picture.
"""
import argparse, subprocess, sys

try:
    from faster_whisper import WhisperModel
except ImportError:
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "faster-whisper"], check=True)
    from faster_whisper import WhisperModel
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("files", nargs="+")
ap.add_argument("--lang", default=None)
ap.add_argument("--words", action="store_true")
o = ap.parse_args()
m = WhisperModel("small", device="cpu", compute_type="int8")
for f in o.files:
    # decode with ffmpeg ourselves: some PyAV versions break faster-whisper's own decoder
    a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ar", "16000", "-ac", "1", "-f", "f32le", "-"],
                                     capture_output=True, check=True).stdout, np.float32)
    segs, info = m.transcribe(a, language=o.lang, word_timestamps=o.words)
    print(f"== {f} ({info.language})")
    for s in segs:
        if o.words:
            print("  " + " ".join(f"{w.word.strip()}@{w.start:.1f}" for w in s.words))
        else:
            print(f"  {s.start:5.1f}-{s.end:5.1f} {s.text.strip()}")
