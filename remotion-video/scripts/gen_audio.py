"""Builds the WolfTale sound: one WAV per scene in public/audio, with music and effects timed to the picture.

Uses the stickman skill's sound kit (CC0 Kenney recordings plus code-made beds and music):
  STICKMAN_SCRIPTS=~/.claude/skills/stickman/scripts python3 scripts/gen_audio.py
The WAVs are committed, so rendering the video does not need this script or the skill.
"""
import os, sys
from pathlib import Path

sys.path.insert(0, os.environ.get("STICKMAN_SCRIPTS", str(Path.home() / ".claude/skills/stickman/scripts")))
import numpy as np
from audio_kit import Mix, SR, _lp, _bp

FPS = 30
OUT = Path(__file__).resolve().parent.parent / "public" / "audio"
os.chdir(Path(__file__).resolve().parent.parent / "out") if (Path(__file__).resolve().parent.parent / "out").is_dir() else None  # keep the sound kit cache out of the project root
OUT.mkdir(parents=True, exist_ok=True)


def bezier(x1, y1, x2, y2):
    """Same curve as Remotion's Easing.bezier."""
    def f(x):
        lo, hi = 0.0, 1.0
        for _ in range(40):
            u = (lo + hi) / 2
            bx = 3 * (1 - u) ** 2 * u * x1 + 3 * (1 - u) * u ** 2 * x2 + u ** 3
            lo, hi = (u, hi) if bx < x else (lo, u)
        return 3 * (1 - u) ** 2 * u * y1 + 3 * (1 - u) * u ** 2 * y2 + u ** 3
    return f


def interp(frame, a, b, v0, v1, ease=None):
    u = min(1, max(0, (frame - a) / (b - a)))
    return v0 + (v1 - v0) * (ease(u) if ease else u)


def plants(phase_of, f0, f1, active=lambda f: True):
    """Seconds where a walk cycle puts a foot down: each half cycle of the leg swing."""
    out, prev = [], None
    for f in range(f0, f1):
        i = int(np.floor(phase_of(f) / np.pi))
        if prev is not None and i != prev and active(f):
            out.append(f / FPS)
        prev = i
    return out


def music_part(m, mood, t0, t1, gain=1.0, bpm=72):
    """Code-made music laid in only between t0 and t1, with soft edges."""
    sub = Mix(t1 - t0 + 1.5, seed=3)
    sub.music(mood=mood, bpm=bpm, gain=gain)
    n = int((t1 - t0) * SR)
    env = np.minimum(1, np.minimum(np.arange(n), n - 1 - np.arange(n)) / (0.8 * SR))
    i = int(t0 * SR)
    j = min(m.N, i + n)
    for ch in range(2):
        m.mus[ch][i:j] += sub.mus[ch][: j - i] * env[: j - i]


def howl(m, t, d=1.5, g=0.3, pan=0.4, top=620):
    n = int(d * SR); tt = np.arange(n) / SR; u = tt / d
    f = 330 + (top - 330) * np.sin(np.clip(u * 1.3, 0, 1) * np.pi / 2) - 140 * np.clip((u - 0.72) / 0.28, 0, 1) + 7 * np.sin(2 * np.pi * 5.5 * tt)
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph)
    env = np.clip(u / 0.15, 0, 1) * np.clip((1 - u) / 0.3, 0, 1) ** 1.3
    m.put(t, _lp(s * env, 2600), g, pan, 0.6)


def yip(m, t, g=0.12, pan=0.2, f0=1100):
    n = int(0.15 * SR); tt = np.arange(n) / SR
    s = np.sin(2 * np.pi * np.cumsum(f0 - 2600 * tt) / SR) * np.exp(-tt * 20)
    m.put(t, s, g, pan, 0.3)


def whimper(m, t, g=0.1, pan=0.2):
    n = int(0.55 * SR); tt = np.arange(n) / SR
    f = 900 + 250 * np.sin(tt * 9) - 300 * tt
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / 0.55) ** 2
    m.put(t, _lp(s, 2200), g, pan, 0.35)


def bird(m, t, g=0.05, pan=-0.5):
    for k in range(3):
        n = int(0.07 * SR); tt = np.arange(n) / SR
        s = np.sin(2 * np.pi * np.cumsum(3200 + 1400 * np.sin(tt * 90)) / SR) * np.sin(np.pi * tt / 0.07)
        m.put(t + k * 0.11, s, g, pan, 0.2)


def grass(m, t, g=0.18, pan=0.0, pitch=0.85):
    m.sfx(f"footstep-grass-00{int(t * 97) % 5}", t - 0.03, pitch, 2600, g, pan, 0.2)


def snowstep(m, t, g=0.2, pan=0.0):
    m.sfx(f"footstep-grass-00{int(t * 89) % 5}", t - 0.03, 0.62, 1500, g * 0.8, pan, 0.3)
    m.nb(t - 0.03, 900, 4200, 0.12, 0.01, 0.09, g * 0.25, pan)


def creak(m, t, g=0.35, pan=0.3):
    m.sfx("creak3", t, 0.55, 1800, g, pan, 0.4)
    m.sfx("creak1", t + 0.45, 0.5, 1600, g * 0.7, pan, 0.4)


# ---------------- Title (120 frames) ----------------
m = Mix(120 / FPS, seed=1)
m.wind_bed([(0, 0.25), (4, 0.3)])
m.drone([(0, 0.2), (2, 0.35), (4, 0.25)])
howl(m, 30 / FPS, d=2.3, g=0.32, pan=0.35)
music_part(m, "sad", 0, 4, gain=0.8)
m.write(str(OUT / "title.wav"))

# ---------------- Meet (390 frames) ----------------
D = 390 / FPS
m = Mix(D, seed=2)
m.air_bed([(0, 0.6), (D, 0.6)])
m.wind_bed([(0, 0.12), (D, 0.12)])
for t, p in ((0.6, -0.6), (2.4, 0.5), (5.1, -0.3), (11.2, 0.6)):
    bird(m, t, 0.045, p)
ease_walk = bezier(0.3, 0, 0.4, 1)
boy_x = lambda f: interp(f, 0, 110, 260, 905, ease_walk)
for t in plants(lambda f: boy_x(f) / 34, 0, 116, lambda f: f < 112):
    grass(m, t, 0.2, (boy_x(t * FPS) - 960) / 1200)
whimper(m, 108 / FPS, 0.09, 0.2)
whimper(m, 160 / FPS, 0.08, 0.2)
creak(m, 216 / FPS, 0.4, 0.15)
m.sfx("cloth2", 208 / FPS, 0.8, 2400, 0.12, -0.1, 0.2)
m.sfx("impactsoft-medium-001", 262 / FPS, 0.7, 1200, 0.18, 0.2, 0.3)
m.sfx("cloth3", 292 / FPS, 0.9, 2600, 0.12, 0.2, 0.2)
yip(m, 304 / FPS, 0.11, 0.2)
yip(m, 320 / FPS, 0.09, 0.15, 1250)
pup_x = lambda f: interp(f, 316, 348, 1150, 1080, ease_walk)
for t in plants(lambda f: pup_x(f) / 24, 314, 350):
    grass(m, t, 0.07, 0.15, 1.2)
music_part(m, "sad", 0, 7.4, gain=0.55)
music_part(m, "warm", 9.0, D, gain=0.9)
m.write(str(OUT / "meet.wav"))

# ---------------- Friends (240 frames) ----------------
D = 240 / FPS
m = Mix(D, seed=4)
m.air_bed([(0, 0.5), (D, 0.5)])
m.wind_bed([(0, 0.22), (D, 0.22)])
hop = lambda f: 120 < f < 154
for t in plants(lambda f: f * 14 / 30, 0, 240, lambda f: not hop(f)):
    grass(m, t, 0.17, -0.2, 0.95)
for t in plants(lambda f: f * 0.42 * 2, 0, 240):
    grass(m, t, 0.06, 0.25, 1.25)
m.whoosh(120 / FPS, -0.2, 0.7, 0.18)
m.sfx("impactsoft-medium-002", 154 / FPS, 0.8, 1500, 0.3, -0.2, 0.25)
yip(m, 64 / FPS, 0.1, 0.25)
yip(m, 160 / FPS, 0.1, 0.25, 1200)
bird(m, 3.2, 0.035, 0.6)
music_part(m, "hopeful", 0, D, gain=1.1, bpm=96)
m.write(str(OUT / "friends.wav"))

# ---------------- Storm (375 frames) ----------------
D = 375 / FPS
m = Mix(D, seed=5)
m.wind_bed([(0, 1.0), (7.5, 1.0), (9.5, 0.7), (D, 0.6)])
m.drone([(0, 0.3), (4.8, 0.55), (7, 0.4), (8.5, 0.1), (D, 0)])
for k in range(5):
    m.sfx("cloth1", 0.4 + k * 0.9, 0.7, 2000, 0.05, -0.2, 0.2)
m.heart(3.8, 0.3); m.heart(4.25, 0.3); m.heart(4.8, 0.28); m.heart(5.25, 0.26)
m.nb(152 / FPS, 70, 240, 1.1, 0.3, 0.6, 0.12, 0.5)
ease_storm = bezier(0.4, 0, 0.6, 1)
wolf_in = lambda f: interp(f, 182, 236, 1720, 1000, bezier(0.2, 0, 0.4, 1))
for t in plants(lambda f: wolf_in(f) / 26 * 2, 182, 238):
    snowstep(m, t, 0.1, 0.5)
yip(m, 232 / FPS, 0.06, 0.1, 800)
boy_x = lambda f: interp(f, 250, 374, 700, 1480, ease_storm)
for t in plants(lambda f: boy_x(f) / 32, 250, 374):
    snowstep(m, t, 0.2, -0.15)
wolf_out = lambda f: interp(f, 242, 374, 1000, 1820, ease_storm)
for t in plants(lambda f: wolf_out(f) / 26 * 2, 242, 374):
    snowstep(m, t, 0.08, 0.3)
music_part(m, "tense", 0, 7.9, gain=0.8)
music_part(m, "warm", 8.0, D, gain=0.85)
m.write(str(OUT / "storm.wav"))

# ---------------- End (290 frames) ----------------
D = 290 / FPS
m = Mix(D, seed=6)
m.wind_bed([(0, 0.3), (D, 0.25)])
howl(m, 42 / FPS, d=3.2, g=0.3, pan=0.5, top=700)
m.sfx("cloth4", 200 / FPS, 0.9, 2600, 0.08, -0.4, 0.2)
music_part(m, "warm", 0, D, gain=1.0)
m.write(str(OUT / "end.wav"))
print("written to", OUT)
