"""Builds the Sand sound: effects, music and the Saudi narration in one file, public/sand/mix.wav.

  STICKMAN_SCRIPTS=~/.claude/skills/stickman/scripts python3 scripts/gen_sand_audio.py
Event times come from src/Oasis/words.json, the same word timings that drive the picture.
"""
import json, os, sys
from pathlib import Path

sys.path.insert(0, os.environ.get("STICKMAN_SCRIPTS", str(Path.home() / ".claude/skills/stickman/scripts")))
import numpy as np
from audio_kit import Mix, SR, _lp, _bp

ROOT = Path(__file__).resolve().parent.parent
DIR = ROOT / "public" / "sand"
WORDS = json.loads((ROOT / "src" / "Sand" / "words.json").read_text())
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


m = Mix(END, seed=41)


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


# beds and music: wind over the dunes, warm adventurous music
m.wind_bed([(0, 0.5), (END, 0.5)])
m.air_bed([(0, 0.6), (END, 0.6)])
sub = Mix(END + 1.5, seed=8); sub.music(mood="warm", bpm=88, gain=0.8)
m.mus = [sub.mus[c][: m.N] for c in range(2)]


def engine(a, b, f0=70, g=0.07, rev=False):
    n = int((b - a) * SR); x = np.arange(n) / SR
    f = f0 * (1 + (0.6 if rev else 0.1) * (0.5 + 0.5 * np.sin(x * (14 if rev else 2))))
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.5 * np.sin(4 * np.pi * np.cumsum(f) / SR)
    s = _lp(s + 0.3 * m.noise(n), 900) * np.minimum(1, np.minimum(x, x[::-1]) / 0.3)
    m.put(a, s, g, 0, 0.1)


def spray(a, b, g=0.06):
    n = int((b - a) * SR)
    s = _bp(m.noise(n), 1500, 6000) * (0.6 + 0.4 * np.abs(np.sin(np.arange(n) / SR * 30)))
    m.put(a, s * np.minimum(1, np.minimum(np.arange(n), n - 1 - np.arange(n)) / (0.2 * SR)), g, -0.3, 0.15)


engine(0.0, at(1, "وقفت"), 75, 0.08)
engine(at(1, "وقفت"), at(2, "فتوقف"), 95, 0.09, rev=True)
spray(at(1, "وقفت"), at(2, "فتوقف"))
m.sfx("dooropen-2", at(2, "وتنزل", 2), 1.0, 3000, 0.25, -0.2, 0.3)
m.sfx("doorclose-2", at(2, "وتنزل", 2) + 0.6, 1.0, 3000, 0.25, -0.2, 0.3)
# 3 air out of the tyres
n = int((at(3, "لينة") + 0.6 - at(3, "تنقص")) * SR)
m.put(at(3, "تنقص"), _bp(m.noise(n), 3000, 9000) * np.minimum(1, np.arange(n) / (0.05 * SR)), 0.05, 0.4, 0.1)
# 4 digging by hand, boards
for t in np.arange(at(4, "فتحفر"), at(4, "وتحط"), 0.25):
    m.nb(t, 600, 3000, 0.14, 0.005, 0.12, 0.12, 0.2)
for w in ["ألواح", "فرش", "جريد"]:
    m.sfx("impactplank-medium-002", at(4, w), 1.0, 2400, 0.25, 0.1, 0.25)
# 5 driving out slowly
engine(at(5, "وتمشي"), at(5, "صلبة") + 0.6, 60, 0.08)
m.whoosh(at(5, "صلبة"), 0.4, 1.0, 0.25)
tone(at(5, "صلبة") + 0.2, 523, 0.8, 0.06, 0, 4); tone(at(5, "صلبة") + 0.35, 784, 1.0, 0.06, 0, 4)
# 6 shade cloth
for i in range(4):
    m.cloth(at(6, "فتسوي") + i * 0.15, -0.3, 0.12)
m.sfx("impactwood-medium-001", at(6, "ظل"), 1.0, 2400, 0.2, -0.3, 0.25)
# 7 drinking, heat
for q in range(3):
    tone(at(7, "تشرب") + q * 0.25, 260, 0.15, 0.05, 0, 16, 200)
# 8 the plane, the mirror, the hood
n = int(5 * SR); x = np.arange(n) / SR
m.put(at(8, "وإذا") - 0.3, _lp(m.noise(n), 600) * np.sin(np.pi * x / 5) ** 2, 0.12, 0.3, 0.1)
for q in range(4):
    tone(at(8, "وتعكس") + q * 0.3, 2400, 0.12, 0.04, -0.2, 12, 3200)
m.sfx("impactmetal-medium-002", at(8, "كبوت"), 0.9, 3000, 0.25, 0.4, 0.3)
# 9 the end
m.sfx("impactbell-heavy-000", at(9, "مبروك"), 0.8, 3200, 0.3, 0, 0.5)
tone(at(9, "برأيك"), 880, 0.4, 0.06, 0, 6); tone(at(9, "برأيك") + 0.12, 1175, 0.6, 0.06, 0, 5)

for i in range(len(WORDS)):
    m.voice(str(DIR / f"vo{i + 1}.wav"), at=VO[i], gain_db=-2.0)
m.write(str(DIR / "mix.wav"))
print("wrote", DIR / "mix.wav", round(END, 2), "s")
