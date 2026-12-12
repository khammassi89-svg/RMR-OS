"""Builds the Hyena sound: effects, music and the Saudi narration in one file, public/hyena/mix.wav.

  STICKMAN_SCRIPTS=~/.claude/skills/stickman/scripts python3 scripts/gen_hyena_audio.py
Event times come from src/Oasis/words.json, the same word timings that drive the picture.
"""
import json, os, sys
from pathlib import Path

sys.path.insert(0, os.environ.get("STICKMAN_SCRIPTS", str(Path.home() / ".claude/skills/stickman/scripts")))
import numpy as np
from audio_kit import Mix, SR, _lp, _bp

ROOT = Path(__file__).resolve().parent.parent
DIR = ROOT / "public" / "hyena"
WORDS = json.loads((ROOT / "src" / "Hyena" / "words.json").read_text())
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


m = Mix(END, seed=33)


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


# beds and music: a still night, crickets, low tense music
m.wind_bed([(0, 0.25), (END, 0.25)])
m.air_bed([(0, 0.6), (END, 0.6)])
sub = Mix(END + 1.5, seed=7); sub.music(mood="tense", bpm=78, gain=0.75)
m.mus = [sub.mus[c][: m.N] for c in range(2)]
for t in np.arange(0.2, END - 1, 0.9):  # crickets
    for q in range(3):
        tone(t + q * 0.05 + (t * 7 % 0.3), 4600, 0.03, 0.012, 0.5 if int(t) % 2 else -0.5, 40)


def howl(t, pan=-0.6, g=0.06):
    # the striped hyena is mostly quiet; a short rising cackle-whine sells the threat
    for q in range(5):
        tone(t + q * 0.13, 520 + 60 * q, 0.12, g, pan, 10, 760 + 70 * q)


def bark(t, pan=0.2):
    m.nb(t, 300, 1600, 0.12, 0.005, 0.08, 0.35, pan)
    tone(t, 420, 0.12, 0.08, pan, 18, 300)


def steps(a, b, gap, pan, g=0.1, surf="grass"):
    for t in np.arange(a, b, gap):
        m.step(t, pan, g, surf)


# 1 the sound behind the hill, the sheep taken
howl(at(1, "صوت"))
howl(at(1, "التل") + 0.2, -0.7, 0.05)
m.whoosh(at(1, "خطف") - 0.2, -0.3, 0.8, 0.4)
m.sfx("impactsoft-heavy-000", at(1, "خطف") + 0.5, 1.0, 1800, 0.35, -0.3, 0.25)
tone(at(1, "خطف") + 0.55, 900, 0.3, 0.05, -0.2, 8, 600)
steps(at(1, "خطف") + 0.6, at(1, "خروف") + 1.2, 0.18, -0.6, 0.08)
# 2 stones and the wall
for i, t in enumerate(np.arange(at(2, "وتبني"), at(2, "وتسكره") - 0.2, 0.38)):
    m.sfx(f"impactplate-medium-00{1 + i % 3}", t, 0.6, 1600, 0.25, -0.3 + 0.05 * (i % 12), 0.2)
for i in range(5):
    m.sfx("impactwood-medium-001", at(2, "بباب") + i * 0.1, 1.2, 2600, 0.1, 0.1, 0.2)
# 3 digging, then stones buried
for t in np.arange(at(3, "يحفر"), at(3, "والحفر"), 0.22):
    m.nb(t, 400, 2400, 0.12, 0.005, 0.1, 0.1, -0.5)
for i, t in enumerate(np.arange(at(3, "فتدفن"), at(3, "والحفر") - 0.1, 0.3)):
    m.sfx(f"impactplate-medium-00{1 + i % 3}", t, 0.55, 1400, 0.3, -0.5, 0.2)
m.whoosh(at(3, "والحفر") + 0.4, -0.6, 0.8, 0.25)
# 4 the smell and the grave
for q in range(4):
    tone(at(4, "يشم") + q * 0.18, 300, 0.12, 0.04, -0.5, 14, 360)
for t in np.arange(at(4, "تدفنها") - 0.6, at(4, "تدفنها") + 0.6, 0.3):
    m.cloth(t, 0.5, 0.1)
for t in np.arange(at(4, "تدفنها") + 0.6, at(4, "وعميق") + 0.6, 0.42):
    m.sfx(f"footstep-concrete-00{int(t * 31) % 5}", t, 0.55, 1400, 0.3, 0.6, 0.2)
# 5 fire and lantern
fire_n = int((VO[5] + 1.5 - at(5, "نار")) * SR)
crackle = np.zeros(fire_n)
rng = np.random.default_rng(3)
for p in rng.integers(0, fire_n - 400, size=int(fire_n / SR * 14)):
    crackle[p:p + 300] += rng.standard_normal(300) * np.exp(-np.arange(300) / 40)
crackle = _bp(crackle + 0.15 * m.noise(fire_n), 300, 6000) * np.minimum(1, np.arange(fire_n) / (0.5 * SR)) * np.minimum(1, (fire_n - np.arange(fire_n)) / (1.2 * SR))
m.put(at(5, "نار"), crackle, 0.08, -0.2, 0.15)
m.whoosh(at(5, "نار"), -0.2, 0.8, 0.3)
m.sfx("impactmetal-light-002", at(5, "فانوس"), 1.0, 4000, 0.12, 0.3, 0.3)
steps(at(5, "ويتردد") - 0.3, at(5, "ويتردد") + 1.0, 0.16, -0.7, 0.06)
# 6 the dog
for q in range(3):
    tone(at(6, "جرو") + q * 0.2, 1100, 0.1, 0.04, 0.3, 16, 1500)  # puppy yips
bark(at(6, "ويحرسها")); bark(at(6, "ويحرسها") + 0.3)
# 7 the hut, sleeping, barking
for i in range(8):
    m.sfx("impactwood-medium-002", at(7, "عشة") - 0.2 + i * 0.12, 1.1, 2400, 0.12, 0.6, 0.2)
for q in range(4):
    bark(at(7, "ينبح") + q * 0.28, 0.1)
m.sfx("doorclose-2", at(7, "تقوم"), 1.0, 3000, 0.2, 0.5, 0.3)
# 8 the myth and the shout
m.whoosh(at(8, "ويقولون") - 0.2, 0, 1.4, 0.3)
howl(at(8, "ويسحبهم"), -0.5, 0.05)
m.crowd(at(8, "واقف") - 0.2, at(8, "عالي") + 0.6, 0.06)
for q in range(4):
    bark(at(8, "ويهرب") - 0.6 + q * 0.25, 0.2)
steps(at(8, "ويهرب"), at(8, "ويهرب") + 1.2, 0.14, -0.7, 0.07)
# 9 the end
m.sfx("impactbell-heavy-000", at(9, "مبروك"), 0.8, 3200, 0.3, 0, 0.5)
tone(at(9, "برأيك"), 880, 0.4, 0.06, 0, 6); tone(at(9, "برأيك") + 0.12, 1175, 0.6, 0.06, 0, 5)

for i in range(len(WORDS)):
    m.voice(str(DIR / f"vo{i + 1}.wav"), at=VO[i], gain_db=-2.0)
m.write(str(DIR / "mix.wav"))
print("wrote", DIR / "mix.wav", round(END, 2), "s")
