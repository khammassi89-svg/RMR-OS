"""Tactical battle maps v2: armies, battles and sieges shown ONLY with geometric shapes moving on a
close satellite plate. No soldiers, no horses, no figures, no crosses or crowns.

Each side has its own shape, so the viewer reads the story from the shapes alone:
  side "a" (the hero's army)   gold    squares        (cubes when besieged inside a city)
  side "b" (the opponent)      slate   circles        (or triangles for raiders: shape "tri")
  side "c" (a third power)     green   triangles
  side "n" (neutral: caravans, cities not yet taken)  sand   diamonds
Elements (placed by lon/lat):
  unit    (lon, lat, side[, shape[, n]])   a formation of n small shapes (default 6)
  cubes   (lon, lat, side[, n])            a cluster of isometric cubes: a besieged garrison
  castle  (lon, lat, side)                 geometric fort icon
  walls   (points, side)                   city wall outline with square towers
  zone    (points, side)                   a shaded territory (no towers)
  ring    (lon, lat, radius_px, side)      siege ring (dashed, turning)
  arrow   (3 points, side)                 attack / march arrow that draws itself
  clash   (lon, lat[, size])               fire and sparks flaring between two forces (battles only,
                                           never at a death); the camera shakes
  fire    (lon, lat[, size])               a small geometric flame that keeps flickering
  ship    (lon, lat, side[, heading])      plain hull and triangle sail (no emblem)
  caravan (lon, lat[, n[, angle]])         a line of neutral diamonds
  flag    (lon, lat, side)                 a plain banner, no emblem
  well, label
Actions: (at, "show", id) (at, "move", id, lon, lat) (at, "fade", id, opacity) (at, "side", id, side)
         (at, "fall", id) (at, "scatter", id)    at = fraction 0..1 of the shot
build.py: PLAN shot ("tac", scene, weight); tac_events() gives the times for synced sound effects.
"""
import math, os, sys, random

ROOT = os.path.dirname(os.path.abspath(__file__))
COL = {"a": ("#e9b949", "#2a1a06"), "b": ("#7ba7d4", "#0f151b"), "c": ("#7fb08a", "#0e1a10"), "n": ("#d8c7a0", "#2a2216")}
SHAPE = {"a": "sq", "b": "ci", "c": "tri", "n": "dia"}


def _coast_zone():
    coast = [(35.195, 33.27), (35.07, 32.92), (34.99, 32.82), (34.89, 32.50), (34.81, 32.20), (34.75, 32.05)]
    sea = [(x - 0.06, y) for x, y in coast]
    land = [(x + 0.13, y) for x, y in reversed(coast)]
    return sea + land


SCENES = {
    "thawb": {'center': (-3.0, 16.77), 'zoom': 13, 'vcenter': (-3.0, 16.77), 'vzoom': 12.564, 'title': 'المتاع المُرسَل', 'year': 'عيبٌ في ثوبٍ واحد', 'legend': [('a', 'ثيابٌ سليمة'), ('c', 'ثوبٌ معيب')], 'els': {'c0z': ('zone', [(-3.05488, 16.81539), (-3.03988, 16.81539), (-3.03988, 16.80103), (-3.05488, 16.80103)], 'a'), 'c1z': ('zone', [(-3.03119, 16.81539), (-3.01619, 16.81539), (-3.01619, 16.80103), (-3.03119, 16.80103)], 'a'), 'c2z': ('zone', [(-3.0075, 16.81539), (-2.9925, 16.81539), (-2.9925, 16.80103), (-3.0075, 16.80103)], 'a'), 'c3z': ('zone', [(-2.98381, 16.81539), (-2.96881, 16.81539), (-2.96881, 16.80103), (-2.98381, 16.80103)], 'a'), 'c4z': ('zone', [(-2.96012, 16.81539), (-2.94512, 16.81539), (-2.94512, 16.80103), (-2.96012, 16.80103)], 'a'), 'c5z': ('zone', [(-3.05488, 16.79744), (-3.03988, 16.79744), (-3.03988, 16.78307), (-3.05488, 16.78307)], 'a'), 'c6z': ('zone', [(-3.03119, 16.79744), (-3.01619, 16.79744), (-3.01619, 16.78307), (-3.03119, 16.78307)], 'a'), 'c7z': ('zone', [(-3.0075, 16.79744), (-2.9925, 16.79744), (-2.9925, 16.78307), (-3.0075, 16.78307)], 'a'), 'c8z': ('zone', [(-2.98381, 16.79744), (-2.96881, 16.79744), (-2.96881, 16.78307), (-2.98381, 16.78307)], 'a'), 'c9z': ('zone', [(-2.96012, 16.79744), (-2.94512, 16.79744), (-2.94512, 16.78307), (-2.96012, 16.78307)], 'a'), 'c10z': ('zone', [(-3.05488, 16.77948), (-3.03988, 16.77948), (-3.03988, 16.76512), (-3.05488, 16.76512)], 'a'), 'c11z': ('zone', [(-3.03119, 16.77948), (-3.01619, 16.77948), (-3.01619, 16.76512), (-3.03119, 16.76512)], 'a'), 'c12z': ('zone', [(-3.0075, 16.77948), (-2.9925, 16.77948), (-2.9925, 16.76512), (-3.0075, 16.76512)], 'a'), 'c13z': ('zone', [(-2.98381, 16.77948), (-2.96881, 16.77948), (-2.96881, 16.76512), (-2.98381, 16.76512)], 'a'), 'c14z': ('zone', [(-2.96012, 16.77948), (-2.94512, 16.77948), (-2.94512, 16.76512), (-2.96012, 16.76512)], 'a'), 'c15z': ('zone', [(-3.05488, 16.76153), (-3.03988, 16.76153), (-3.03988, 16.74716), (-3.05488, 16.74716)], 'a'), 'c16z': ('zone', [(-3.03119, 16.76153), (-3.01619, 16.76153), (-3.01619, 16.74716), (-3.03119, 16.74716)], 'a'), 'c17z': ('zone', [(-3.0075, 16.76153), (-2.9925, 16.76153), (-2.9925, 16.74716), (-3.0075, 16.74716)], 'a'), 'c18z': ('zone', [(-2.98381, 16.76153), (-2.96881, 16.76153), (-2.96881, 16.74716), (-2.98381, 16.74716)], 'a'), 'c19z': ('zone', [(-2.96012, 16.76153), (-2.94512, 16.76153), (-2.94512, 16.74716), (-2.96012, 16.74716)], 'a'), 'xz': ('zone', [(-3.0075, 16.77948), (-2.9925, 16.77948), (-2.9925, 16.76512), (-3.0075, 16.76512)], 'c'), 'l1': ('label', -3.0, 16.76134, 'الثوب المعيب', 'plain')}, 'acts': [(0.0, 'show', 'c0z'), (0.012, 'show', 'c1z'), (0.024, 'show', 'c2z'), (0.036, 'show', 'c3z'), (0.048, 'show', 'c4z'), (0.06, 'show', 'c5z'), (0.072, 'show', 'c6z'), (0.084, 'show', 'c7z'), (0.096, 'show', 'c8z'), (0.108, 'show', 'c9z'), (0.12, 'show', 'c10z'), (0.132, 'show', 'c11z'), (0.144, 'show', 'c12z'), (0.156, 'show', 'c13z'), (0.168, 'show', 'c14z'), (0.18, 'show', 'c15z'), (0.192, 'show', 'c16z'), (0.204, 'show', 'c17z'), (0.216, 'show', 'c18z'), (0.228, 'show', 'c19z'), ('@عيبًا', 'show', 'xz'), ('@عيبًا+0.3', 'show', 'l1')]},
    "sadaqa": {'center': (-3.0, 16.77), 'zoom': 13, 'vcenter': (-3.0, 16.77), 'vzoom': 12.564, 'title': 'ثمن المتاع كلّه', 'year': 'صدقة', 'legend': [('n', 'ما تصدّق بثمنه')], 'els': {'c0z': ('zone', [(-3.05488, 16.81539), (-3.03988, 16.81539), (-3.03988, 16.80103), (-3.05488, 16.80103)], 'a'), 'c1z': ('zone', [(-3.03119, 16.81539), (-3.01619, 16.81539), (-3.01619, 16.80103), (-3.03119, 16.80103)], 'a'), 'c2z': ('zone', [(-3.0075, 16.81539), (-2.9925, 16.81539), (-2.9925, 16.80103), (-3.0075, 16.80103)], 'a'), 'c3z': ('zone', [(-2.98381, 16.81539), (-2.96881, 16.81539), (-2.96881, 16.80103), (-2.98381, 16.80103)], 'a'), 'c4z': ('zone', [(-2.96012, 16.81539), (-2.94512, 16.81539), (-2.94512, 16.80103), (-2.96012, 16.80103)], 'a'), 'c5z': ('zone', [(-3.05488, 16.79744), (-3.03988, 16.79744), (-3.03988, 16.78307), (-3.05488, 16.78307)], 'a'), 'c6z': ('zone', [(-3.03119, 16.79744), (-3.01619, 16.79744), (-3.01619, 16.78307), (-3.03119, 16.78307)], 'a'), 'c7z': ('zone', [(-3.0075, 16.79744), (-2.9925, 16.79744), (-2.9925, 16.78307), (-3.0075, 16.78307)], 'a'), 'c8z': ('zone', [(-2.98381, 16.79744), (-2.96881, 16.79744), (-2.96881, 16.78307), (-2.98381, 16.78307)], 'a'), 'c9z': ('zone', [(-2.96012, 16.79744), (-2.94512, 16.79744), (-2.94512, 16.78307), (-2.96012, 16.78307)], 'a'), 'c10z': ('zone', [(-3.05488, 16.77948), (-3.03988, 16.77948), (-3.03988, 16.76512), (-3.05488, 16.76512)], 'a'), 'c11z': ('zone', [(-3.03119, 16.77948), (-3.01619, 16.77948), (-3.01619, 16.76512), (-3.03119, 16.76512)], 'a'), 'c12z': ('zone', [(-3.0075, 16.77948), (-2.9925, 16.77948), (-2.9925, 16.76512), (-3.0075, 16.76512)], 'a'), 'c13z': ('zone', [(-2.98381, 16.77948), (-2.96881, 16.77948), (-2.96881, 16.76512), (-2.98381, 16.76512)], 'a'), 'c14z': ('zone', [(-2.96012, 16.77948), (-2.94512, 16.77948), (-2.94512, 16.76512), (-2.96012, 16.76512)], 'a'), 'c15z': ('zone', [(-3.05488, 16.76153), (-3.03988, 16.76153), (-3.03988, 16.74716), (-3.05488, 16.74716)], 'a'), 'c16z': ('zone', [(-3.03119, 16.76153), (-3.01619, 16.76153), (-3.01619, 16.74716), (-3.03119, 16.74716)], 'a'), 'c17z': ('zone', [(-3.0075, 16.76153), (-2.9925, 16.76153), (-2.9925, 16.74716), (-3.0075, 16.74716)], 'a'), 'c18z': ('zone', [(-2.98381, 16.76153), (-2.96881, 16.76153), (-2.96881, 16.74716), (-2.98381, 16.74716)], 'a'), 'c19z': ('zone', [(-2.96012, 16.76153), (-2.94512, 16.76153), (-2.94512, 16.74716), (-2.96012, 16.74716)], 'a'), 's0z': ('zone', [(-3.05488, 16.81539), (-3.03988, 16.81539), (-3.03988, 16.80103), (-3.05488, 16.80103)], 'n'), 's1z': ('zone', [(-3.03119, 16.81539), (-3.01619, 16.81539), (-3.01619, 16.80103), (-3.03119, 16.80103)], 'n'), 's2z': ('zone', [(-3.0075, 16.81539), (-2.9925, 16.81539), (-2.9925, 16.80103), (-3.0075, 16.80103)], 'n'), 's3z': ('zone', [(-2.98381, 16.81539), (-2.96881, 16.81539), (-2.96881, 16.80103), (-2.98381, 16.80103)], 'n'), 's4z': ('zone', [(-2.96012, 16.81539), (-2.94512, 16.81539), (-2.94512, 16.80103), (-2.96012, 16.80103)], 'n'), 's5z': ('zone', [(-3.05488, 16.79744), (-3.03988, 16.79744), (-3.03988, 16.78307), (-3.05488, 16.78307)], 'n'), 's6z': ('zone', [(-3.03119, 16.79744), (-3.01619, 16.79744), (-3.01619, 16.78307), (-3.03119, 16.78307)], 'n'), 's7z': ('zone', [(-3.0075, 16.79744), (-2.9925, 16.79744), (-2.9925, 16.78307), (-3.0075, 16.78307)], 'n'), 's8z': ('zone', [(-2.98381, 16.79744), (-2.96881, 16.79744), (-2.96881, 16.78307), (-2.98381, 16.78307)], 'n'), 's9z': ('zone', [(-2.96012, 16.79744), (-2.94512, 16.79744), (-2.94512, 16.78307), (-2.96012, 16.78307)], 'n'), 's10z': ('zone', [(-3.05488, 16.77948), (-3.03988, 16.77948), (-3.03988, 16.76512), (-3.05488, 16.76512)], 'n'), 's11z': ('zone', [(-3.03119, 16.77948), (-3.01619, 16.77948), (-3.01619, 16.76512), (-3.03119, 16.76512)], 'n'), 's12z': ('zone', [(-3.0075, 16.77948), (-2.9925, 16.77948), (-2.9925, 16.76512), (-3.0075, 16.76512)], 'n'), 's13z': ('zone', [(-2.98381, 16.77948), (-2.96881, 16.77948), (-2.96881, 16.76512), (-2.98381, 16.76512)], 'n'), 's14z': ('zone', [(-2.96012, 16.77948), (-2.94512, 16.77948), (-2.94512, 16.76512), (-2.96012, 16.76512)], 'n'), 's15z': ('zone', [(-3.05488, 16.76153), (-3.03988, 16.76153), (-3.03988, 16.74716), (-3.05488, 16.74716)], 'n'), 's16z': ('zone', [(-3.03119, 16.76153), (-3.01619, 16.76153), (-3.01619, 16.74716), (-3.03119, 16.74716)], 'n'), 's17z': ('zone', [(-3.0075, 16.76153), (-2.9925, 16.76153), (-2.9925, 16.74716), (-3.0075, 16.74716)], 'n'), 's18z': ('zone', [(-2.98381, 16.76153), (-2.96881, 16.76153), (-2.96881, 16.74716), (-2.98381, 16.74716)], 'n'), 's19z': ('zone', [(-2.96012, 16.76153), (-2.94512, 16.76153), (-2.94512, 16.74716), (-2.96012, 16.74716)], 'n')}, 'acts': [(0.0, 'show', 'c0z'), (0.0, 'show', 'c1z'), (0.0, 'show', 'c2z'), (0.0, 'show', 'c3z'), (0.0, 'show', 'c4z'), (0.0, 'show', 'c5z'), (0.0, 'show', 'c6z'), (0.0, 'show', 'c7z'), (0.0, 'show', 'c8z'), (0.0, 'show', 'c9z'), (0.0, 'show', 'c10z'), (0.0, 'show', 'c11z'), (0.0, 'show', 'c12z'), (0.0, 'show', 'c13z'), (0.0, 'show', 'c14z'), (0.0, 'show', 'c15z'), (0.0, 'show', 'c16z'), (0.0, 'show', 'c17z'), (0.0, 'show', 'c18z'), (0.0, 'show', 'c19z'), ('@المتاع+0.00', 'show', 's0z'), ('@المتاع+0.07', 'show', 's1z'), ('@المتاع+0.14', 'show', 's2z'), ('@المتاع+0.21', 'show', 's3z'), ('@المتاع+0.28', 'show', 's4z'), ('@المتاع+0.35', 'show', 's5z'), ('@المتاع+0.42', 'show', 's6z'), ('@المتاع+0.49', 'show', 's7z'), ('@المتاع+0.56', 'show', 's8z'), ('@المتاع+0.63', 'show', 's9z'), ('@المتاع+0.70', 'show', 's10z'), ('@المتاع+0.77', 'show', 's11z'), ('@المتاع+0.84', 'show', 's12z'), ('@المتاع+0.91', 'show', 's13z'), ('@المتاع+0.98', 'show', 's14z'), ('@المتاع+1.05', 'show', 's15z'), ('@المتاع+1.12', 'show', 's16z'), ('@المتاع+1.19', 'show', 's17z'), ('@المتاع+1.26', 'show', 's18z'), ('@المتاع+1.33', 'show', 's19z')]},
    "hujja": {'center': (-3.0, 16.77), 'zoom': 13, 'vcenter': (-3.0, 16.77), 'vzoom': 12.564, 'title': 'جملةٌ أُغلقت من الجهتين', 'year': 'أبو حنيفة والمنصور', 'legend': [('b', 'إن كان كاذبًا'), ('a', 'إن كان صادقًا')], 'els': {'o': ('zone', [(-2.9921, 16.81199), (-2.99222, 16.81068), (-2.99258, 16.8094), (-2.99316, 16.80821), (-2.99395, 16.80713), (-2.99492, 16.8062), (-2.99605, 16.80544), (-2.9973, 16.80489), (-2.99863, 16.80455), (-3.0, 16.80443), (-3.00137, 16.80455), (-3.0027, 16.80489), (-3.00395, 16.80544), (-3.00508, 16.8062), (-3.00605, 16.80713), (-3.00684, 16.80821), (-3.00742, 16.8094), (-3.00778, 16.81068), (-3.0079, 16.81199), (-3.00778, 16.8133), (-3.00742, 16.81457), (-3.00684, 16.81577), (-3.00605, 16.81685), (-3.00508, 16.81778), (-3.00395, 16.81854), (-3.0027, 16.81909), (-3.00137, 16.81943), (-3.0, 16.81955), (-2.99863, 16.81943), (-2.9973, 16.81909), (-2.99605, 16.81854), (-2.99492, 16.81778), (-2.99395, 16.81685), (-2.99316, 16.81577), (-2.99258, 16.81457), (-2.99222, 16.8133)], 'n'), 'k': ('zone', [(-3.04146, 16.79509), (-3.03419, 16.78553), (-3.04146, 16.77597), (-3.04872, 16.78553)], 'b'), 's': ('zone', [(-2.95854, 16.79509), (-2.95128, 16.78553), (-2.95854, 16.77597), (-2.96581, 16.78553)], 'a'), 'z': ('zone', [(-3.02369, 16.75718), (-2.97631, 16.75718), (-2.97631, 16.74395), (-3.02369, 16.74395)], 'c'), 'w1': ('zone', [(-3.00671, 16.80792), (-3.02112, 16.80008), (-3.03553, 16.79224), (-3.03475, 16.79092), (-3.02034, 16.79877), (-3.00593, 16.80661)], 'b'), 'w2': ('zone', [(-2.99407, 16.80661), (-2.97966, 16.79877), (-2.96525, 16.79092), (-2.96447, 16.79224), (-2.97888, 16.80008), (-2.99329, 16.80792)], 'a'), 'w3': ('zone', [(-3.03706, 16.7778), (-3.02571, 16.76759), (-3.01436, 16.75738), (-3.01328, 16.75849), (-3.02463, 16.76869), (-3.03598, 16.7789)], 'b'), 'w4': ('zone', [(-2.96402, 16.7789), (-2.97537, 16.76869), (-2.98672, 16.75849), (-2.98564, 16.75738), (-2.97429, 16.76759), (-2.96294, 16.7778)], 'a'), 'l0': ('label', -3.0, 16.82371, 'قولي: لا أصلح', 'plain'), 'l1': ('label', -3.05922, 16.78553, 'كاذب', 'plain'), 'l2': ('label', -2.94078, 16.78553, 'صادق', 'plain'), 'l3': ('label', -3.0, 16.73544, 'لا أصلح للقضاء', 'plain')}, 'acts': [(0.0, 'show', 'o'), (0.0, 'show', 'l0'), ('@كاذبًا', 'show', 'w1'), ('@كاذبًا', 'show', 'k'), ('@كاذبًا', 'show', 'l1'), ('@أصلح', 'show', 'w3'), ('@أصلح', 'show', 'z'), ('@أصلح', 'show', 'l3'), ('@صادقًا', 'show', 'w2'), ('@صادقًا', 'show', 's'), ('@صادقًا', 'show', 'l2'), ('@أصلح#1', 'show', 'w4')]},
}


# unique ids: all scenes land in one document, and a shared id makes a direct seek (render chunks) hide shapes
for _n, _s in SCENES.items():
    _s["els"] = {f"{_n}-{k}": v for k, v in _s["els"].items()}
    _s["acts"] = [(a[0], a[1], f"{_n}-{a[2]}") + tuple(a[3:]) for a in _s["acts"]]


def plates(W=1920, H=1080):
    """Render each scene's close plate (cached) and return {scene: px(lon, lat)}.
    A tall frame (W < H) gets its own 1080x1920 plate 0.3 zoom level wider."""
    sys.path.insert(0, ROOT)
    import make_map
    out = {}
    for name, sc in SCENES.items():
        v = "_v" if W < H else ""
        f = os.path.join(ROOT, f"hf/assets/map/tac_{name}{v}.jpg")
        cen = sc.get("vcenter", sc["center"]) if v else sc["center"]   # optional own centre for the tall plate
        px = make_map.plate(cen[0], cen[1], (sc.get("vzoom", sc["zoom"] - 0.3) if v else sc["zoom"]), W, H, out=None if os.path.exists(f) else f)
        out[name] = px
    return out


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;")


def T(at, dur):
    return round(0.4 + at * (dur - 1.6), 3)


def tac_events(name, dur):
    """[(time_s, kind)] for synced sound: clash (fire flare), fire (burning), march (army moves), stone (city falls)."""
    sc = SCENES[name]; ev = []
    for a in sc["acts"]:
        kind = sc["els"][a[2]][0]
        if a[1] == "show" and kind == "clash":
            ev.append((T(a[0], dur), "clash"))
        elif a[1] == "show" and kind == "fire":
            ev.append((T(a[0], dur), "fire"))
        elif a[1] == "show" and kind == "arrow":
            ev.append((T(a[0], dur), "march"))
        elif a[1] == "show" and kind == "swords":
            ev.append((round(T(a[0], dur) - 0.02, 3), "sword"))
        elif a[1] == "show" and kind == "volley":
            ev.append((T(a[0], dur), "arrows"))
        elif a[1] == "show" and kind == "stones":
            for k in range(sc["els"][a[2]][6] if len(sc["els"][a[2]]) > 6 else 3):
                ev.append((round(T(a[0], dur) + 0.5 + k * 1.3 + 1.1, 3), "stone"))
        elif a[1] == "side" and kind in ("walls", "castle"):
            ev.append((T(a[0], dur), "stone"))
    out, last = [], {}
    for t, k in sorted(ev):
        if k == "fire" and "fire" in last:
            continue
        if k in ("march", "arrows") and t - last.get(k, -9) < 2.5:
            continue
        out.append((t, k)); last[k] = t
    return out


def shape_svg(shape, f, s, x, y, sz, pid=""):
    i = f' id="{pid}"' if pid else ""
    h = sz / 2
    if shape == "sq":
        return f'<rect{i} class="pc" x="{x-h}" y="{y-h}" width="{sz}" height="{sz}" fill="{f}" stroke="{s}" stroke-width="2.5" />'
    if shape == "ci":
        return f'<circle{i} class="pc" cx="{x}" cy="{y}" r="{round(h*1.05,1)}" fill="{f}" stroke="{s}" stroke-width="2.5" />'
    if shape == "tri":
        return f'<path{i} class="pc" d="M{x},{y-h*1.2:.1f} L{x+h*1.1:.1f},{y+h*0.8:.1f} L{x-h*1.1:.1f},{y+h*0.8:.1f} Z" fill="{f}" stroke="{s}" stroke-width="2.5" stroke-linejoin="round" />'
    if shape == "dia":
        return f'<path{i} class="pc" d="M{x},{y-h*1.1:.1f} L{x+h*0.8:.1f},{y} L{x},{y+h*1.1:.1f} L{x-h*0.8:.1f},{y} Z" fill="{f}" stroke="{s}" stroke-width="2.2" />'
    raise ValueError(shape)


def cube_svg(f, s, x, y, sz):
    """Isometric cube: light top, base-colour left face, dark right face."""
    h = sz / 2; q = sz / 4
    top = f"M{x},{y-h} L{x+h},{y-q} L{x},{y} L{x-h},{y-q} Z"
    left = f"M{x-h},{y-q} L{x},{y} L{x},{y+h} L{x-h},{y+q} Z"
    right = f"M{x+h},{y-q} L{x},{y} L{x},{y+h} L{x+h},{y+q} Z"
    return (f'<g class="pc"><path d="{left}" class="fill" fill="{f}" stroke="{s}" stroke-width="2" />'
            f'<path d="{right}" fill="{s}" opacity=".55" stroke="{s}" stroke-width="2" />'
            f'<path d="{top}" fill="#fff8e6" opacity=".55" stroke="{s}" stroke-width="2" /></g>')


def tac_html(name, dur, px, W=1920, H=1080):
    sc = SCENES[name]
    cid = f"tac_{name}"
    v = "_v" if W < H else ""
    rnd = random.Random(name)
    pts, svg, tw = [], [], []
    scatter_n = {}
    volley, stones = {}, {}

    def P(lon, lat):
        x, y = px(lon, lat)
        pts.append((x, y))
        return round(x, 1), round(y, 1)

    for eid, e in sc["els"].items():
        kind = e[0]
        if kind == "unit":
            x, y = P(e[1], e[2]); side = e[3]; f, s = COL[side]
            shape = e[4] if len(e) > 4 else SHAPE[side]; n = e[5] if len(e) > 5 else 6
            cols = 3; sz, gap = 17, 7
            rows = math.ceil(n / cols)
            body = []
            for k in range(n):
                r, c = divmod(k, cols)
                cx = (c - (cols - 1) / 2) * (sz + gap) + (6 if r % 2 else 0)
                cy = (r - (rows - 1) / 2) * (sz + gap)
                body.append(shape_svg(shape, f, s, round(cx, 1), round(cy, 1), sz, f"{eid}_p{k}"))
            scatter_n[eid] = n
            svg.append(f'<g id="{eid}" class="el" transform="translate({x},{y})">{"".join(body)}</g>')
        elif kind == "cubes":
            x, y = P(e[1], e[2]); f, s = COL[e[3]]; n = e[4] if len(e) > 4 else 5
            spots = [(0, 0), (-26, 8), (26, 8), (-13, -14), (13, -14), (0, 20), (-38, -6), (38, -6), (0, -28)][:n]
            spots.sort(key=lambda p: p[1])
            svg.append(f'<g id="{eid}" class="el" transform="translate({x},{y})">' + "".join(cube_svg(f, s, dx, dy, 24) for dx, dy in spots) + '</g>')
        elif kind == "castle":
            x, y = P(e[1], e[2]); f, s = COL[e[3]]
            svg.append(f'<g id="{eid}" class="el" transform="translate({x},{y})"><path class="fill" d="M-24,18 V-6 H-24 V-18 H-14 V-10 H-5 V-18 H5 V-10 H14 V-18 H24 V18 Z" fill="{f}" stroke="{s}" stroke-width="3" />'
                       f'<rect x="-6" y="4" width="12" height="14" fill="{s}" /></g>')
        elif kind == "flag":
            x, y = P(e[1], e[2]); f, s = COL[e[3]]
            svg.append(f'<g id="{eid}" class="el" transform="translate({x},{y})"><g class="pole"><line x1="0" y1="0" x2="0" y2="-62" stroke="#2a1a06" stroke-width="4" />'
                       f'<path class="cloth" d="M0,-62 L40,-56 L40,-36 L0,-40 Z" fill="{f}" stroke="{s}" stroke-width="2" /></g></g>')
        elif kind == "well":
            x, y = P(e[1], e[2])
            svg.append(f'<g id="{eid}" class="el" transform="translate({x},{y})"><circle r="15" fill="#4fa9d6" stroke="#f3e9d2" stroke-width="3" />'
                       f'<path d="M-8,2 Q-4,-3 0,2 T8,2" fill="none" stroke="#f3e9d2" stroke-width="2.5" /></g>')
        elif kind == "label":
            x, y = P(e[1], e[2]); pos = e[4]
            dx, dy, anc = {"below": (0, 52, "middle"), "above": (0, -40, "middle"), "right": (-34, 10, "end"),
                           "left": (34, 10, "start"), "plain": (0, 10, "middle")}[pos]
            svg.append(f'<g id="{eid}" class="el" transform="translate({x},{y})"><text class="tl" x="{dx}" y="{dy}" text-anchor="{anc}">{esc(e[3])}</text></g>')
        elif kind == "ring":
            x, y = P(e[1], e[2]); r = e[3]; f, s = COL[e[4]]
            svg.append(f'<g id="{eid}" class="el" transform="translate({x},{y})"><circle class="ring-c" r="{r}" fill="none" stroke="{f}" stroke-width="6" stroke-dasharray="18 12" />'
                       f'<circle r="{r}" fill="{f}" opacity=".08" /></g>')
        elif kind in ("walls", "zone"):
            ps = [P(lon, lat) for lon, lat in e[1]]; f, s = COL[e[2]]
            d = "M" + " L".join(f"{x},{y}" for x, y in ps) + " Z"
            if kind == "walls":
                svg.append(f'<g id="{eid}" class="el"><path class="fill" d="{d}" fill="{f}" fill-opacity=".22" stroke="{f}" stroke-width="8" stroke-linejoin="round" />'
                           + "".join(f'<rect class="fill" x="{x-9}" y="{y-9}" width="18" height="18" fill="{f}" stroke="{s}" stroke-width="2" />' for x, y in ps) + '</g>')
            else:
                svg.append(f'<g id="{eid}" class="el"><path class="fill" d="{d}" fill="{f}" fill-opacity=".72" stroke="{f}" stroke-width="5" stroke-linejoin="round" /></g>')
        elif kind == "arrow":
            ps = [P(lon, lat) for lon, lat in e[1]]; f, s = COL[e[2]]
            (x0, y0), (x1, y1), (x2, y2) = ps
            ang = math.degrees(math.atan2(y2 - y1, x2 - x1))
            svg.append(f'<g id="{eid}" class="el arrow"><path class="ar-p" pathLength="100" d="M{x0},{y0} Q{x1},{y1} {x2},{y2}" fill="none" stroke="{s}" stroke-width="16" stroke-linecap="round" opacity=".55" />'
                       f'<path class="ar-p" pathLength="100" d="M{x0},{y0} Q{x1},{y1} {x2},{y2}" fill="none" stroke="{f}" stroke-width="10" stroke-linecap="round" />'
                       f'<g class="ar-h" transform="translate({x2},{y2}) rotate({round(ang,1)})"><path d="M10,0 L-22,-18 L-14,0 L-22,18 Z" fill="{f}" stroke="{s}" stroke-width="2.5" /></g></g>')
        elif kind == "clash":
            x, y = P(e[1], e[2]); k = e[3] if len(e) > 3 else 1.0
            body = [f'<circle class="glow" r="{70*k:.1f}" fill="url(#gfire)" />']
            for j in range(9):
                a = j / 9 * 2 * math.pi + rnd.uniform(-.2, .2); rr = rnd.uniform(14, 34) * k; hh = rnd.uniform(26, 46) * k; ww = hh * .42
                fx, fy = rr * math.cos(a), rr * math.sin(a) * .6
                col = rnd.choice(["#ff7a1a", "#ffb02e", "#ff5410", "#ffd257"])
                body.append(f'<path class="fl" d="M{fx-ww:.1f},{fy:.1f} L{fx:.1f},{fy-hh:.1f} L{fx+ww:.1f},{fy:.1f} Z" fill="{col}" opacity=".95" />')
            body.append(f'<path class="fl" d="M{-16*k:.1f},{8*k:.1f} L0,{-58*k:.1f} L{16*k:.1f},{8*k:.1f} Z" fill="#fff0b3" />')
            for j in range(12):
                a = j / 12 * 2 * math.pi; r0, r1 = 30 * k, rnd.uniform(70, 110) * k
                body.append(f'<line class="sp" x1="{r0*math.cos(a):.1f}" y1="{r0*math.sin(a):.1f}" x2="{r1*math.cos(a):.1f}" y2="{r1*math.sin(a):.1f}" stroke="#ffd257" stroke-width="3" stroke-linecap="round" />')
            svg.append(f'<g id="{eid}" class="el" transform="translate({x},{y})">{"".join(body)}</g>')
        elif kind == "fire":
            x, y = P(e[1], e[2]); k = e[3] if len(e) > 3 else 1.0
            svg.append(f'<g id="{eid}" class="el" transform="translate({x},{y})"><circle r="{26*k}" fill="url(#gfire)" />'
                       f'<path class="fl" d="M{-11*k},{6*k} L0,{-30*k} L{11*k},{6*k} Z" fill="#ff7a1a" />'
                       f'<path class="fl" d="M{-15*k},{8*k} L{-7*k},{-16*k} L{1*k},{8*k} Z" fill="#ff5410" />'
                       f'<path class="fl" d="M{-1*k},{8*k} L{8*k},{-20*k} L{16*k},{8*k} Z" fill="#ffb02e" />'
                       f'<path class="fl" d="M{-5*k},{6*k} L0,{-14*k} L{5*k},{6*k} Z" fill="#fff0b3" /></g>')
        elif kind == "ship":
            x, y = P(e[1], e[2]); f, s = COL[e[3]]
            svg.append(f'<g id="{eid}" class="el" transform="translate({x},{y})"><path d="M-24,4 L24,4 L16,16 L-16,16 Z" fill="{f}" stroke="{s}" stroke-width="2.5" />'
                       f'<line x1="0" y1="4" x2="0" y2="-26" stroke="{s}" stroke-width="3" /><path d="M2,-26 L20,0 L2,0 Z" fill="#f3e9d2" stroke="{s}" stroke-width="2" /></g>')
        elif kind == "caravan":
            x, y = P(e[1], e[2]); n = e[3] if len(e) > 3 else 5; ang = math.radians(e[4] if len(e) > 4 else 0)
            f, s = COL["n"]
            body = [shape_svg("dia", f, s, round((k - (n - 1) / 2) * 20 * math.cos(ang), 1), round((k - (n - 1) / 2) * 20 * math.sin(ang), 1), 16, f"{eid}_p{k}") for k in range(n)]
            scatter_n[eid] = n
            svg.append(f'<g id="{eid}" class="el" transform="translate({x},{y})">{"".join(body)}</g>')

        elif kind == "swords":
            # two curved sabres (short rounded guard, so they never read as a cross) that strike three times
            x, y = P(e[1], e[2]); k = 1.5 * (e[3] if len(e) > 3 else 1.0)
            def sabre(cls, hilt):
                return (f'<g class="{cls}"><path d="M-4,0 Q-9,-48 6,-96 Q-1,-50 4,0 Z" fill="#eee8da" stroke="#2a2418" stroke-width="2.2" stroke-linejoin="round" />'
                        f'<ellipse cx="0" cy="2" rx="11" ry="4.5" fill="{hilt}" stroke="#2a1a06" stroke-width="2" />'
                        f'<rect x="-3.5" y="5" width="7" height="20" rx="3" fill="{hilt}" stroke="#2a1a06" stroke-width="2" /></g>')
            star = "".join(f'<line class="sw-sp" x1="{14*math.cos(j/8*2*math.pi):.1f}" y1="{-62*k+14*math.sin(j/8*2*math.pi):.1f}" '
                           f'x2="{40*math.cos(j/8*2*math.pi):.1f}" y2="{-62*k+40*math.sin(j/8*2*math.pi):.1f}" stroke="#fff3b0" stroke-width="4" stroke-linecap="round" />' for j in range(8))
            svg.append(f'<g id="{eid}" class="el" transform="translate({x},{y})"><g transform="scale({k})">'
                       f'<g transform="translate(-34,26)">{sabre("swL", COL["a"][0])}</g><g transform="translate(34,26) scale(-1,1)">{sabre("swR", COL["b"][0])}</g></g>'
                       f'<circle class="sw-gl" cx="0" cy="{-62*k:.1f}" r="{30*k:.1f}" fill="url(#gfire)" />{star}</g>')
        elif kind == "volley":
            # a flight of arrows on a high arc from one force to another
            (x0, y0), (x1, y1) = P(e[1], e[2]), P(e[3], e[4]); f, s = COL[e[5]]; n = e[6] if len(e) > 6 else 7
            body = []
            for k in range(n):
                body.append(f'<g id="{eid}_a{k}" class="vo" opacity="0"><line x1="-16" y1="0" x2="12" y2="0" stroke="{s}" stroke-width="5" stroke-linecap="round" />'
                            f'<line x1="-16" y1="0" x2="12" y2="0" stroke="{f}" stroke-width="2.6" stroke-linecap="round" />'
                            f'<path d="M18,0 L9,-5.5 L9,5.5 Z" fill="{f}" stroke="{s}" stroke-width="1.2" />'
                            f'<path d="M-16,0 L-22,-5 M-16,0 L-22,5" stroke="{f}" stroke-width="2" /></g>')
            svg.append(f'<g id="{eid}" class="el" transform="translate(0,0)">{"".join(body)}</g>')
            volley[eid] = ((x0, y0), (x1, y1), n)
        elif kind == "stones":
            # a geometric trebuchet hurling stones at a wall; dust and debris burst at impact
            (x0, y0), (x1, y1) = P(e[1], e[2]), P(e[3], e[4]); f, s = COL[e[5]]; n = e[6] if len(e) > 6 else 3
            treb = (f'<g transform="translate({x0},{y0})"><path d="M-22,14 L0,-20 L22,14" fill="none" stroke="{s}" stroke-width="8" stroke-linejoin="round" />'
                    f'<path d="M-22,14 L0,-20 L22,14" fill="none" stroke="{f}" stroke-width="4.5" stroke-linejoin="round" />'
                    f'<rect x="-26" y="12" width="52" height="7" fill="{f}" stroke="{s}" stroke-width="2" />'
                    f'<g class="arm" transform="translate(0,-20)"><line x1="-30" y1="0" x2="16" y2="0" stroke="{s}" stroke-width="7" stroke-linecap="round" />'
                    f'<line x1="-30" y1="0" x2="16" y2="0" stroke="{f}" stroke-width="3.5" stroke-linecap="round" /><rect x="10" y="-2" width="14" height="14" fill="{s}" /></g></g>')
            body = [f'<circle id="{eid}_s{k}" class="st" r="9" fill="#6d655a" stroke="#1e1a14" stroke-width="2.5" opacity="0" />' for k in range(n)]
            imp = (f'<g id="{eid}_imp" transform="translate({x1},{y1})" opacity="0"><circle class="dust" r="34" fill="none" stroke="#e8d9b8" stroke-width="7" opacity=".85" />'
                   f'<circle class="dust2" r="22" fill="#cdb98f" opacity=".55" />'
                   + "".join(f'<rect class="deb" x="-5" y="-5" width="10" height="10" fill="#8a7f6c" stroke="#2a2418" stroke-width="1.5" data-a="{j}" />' for j in range(7)) + '</g>')
            svg.append(f'<g id="{eid}" class="el" transform="translate(0,0)">{treb}{"".join(body)}{imp}</g>')
            stones[eid] = ((x0, y0 - 20), (x1, y1), n)

    # inner group: scale/pop animations act on .in, position moves act on the outer group
    for i, x in enumerate(svg):
        m = 'class="el" transform="'
        if m in x:
            j = x.index('>', x.index(m)) + 1
            svg[i] = x[:j] + '<g class="in">' + x[j:-4] + '</g></g>'

    shakes = []
    for a in sc["acts"]:
        at, act, eid = a[0], a[1], a[2]
        t = T(at, dur); kind = sc["els"][eid][0]
        if act == "show":
            if kind == "arrow":
                tw.append(f'tl.set("#{eid}", {{opacity:1}}, {t}); tl.fromTo("#{eid} .ar-p", {{strokeDashoffset:100}}, {{strokeDashoffset:0, duration:1.1, ease:"power1.inOut"}}, {t});'
                          f' tl.fromTo("#{eid} .ar-h", {{opacity:0}}, {{opacity:1, duration:0.25}}, {round(t + 0.95, 3)});')
            elif kind == "ring":
                tw.append(f'tl.set("#{eid}", {{opacity:1}}, {t}); tl.fromTo("#{eid} .in", {{opacity:0, scale:1.6, transformOrigin:"50% 50%"}}, {{opacity:1, scale:1, duration:0.9, ease:"power2.out"}}, {t});'
                          f' tl.to("#{eid} .ring-c", {{rotation:40, transformOrigin:"50% 50%", duration:{round(max(1, dur - t), 2)}, ease:"none"}}, {t});')
            elif kind in ("label", "walls", "zone"):
                tw.append(f'tl.fromTo("#{eid}", {{opacity:0}}, {{opacity:1, duration:0.6}}, {t});')
            elif kind == "clash":
                life = 3.2
                tw.append(f'tl.set("#{eid}", {{opacity:1}}, {t});'
                          f' tl.fromTo("#{eid} .in", {{scale:0.1, transformOrigin:"50% 50%"}}, {{scale:1.25, duration:0.28, ease:"power3.out"}}, {t});'
                          f' tl.to("#{eid} .in", {{scale:1, duration:0.5, ease:"power2.inOut"}}, {round(t + 0.28, 3)});'
                          f' tl.fromTo("#{eid} .sp", {{opacity:1, scale:0.4, transformOrigin:"0px 0px"}}, {{opacity:0, scale:1.5, duration:0.7, ease:"power2.out"}}, {t});'
                          f' tl.fromTo("#{eid} .sp", {{opacity:0.9, scale:0.5, transformOrigin:"0px 0px"}}, {{opacity:0, scale:1.4, duration:0.6, ease:"power2.out", immediateRender:false}}, {round(t + 1.3, 3)});'
                          f' tl.fromTo("#{eid} .fl", {{scaleY:0.7, transformOrigin:"50% 100%"}}, {{scaleY:1.25, duration:0.16, ease:"sine.inOut", repeat:{int(life / 0.16)}, yoyo:true, stagger:0.03}}, {t});'
                          f' tl.fromTo("#{eid} .glow", {{opacity:0.6}}, {{opacity:1, duration:0.2, repeat:{int(life / 0.2)}, yoyo:true}}, {t});'
                          f' tl.to("#{eid}", {{opacity:0, duration:0.9}}, {round(t + life, 3)});')
                shakes.append(t)
            elif kind == "fire":
                life = max(1.0, dur - t)
                tw.append(f'tl.set("#{eid}", {{opacity:1}}, {t}); tl.fromTo("#{eid} .in", {{scale:0, transformOrigin:"50% 50%"}}, {{scale:1, duration:0.4, ease:"back.out(2)"}}, {t});'
                          f' tl.fromTo("#{eid} .fl", {{scaleY:0.75, transformOrigin:"50% 100%"}}, {{scaleY:1.2, duration:0.18, ease:"sine.inOut", repeat:{int(life / 0.18)}, yoyo:true, stagger:0.04}}, {t});')
            elif kind == "swords":
                # sabres swing in and strike at t, t+0.55, t+1.1 (matches fx_sword), then fade
                tw.append(f'tl.set("#{eid}", {{opacity:1}}, {t}); tl.fromTo("#{eid} .in", {{scale:0.3, transformOrigin:"50% 50%"}}, {{scale:1, duration:0.25, ease:"power3.out"}}, {round(t-0.25,3)});')
                for h in range(3):
                    th = round(t + h * 0.55, 3)
                    tw.append(f'tl.fromTo("#{eid} .swL", {{rotation:-55, transformOrigin:"50% 79%"}}, {{rotation:8, duration:0.2, ease:"power4.in"}}, {round(th-0.2,3)});'
                              f' tl.to("#{eid} .swL", {{rotation:-30, duration:0.3, ease:"power2.out"}}, {th});'
                              f' tl.fromTo("#{eid} .swR", {{rotation:-55, transformOrigin:"50% 79%"}}, {{rotation:8, duration:0.2, ease:"power4.in"}}, {round(th-0.2,3)});'
                              f' tl.to("#{eid} .swR", {{rotation:-30, duration:0.3, ease:"power2.out"}}, {th});'
                              f' tl.fromTo("#{eid} .sw-sp", {{opacity:1, scale:0.3, transformOrigin:"50% 50%"}}, {{opacity:0, scale:1.5, duration:0.35, ease:"power2.out"}}, {th});'
                              f' tl.fromTo("#{eid} .sw-gl", {{opacity:1, scale:0.4, transformOrigin:"50% 50%"}}, {{opacity:0, scale:1.6, duration:0.45, ease:"power2.out"}}, {th});')
                tw.append(f'tl.to("#{eid}", {{opacity:0, duration:0.5}}, {round(t + 1.9, 3)});')
                shakes.append(t)
            elif kind == "volley":
                (x0, y0), (x1, y1), n = volley[eid]
                tw.append(f'tl.set("#{eid}", {{opacity:1}}, {t});')
                vr = random.Random(eid)
                for k in range(n):
                    jx, jy = vr.uniform(-30, 30), vr.uniform(-22, 22)
                    ax, ay = x0 + jx, y0 + jy; bx, by = x1 + vr.uniform(-38, 38), y1 + vr.uniform(-26, 26)
                    lift = max(90, math.hypot(bx - ax, by - ay) * 0.45)
                    cxp, cyp = (ax + bx) / 2, min(ay, by) - lift
                    pts_ = []
                    for i in range(9):
                        u = i / 8
                        px_ = (1-u)**2*ax + 2*(1-u)*u*cxp + u*u*bx; py_ = (1-u)**2*ay + 2*(1-u)*u*cyp + u*u*by
                        dx_ = 2*(1-u)*(cxp-ax) + 2*u*(bx-cxp); dy_ = 2*(1-u)*(cyp-ay) + 2*u*(by-cyp)
                        pts_.append((round(px_,1), round(py_,1), round(math.degrees(math.atan2(dy_, dx_)),1)))
                    st = round(t + (k % 4) * 0.07 + (0.45 if k >= n // 2 else 0), 3)
                    kf = ", ".join(f'{{x:{a}, y:{b}, rotation:{c}, duration:0.13, ease:"none"}}' for a, b, c in pts_[1:])
                    tw.append(f'tl.set("#{eid}_a{k}", {{x:{pts_[0][0]}, y:{pts_[0][1]}, rotation:{pts_[0][2]}, opacity:1, transformOrigin:"50% 50%"}}, {st});'
                              f' tl.to("#{eid}_a{k}", {{keyframes:[{kf}]}}, {st});'
                              f' tl.to("#{eid}_a{k}", {{opacity:0, duration:0.25}}, {round(st + 1.04 + 0.5, 3)});')
            elif kind == "stones":
                (x0, y0), (x1, y1), n = stones[eid]
                tw.append(f'tl.fromTo("#{eid}", {{opacity:0}}, {{opacity:1, duration:0.4}}, {t});')
                for k in range(n):
                    st = round(t + 0.5 + k * 1.3, 3)
                    cxp, cyp = (x0 + x1) / 2, min(y0, y1) - max(140, abs(x1 - x0) * 0.5)
                    pts_ = []
                    for i in range(11):
                        u = i / 10
                        pts_.append((round((1-u)**2*x0 + 2*(1-u)*u*cxp + u*u*x1,1), round((1-u)**2*y0 + 2*(1-u)*u*cyp + u*u*y1,1)))
                    kf = ", ".join(f'{{x:{a}, y:{b}, duration:0.11, ease:"none"}}' for a, b in pts_[1:])
                    hit = round(st + 1.1, 3)
                    tw.append(f'tl.fromTo("#{eid} .arm", {{rotation:0, transformOrigin:"55.5% 14%"}}, {{rotation:-150, duration:0.35, ease:"power3.in"}}, {round(st-0.3,3)});'
                              f' tl.to("#{eid} .arm", {{rotation:0, duration:0.8, ease:"power1.inOut"}}, {round(st+0.1,3)});'
                              f' tl.set("#{eid}_s{k}", {{x:{pts_[0][0]}, y:{pts_[0][1]}, opacity:1}}, {st}); tl.to("#{eid}_s{k}", {{keyframes:[{kf}]}}, {st});'
                              f' tl.set("#{eid}_s{k}", {{opacity:0}}, {hit});'
                              f' tl.set("#{eid}_imp", {{opacity:1}}, {hit});'
                              f' tl.fromTo("#{eid}_imp .dust", {{scale:0.2, opacity:.9, transformOrigin:"50% 50%"}}, {{scale:2.2, opacity:0, duration:0.9, ease:"power2.out"}}, {hit});'
                              f' tl.fromTo("#{eid}_imp .dust2", {{scale:0.3, opacity:.7, transformOrigin:"50% 50%"}}, {{scale:1.8, opacity:0, duration:1.1, ease:"power2.out"}}, {hit});')
                    dr = random.Random(eid + str(k))
                    for j in range(7):
                        ang = dr.uniform(-math.pi, 0); d = dr.uniform(30, 70)
                        tw.append(f'tl.fromTo("#{eid}_imp .deb[data-a=\'{j}\']", {{x:0, y:0, rotation:0, opacity:1}}, {{x:{d*math.cos(ang):.1f}, y:{d*math.sin(ang):.1f}, rotation:{dr.randint(-180,180)}, opacity:0, duration:0.8, ease:"power2.out"}}, {hit});')
                    shakes.append(hit)
            else:
                tw.append(f'tl.set("#{eid}", {{opacity:1}}, {t}); tl.fromTo("#{eid} .in", {{scale:0, transformOrigin:"50% 50%"}}, {{scale:1, duration:0.45, ease:"back.out(2)"}}, {t});')
        elif act == "move":
            x, y = px(a[3], a[4])
            tw.append(f'tl.to("#{eid}", {{x:{round(x,1)}, y:{round(y,1)}, duration:1.8, ease:"power2.inOut"}}, {t});')
            if kind == "unit":   # the formation stretches as it marches
                tw.append(f'tl.to("#{eid} .in", {{scaleX:1.25, scaleY:0.85, transformOrigin:"50% 50%", duration:0.5, ease:"power1.out"}}, {t});'
                          f' tl.to("#{eid} .in", {{scaleX:1, scaleY:1, duration:0.6, ease:"power1.inOut"}}, {round(t + 1.3, 3)});')
        elif act == "fade":
            tw.append(f'tl.to("#{eid}", {{opacity:{a[3]}, duration:0.8}}, {t});')
        elif act == "side":
            f, s = COL[a[3]]
            tw.append(f'tl.to("#{eid} .fill", {{attr:{{fill:"{f}", stroke:"{s if kind == "castle" else f}"}}, duration:0.8}}, {t});')
            if kind == "castle":
                tw.append(f'tl.to("#{eid} .in", {{scale:1.45, transformOrigin:"50% 50%", duration:0.3, ease:"power2.out", yoyo:true, repeat:1}}, {t});')
        elif act == "fall":
            tw.append(f'tl.to("#{eid} .pole", {{rotation:80, transformOrigin:"5% 100%", duration:0.9, ease:"power2.in"}}, {t}); tl.to("#{eid}", {{opacity:0.3, duration:0.6}}, {round(t + 0.6, 3)});')
        elif act == "scatter":
            n = scatter_n[eid]
            for k in range(n):
                ang = rnd.uniform(0, 2 * math.pi); d = rnd.uniform(40, 95)
                tw.append(f'tl.to("#{eid}_p{k}", {{x:{d*math.cos(ang):.1f}, y:{d*math.sin(ang):.1f}, rotation:{rnd.randint(-120,120)}, opacity:0.18, '
                          f'transformOrigin:"50% 50%", duration:{rnd.uniform(1.0,1.6):.2f}, ease:"power2.out"}}, {round(t + k*0.04, 3)});')

    # camera shake at each clash (own wrapper, so it never fights the camera move)
    for t in shakes:
        for j, (dx, dy) in enumerate([(9, -6), (-8, 5), (6, 7), (-5, -4), (3, 2), (0, 0)]):
            tw.append(f'tl.to("#shk", {{x:{dx}, y:{dy}, duration:0.05, ease:"none"}}, {round(t + j * 0.05, 3)});')

    # camera: plate scaled to fill, centred on the action; push-in
    cx = sum(p[0] for p in pts) / len(pts); cy = sum(p[1] for p in pts) / len(pts)
    pw, ph = W, H
    def off(s):
        ox = min(0, max(W - pw * s, W / 2 - cx * s)); oy = min(0, max(H - ph * s, (H * 0.43 if v else H / 2) - cy * s))
        return round(ox, 1), round(oy, 1)
    o0, o1 = off(1.0), off(1.12)
    vert = W < H
    leg_pos = "left: 60px; top: 300px;" if vert else "left: 50px; top: 46px;"
    tit_pos = "right: 60px; top: 170px;" if vert else "right: 60px; top: 40px;"
    icon = lambda sd: ('<svg width="40" height="24" viewBox="-20 -12 40 24">' + shape_svg(SHAPE[sd], COL[sd][0], COL[sd][1], -8, 0, 13)
                       + shape_svg(SHAPE[sd], COL[sd][0], COL[sd][1], 9, 0, 13) + '</svg>')
    legend = "".join(f'<div>{icon(sd)}{esc(tx)}</div>' for sd, tx in sc["legend"])
    return f"""<template>
  <style>
    @font-face {{ font-family: "Amiri"; src: url("assets/fonts/Amiri-Bold.ttf"); font-weight: 700; }}
    #root {{ position: absolute; inset: 0; overflow: hidden; background: #0d0904; }}
    #shk {{ position: absolute; inset: 0; }}
    #tc {{ position: absolute; left: 0; top: 0; width: {pw}px; height: {ph}px; transform-origin: 0 0; }}
    #tc img, #tc svg {{ position: absolute; left: 0; top: 0; width: {pw}px; height: {ph}px; }}
    #tc img {{ filter: sepia(.5) saturate(.75) contrast(1.05) brightness(.9) blur(1.2px); }}
    #tc svg {{ overflow: visible; }}
    .el {{ opacity: 0; }}
    .tl {{ font-family: "Amiri", serif; font-weight: 700; font-size: 34px; fill: #f3e9d2; paint-order: stroke; stroke: rgba(20,12,4,.92); stroke-width: 9px; stroke-linejoin: round; }}
    .ar-p {{ stroke-dasharray: 100 100; }}
    #grade {{ position: absolute; inset: 0; background: radial-gradient(ellipse 80% 75% at 50% 50%, rgba(0,0,0,0) 45%, rgba(10,6,2,.6) 100%), rgba(30,18,4,.2); }}
    #leg {{ position: absolute; {leg_pos} direction: rtl; background: rgba(13,9,4,.74); border: 1px solid rgba(226,184,92,.5); border-radius: 6px; padding: 14px 20px;
      font-family: "Amiri", serif; font-weight: 700; font-size: 29px; color: #f3e9d2; display: flex; flex-direction: column; gap: 8px; }}
    #leg svg {{ margin-left: 12px; vertical-align: middle; }}
    #tit {{ position: absolute; {tit_pos} direction: rtl; text-align: right; font-family: "Amiri", serif; font-weight: 700; color: #f3e9d2; font-size: 56px; text-shadow: 0 2px 16px rgba(0,0,0,.85); }}
    #tit span {{ color: #f2c65e; font-size: 40px; margin-right: 14px; }}
    #cr {{ position: absolute; left: 40px; bottom: 26px; font: 15px/1 "Inter", sans-serif; color: rgba(243,233,210,.8); background: rgba(10,6,2,.55); padding: 6px 10px; border-radius: 4px; direction: ltr; }}
  </style>
  <div id="root" data-composition-id="{cid}" data-width="{W}" data-height="{H}">
    <div id="shk">
      <div id="tc">
        <img src="assets/map/tac_{name}{v}.jpg" alt="" />
        <svg viewBox="0 0 {W} {H}" preserveAspectRatio="none">
          <defs><radialGradient id="gfire"><stop offset="0%" stop-color="#ffcf5a" stop-opacity=".95" /><stop offset="45%" stop-color="#ff6a14" stop-opacity=".55" /><stop offset="100%" stop-color="#ff4a00" stop-opacity="0" /></radialGradient></defs>
          {chr(10).join('          ' + x for x in svg).lstrip()}
        </svg>
      </div>
    </div>
    <div id="grade" data-layout-ignore></div>
    <div id="tit">{esc(sc["title"])}&#8204; <span>{esc(sc["year"])}</span></div>
    <div id="leg">{legend}</div>
    <div id="cr" data-layout-ignore>Imagery: Esri, Maxar, Earthstar Geographics</div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    gsap.set("#tc", {{ x: {o0[0]}, y: {o0[1]}, scale: 1 }});
    tl.fromTo("#root", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.5 }}, 0);
    tl.to("#tc", {{ x: {o1[0]}, y: {o1[1]}, scale: 1.12, duration: {dur}, ease: "sine.inOut" }}, 0);
    tl.fromTo("#tit", {{ opacity: 0, x: 40 }}, {{ opacity: 1, x: 0, duration: 0.7, ease: "power3.out" }}, 0.25);
    tl.fromTo("#leg", {{ opacity: 0, x: -40 }}, {{ opacity: 1, x: 0, duration: 0.7, ease: "power3.out" }}, 0.4);
    {chr(10).join('    ' + x for x in tw).lstrip()}
    tl.set({{}}, {{}}, {dur});
    window.__timelines["{cid}"] = tl;
  </script>
</template>
"""
