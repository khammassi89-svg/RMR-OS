"""Builds the GroundStop sound: effects, music and the Saudi narration in one file, public/groundstop/mix.wav.

Uses the stickman skill's sound kit (CC0 Kenney recordings plus code-made beds and music):
  STICKMAN_SCRIPTS=~/.claude/skills/stickman/scripts python3 scripts/gen_groundstop_audio.py
The narration parts vo1..vo6.wav come from the gemini-tts skill. Times match src/GroundStop/timing.ts
and the frame numbers in src/GroundStop/Scenes.tsx.
"""
import os, sys
from pathlib import Path

sys.path.insert(0, os.environ.get("STICKMAN_SCRIPTS", str(Path.home() / ".claude/skills/stickman/scripts")))
import numpy as np
from audio_kit import Mix, SR, _lp, _bp

ROOT = Path(__file__).resolve().parent.parent
DIR = ROOT / "public" / "groundstop"
if (ROOT / "out").is_dir():
    os.chdir(ROOT / "out")  # keep the sound kit cache out of the project root

S = [0, 4, 19, 34, 49.5, 64.5, 79.5, 94]
VO = 0.3
at = lambda scene, frame: S[scene] + frame / 30

m = Mix(S[-1], seed=11)


def tone(t, f, d=0.25, g=0.12, pan=0.0, decay=6.0, f2=None):
    n = int(d * SR); k = np.arange(n) / SR
    fr = np.full(n, f) if f2 is None else np.linspace(f, f2, n)
    s = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-k * decay) * np.minimum(1, k / 0.004)
    m.put(t, s, g, pan, 0.2)


def chime(t, g=0.1):  # cabin "ding dong"
    tone(t, 988, 1.2, g, -0.2, 3.5); tone(t + 0.45, 784, 1.4, g, 0.2, 3.0)


def static(a, b, g=0.06, seed=1):
    r = np.random.default_rng(seed); t = a
    while t < b:
        d = 0.03 + r.random() * 0.12
        m.nb(t, 1500, 7000, d, 0.002, 0.01, g * (0.5 + r.random()), r.random() * 1.2 - 0.6)
        t += d + r.random() * 0.18


# beds and music
m.drone([(0, 0), (2, 0.6), (60, 0.9), (64.5, 0.3), (79, 0.2), (92, 0.4), (94, 0)])
m.air_bed([(0, 0.6), (94, 0.6)])
for mood, a, b, g, bpm in [("tense", 1.5, 64.5, 0.85, 70), ("hopeful", 64.5, 94, 0.9, 76)]:
    sub = Mix(b - a + 1.5, seed=3); sub.music(mood=mood, bpm=bpm, gain=g)
    n = int((b - a) * SR); env = np.minimum(1, np.minimum(np.arange(n), n - 1 - np.arange(n)) / (0.8 * SR)); i = int(a * SR); j = min(m.N, i + n)
    for ch in range(2):
        m.mus[ch][i:j] += sub.mus[ch][: j - i] * env[: j - i]

# 0 title
m.whoosh(0.3, -0.6, 1.6, 0.35)
m.sfx("impactsoft-heavy-000", at(0, 18), 0.7, 1500, 0.35, 0, 0.4)

# 1 radar: a ping each turn of the beam, then glitches and broken radio
for k in range(4):
    tone(S[1] + k * 4, 1320, 0.6, 0.08, -0.3, 7)
static(at(1, 276), S[2] - 0.3, 0.05, 1)
for t in np.arange(at(1, 348), S[2] - 0.6, 0.7):
    tone(t, 620, 0.12, 0.05, 0.3, 2, 380)

# 2 departures board: flaps, the stamp, an alarm, the medical flight leaves
for i in range(8):
    t = at(2, 102 + 7 * i)
    for q in range(5):
        m.sfx("metalclick", t - 0.13 + q * 0.03, 1.4 + 0.1 * q, 5200, 0.07, 0.3 - 0.08 * i, 0.15)
m.sfx("impactmetal-heavy-000", at(2, 132), 0.8, 2600, 0.6, 0.15, 0.4)
for k in range(4):
    tone(at(2, 136) + k * 0.5, 880 if k % 2 == 0 else 660, 0.45, 0.07, 0, 1.5)
tone(at(2, 279), 660, 0.5, 0.08, 0.2, 4); tone(at(2, 279) + 0.15, 990, 0.7, 0.08, 0.2, 4)
m.engine_pass(at(2, 292), 4.5, -0.2, 0.9, 0.12)

# 3 cabin: engines idling, two chimes before the captain speaks, the taxi back to the gate
m.street_bed([(S[3], 0), (S[3] + 1, 0.8), (S[4] - 1, 0.8), (S[4], 0)])
m.engine_pass(at(3, 20), 4.0, 0.3, 0.6, 0.08)
chime(at(3, 186)); chime(at(3, 326))
m.engine_pass(at(3, 390), 3.5, 0.6, -0.6, 0.13)

# 4 stranded: crowd, counters, the apron filling up
m.crowd(S[4] + 0.2, S[5] - 0.2, 0.08)
for t in np.arange(at(4, 12), at(4, 140), 0.09):
    m.tick(t, 0.03, -0.4)
for t in np.arange(at(4, 162), at(4, 250), 0.08):
    m.tick(t, 0.035, -0.2)
for i in range(24):
    m.sfx("impactsoft-medium-001", at(4, 276 + 4 * i), 1.2, 2000, 0.06, 0.5, 0.2)
m.sfx("impactmetal-medium-000", at(4, 380), 0.7, 2400, 0.4, 0.4, 0.35)

# 5 cause: the stop is lifted, data floods the old gear, it overheats, the all-clear
tone(at(5, 8), 523, 0.9, 0.08, -0.2, 3); tone(at(5, 8) + 0.18, 784, 1.1, 0.08, 0.2, 3)
r = np.random.default_rng(5)
t = at(5, 93)
while t < at(5, 318):
    tone(t, 1800 + r.random() * 1600, 0.04, 0.025, 0.4 - r.random() * 0.8, 30)
    t += max(0.025, 0.16 - (t - at(5, 93)) * 0.02)
n = int(4.0 * SR); k = np.arange(n) / SR
rise = np.sin(2 * np.pi * np.cumsum(np.linspace(120, 420, n)) / SR) * np.minimum(1, k / 2.5) * np.minimum(1, (4 - k) / 0.3)
m.put(at(5, 200), _lp(rise, 2000), 0.07, 0.4, 0.2)
for k2 in range(5):
    tone(at(5, 260) + k2 * 0.33, 1000, 0.18, 0.06, 0.4, 3)
m.sfx("impactsoft-heavy-000", at(5, 324), 0.9, 1800, 0.3, 0, 0.35)
tone(at(5, 326), 659, 1.0, 0.07, 0, 3); tone(at(5, 330), 880, 1.2, 0.07, 0, 3)

# 6 the bill and the closing card
m.sfx("impactsoft-heavy-000", at(6, 160), 0.75, 1600, 0.3, 0, 0.35)
for t in np.arange(at(6, 160), at(6, 268), 0.1):
    m.tick(t, 0.03, 0.2)
m.whoosh(at(6, 306), 0, 1.0, 0.3)
m.sfx("impactbell-heavy-000", at(6, 318), 0.6, 3000, 0.35, 0, 0.5)

# narration (gemini-tts, Charon), one part per scene
for i in range(1, 7):
    m.voice(str(DIR / f"vo{i}.wav"), at=S[i] + VO, gain_db=-2.0)

m.write(str(DIR / "mix.wav"))
print("wrote", DIR / "mix.wav")
