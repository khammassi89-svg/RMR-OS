"""Builds the Flood sound: effects, music and the Saudi narration in one file, public/flood/mix.wav.

  STICKMAN_SCRIPTS=~/.claude/skills/stickman/scripts python3 scripts/gen_flood_audio.py
Event times come from src/Oasis/words.json, the same word timings that drive the picture.
"""
import json, os, sys
from pathlib import Path

sys.path.insert(0, os.environ.get("STICKMAN_SCRIPTS", str(Path.home() / ".claude/skills/stickman/scripts")))
import numpy as np
from audio_kit import Mix, SR, _lp, _bp

ROOT = Path(__file__).resolve().parent.parent
DIR = ROOT / "public" / "flood"
WORDS = json.loads((ROOT / "src" / "Flood" / "words.json").read_text())
if (ROOT / "out").is_dir():
    os.chdir(ROOT / "out")

VO = [0.4]
for p in WORDS[:-1]:
    VO.append(VO[-1] + p["duration"] + 0.45)
END = VO[-1] + WORDS[-1]["duration"] + 2.6


def at(part, w, n=1):
    seen = 0
    for x in WORDS[part - 1]["words"]:
        if x["w"].strip("،.؟").startswith(w):
            seen += 1
            if seen == n:
                return VO[part - 1] + x["s"]
    raise KeyError(w)


m = Mix(END, seed=43)


def tone(t, f, d=0.25, g=0.1, pan=0.0, decay=6.0, f2=None):
    n = int(d * SR); k = np.arange(n) / SR
    fr = np.full(n, f) if f2 is None else np.linspace(f, f2, n)
    m.put(t, np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-k * decay) * np.minimum(1, k / 0.004), g, pan, 0.2)


def chirp(t, pan):
    for q in range(3):
        tone(t + q * 0.09, 3200 + 300 * q, 0.07, 0.035, pan, 20, 4200)


def trickle(a, b, g=0.05):
    n = int((b - a) * SR)
    s = _bp(m.noise(n), 1800, 5200) * (0.6 + 0.4 * np.sin(np.arange(n) / SR * 23)) * np.minimum(1, np.minimum(np.arange(n), n - 1 - np.arange(n)) / (0.3 * SR))
    m.put(a, s, g, -0.2, 0.15)


def dig(t, pan=0.0):
    m.sfx(f"footstep-concrete-00{int(t * 31) % 5}", t, 0.55, 1400, 0.3, pan, 0.2)
    m.nb(t + 0.05, 200, 1200, 0.25, 0.01, 0.2, 0.12, pan)


# beds and music: a calm valley, then rain far away and the rushing flood
m.wind_bed([(0, 0.3), (at(4, "هدير"), 0.6), (END, 0.4)])
m.air_bed([(0, 0.6), (END, 0.6)])
sub = Mix(END + 1.5, seed=9); sub.music(mood="tense", bpm=84, gain=0.75)
m.mus = [sub.mus[c][: m.N] for c in range(2)]


def thunder(t, g=0.18):
    n = int(2.6 * SR); x = np.arange(n) / SR
    m.put(t, _lp(m.noise(n), 260) * np.exp(-x * 1.4) * np.minimum(1, x / 0.05), g, -0.6, 0.5)


def water(a, b, g, lo=200, hi=2500):
    n = int((b - a) * SR); x = np.arange(n)
    env = np.minimum(1, np.minimum(x, n - 1 - x) / (1.0 * SR))
    m.put(a, _bp(m.noise(n), lo, hi) * env * (0.8 + 0.2 * np.sin(x / SR * 3)), g, -0.1, 0.2)


thunder(at(1, "وبرق"), 0.16)
thunder(at(2, "المطر") + 0.5, 0.12)
water(at(2, "المطر"), at(3, "فأول"), 0.03, 2000, 7000)  # far rain
# 3 packing up
for i in range(5):
    m.cloth(at(3, "تشيل") + i * 0.14, 0, 0.12)
for t in np.arange(at(3, "وتطلع"), at(3, "وتطلع") + 1.4, 0.3):
    m.step(t, 0.3, 0.12, "concrete")
# 4 the roar, then the flood stays loud
water(at(4, "هدير") - 0.3, at(5, "وأخطر") + 1, 0.12, 60, 900)
water(at(4, "هذي") - 0.4, at(8, "يهدى") + 2.5, 0.14, 150, 3000)
water(at(8, "يهدى") + 1, END, 0.05, 300, 3000)
thunder(at(4, "هذي"), 0.1)
# 5 the car drives in and is lifted
m.sfx("impactmetal-heavy-001", at(5, "يرفع"), 0.7, 1800, 0.25, 0.2, 0.3)
m.whoosh(at(5, "ويسحبها"), 0.3, 1.2, 0.3)
# 6 seatbelt, window, roof
m.sfx("impactmetal-light-002", at(6, "الحزام"), 1.2, 4000, 0.15, 0.3, 0.2)
m.sfx("creak2", at(6, "الشباك"), 1.3, 3000, 0.12, 0.3, 0.2)
m.sfx("impactmetal-medium-003", at(6, "السقف"), 0.9, 2400, 0.2, 0.3, 0.3)
# 7 the fall
m.sfx("impactsoft-heavy-000", at(7, "الأرض"), 0.8, 1800, 0.3, -0.2, 0.3)
m.splash(at(7, "الأرض"), -0.2, 0.5)
# 8 the call
for q in range(3):
    tone(at(8, "وتتصل") + q * 0.6, 440, 0.3, 0.04, 0.3, 4)
# 9 the end
m.sfx("impactbell-heavy-000", at(9, "مبروك"), 0.8, 3200, 0.3, 0, 0.5)
tone(at(9, "برأيك"), 880, 0.4, 0.06, 0, 6); tone(at(9, "برأيك") + 0.12, 1175, 0.6, 0.06, 0, 5)

for i in range(len(WORDS)):
    m.voice(str(DIR / f"vo{i + 1}.wav"), at=VO[i], gain_db=-2.0)
m.write(str(DIR / "mix.wav"))
print("wrote", DIR / "mix.wav", round(END, 2), "s")
