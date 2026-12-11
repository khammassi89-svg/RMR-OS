"""Builds the Oasis sound: effects, music and the Saudi narration in one file, public/oasis/mix.wav.

  STICKMAN_SCRIPTS=~/.claude/skills/stickman/scripts python3 scripts/gen_oasis_audio.py
Event times come from src/Oasis/words.json, the same word timings that drive the picture.
"""
import json, os, sys
from pathlib import Path

sys.path.insert(0, os.environ.get("STICKMAN_SCRIPTS", str(Path.home() / ".claude/skills/stickman/scripts")))
import numpy as np
from audio_kit import Mix, SR, _lp, _bp

ROOT = Path(__file__).resolve().parent.parent
DIR = ROOT / "public" / "oasis"
WORDS = json.loads((ROOT / "src" / "Oasis" / "words.json").read_text())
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


m = Mix(END, seed=21)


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


# beds and music
m.wind_bed([(0, 0.35), (at(5, "هبت") - 0.3, 0.35), (at(5, "عاصفة"), 1.2), (at(5, "والرمل"), 1.0), (at(6, "النخل"), 0.35), (END, 0.3)])
m.air_bed([(0, 0.8), (END, 0.8)])
sub = Mix(END + 1.5, seed=4); sub.music(mood="warm", bpm=84, gain=0.9)
m.mus = [sub.mus[c][: m.N] for c in range(2)]

# 1 digging the well
for t in np.arange(at(1, "فتحفر"), VO[1] - 0.4, 0.42):
    dig(t, -0.2)
m.splash(at(1, "الماي"), -0.2, 0.6)
# 2 hand bucket, pulley, camel
for t in np.arange(at(2, "تسحب"), at(2, "فتربط"), 0.7):
    m.sfx("creak1", t, 1.1, 2500, 0.08, -0.3, 0.3)
m.sfx("impactwood-medium-001", at(2, "بكرة"), 0.9, 2400, 0.25, -0.3, 0.3)
for t in np.arange(at(2, "يمشي"), VO[2] + 6, 0.55):
    m.step(t, -0.4, 0.12, "grass")
for t in np.arange(at(2, "يمشي") + 0.3, VO[3], 1.8):
    m.sfx("creak3", t, 0.8, 1800, 0.06, -0.3, 0.3)
# 3 channels and water
for t in np.arange(at(3, "فتحفر"), at(3, "البير") + 0.6, 0.45):
    dig(t, 0.1)
m.sfx("impactsoft-medium-001", at(3, "حوض"), 1.0, 2000, 0.2, 0, 0.3)
trickle(at(3, "والماي"), VO[3] + 3, 0.06)
# 4 planting and growth
for i in range(4):
    m.sfx("impactsoft-medium-001", at(4, "وتغرسها") + i * 0.22, 1.1, 1800, 0.18, -0.2 + 0.15 * i, 0.3)
m.whoosh(at(4, "وبعد"), 0, 1.6, 0.35)
tone(at(4, "بستان"), 523, 1.0, 0.07, -0.2, 3); tone(at(4, "بستان") + 0.15, 784, 1.2, 0.07, 0.2, 3)
# 5 storm and the frond fence
m.whoosh(at(5, "هبت") - 0.2, 0.6, 1.8, 0.45)
for i in range(14):
    m.sfx("impactwood-medium-001", at(5, "حاجز") + i * 0.09, 1.1 + 0.03 * i, 2600, 0.1, 0.7, 0.2)
# 6 climbing and pollen
for t in np.arange(at(6, "فتطلع"), at(6, "فتطلع") + 1.2, 0.3):
    m.cloth(t, -0.2, 0.1)
for q in range(6):
    tone(at(6, "وتحطه") + q * 0.12, 1568 + 200 * q, 0.5, 0.04, -0.3 + 0.1 * q, 6)
# 7 birds and bags
for q in range(10):
    chirp(at(7, "الطيور") + q * 0.35, -0.6 + 0.12 * q)
for i in range(5):
    m.cloth(at(7, "بأكياس") - 0.3 + i * 0.12, 0.1 * i, 0.12)
m.whoosh(at(7, "والطير"), 0.5, 1.0, 0.25)
for q in range(4):
    chirp(at(7, "والطير") + q * 0.2, 0.6)
# 8 drying, the store room, the dibs
m.sfx("dropleather", at(8, "تنشر"), 0.9, 2400, 0.2, 0.2, 0.3)
m.sfx("impactwood-heavy-000", at(8, "غرفة"), 0.8, 2000, 0.3, -0.3, 0.35)
for q in range(6):
    tone(at(8, "والدبس") + q * 0.25, 420 - 15 * q, 0.15, 0.05, -0.2, 18, 300)
# 9 the end
m.sfx("impactbell-heavy-000", at(9, "مبروك"), 0.8, 3200, 0.3, 0, 0.5)
tone(at(9, "برأيك"), 880, 0.4, 0.06, 0, 6); tone(at(9, "برأيك") + 0.12, 1175, 0.6, 0.06, 0, 5)

for i in range(len(WORDS)):
    m.voice(str(DIR / f"vo{i + 1}.wav"), at=VO[i], gain_db=-2.0)
m.write(str(DIR / "mix.wav"))
print("wrote", DIR / "mix.wav", round(END, 2), "s")
