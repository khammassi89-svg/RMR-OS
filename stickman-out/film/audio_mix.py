"""Sound mix for one film. build.py runs this inside the film folder.
Edit the marked block only. Plants and EVENTS come from film.js, so sound stays on the picture's clock."""
import json, os, sys
sys.path.insert(0, os.environ["STICKMAN_SCRIPTS"])
from audio_kit import Mix

info = json.load(open("film.json"))
m = Mix(info["dur"], seed=9)

# ---- EDIT FROM HERE: set this from the sound brief ----
SFX, MUSIC, VOICE = True, False, None
import numpy as np
from audio_kit import SR, _lp, _bp
D = info["dur"]
def howl(t, d=1.3, g=.32, pan=-.5):
    n = int(d * SR); tt = np.arange(n) / SR; u = tt / d
    f = 330 + 260 * np.sin(np.clip(u * 1.25, 0, 1) * np.pi / 2) - 120 * np.clip((u - .7) / .3, 0, 1) + 7 * np.sin(2 * np.pi * 5.5 * tt)
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) + .35 * np.sin(2 * ph) + .12 * np.sin(3 * ph)
    env = np.clip(u / .15, 0, 1) * np.clip((1 - u) / .3, 0, 1) ** 1.3
    m.put(t, _lp(s * env, 2600), g, pan, .55)
def yip(t, g=.12, pan=-.3):
    n = int(.16 * SR); tt = np.arange(n) / SR; f = 900 - 1800 * tt
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 18)
    m.put(t, s, g, pan, .3)
if SFX:
    m.wind_bed([(0, .55), (6.5, .5), (6.8, .15), (8.4, .15), (9, .45), (20, .4), (22, .25), (D, .45)])
    m.drone([(0, 0), (6.6, 0), (7.4, .45), (11, .7), (16, .75), (19, .6), (22, .35), (24.5, 0), (D, 0)])
    for k, g in (("walk", .16), ("run", .26), ("walk2", .14)):
        for t in info["plants"].get(k, []):
            m.sfx("footstep-grass-00%d" % (int(t * 13) % 5), t - .03, .6, 1800, g, .1, .2)
    for e in info["events"]:
        t, k = e["t"], e["k"]
        if k == "howl": howl(t)
        elif k == "growl": m.nb(t, 60, 260, .9, .08, .4, .22, -.4)
        elif k == "paw": m.nb(t - .02, 80, 600, .07, .003, .05, .1 if e.get("g") == 2 else .05, max(-.9, min(.9, (e.get("x", 0) - 1200) / 1800)))
        elif k == "bagoff": m.whoosh(t, .2, .5, .15)
        elif k == "bagland": m.sfx("dropleather", t, .8, 2600, .4, .1, .2)
        elif k == "grab": m.sfx("cloth2", t, .7, 2200, .25, -.1, .2)
        elif k == "yip": yip(t)
        elif k == "yip2": yip(t, .1, -.4)
    m.heart(9.3, .35); m.heart(10.1, .35)
# ---- TO HERE ----
m.write("audio.wav")
