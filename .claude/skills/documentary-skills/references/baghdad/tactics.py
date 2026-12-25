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
COL = {"a": ("#e9b949", "#2a1a06"), "b": ("#8fa3b8", "#0f151b"), "c": ("#7fb08a", "#0e1a10"), "n": ("#d8c7a0", "#2a2216")}
SHAPE = {"a": "sq", "b": "ci", "c": "tri", "n": "dia"}


SCENES = {
    "search": {'center': (44.6, 33.9), 'zoom': 7.0, 'vcenter': (44.2, 34.0), 'vzoom': 6.95, 'title': 'البحث عن مكان', 'year': '١٤٥هـ', 'legend': [('a', 'المنصور وجنده')], 'els': {'kf': ('castle', 44.4, 32.03, 'n'), 'l1': ('label', 45.6, 31.75, 'الكوفة', 'plain'), 'a1': ('unit', 44.2, 32.75, 'a', 'sq', 6), 'ar': ('arrow', [(43.9, 33.0), (42.7, 34.6), (42.95, 36.0)], 'a'), 'ms': ('castle', 43.13, 36.34, 'n'), 'l2': ('label', 44.5, 36.5, 'الموصل', 'plain')}, 'acts': [('@الكوفة', 'show', 'kf'), ('@الكوفة', 'show', 'l1'), ('@فخرج', 'show', 'a1'), ('@فخرج', 'show', 'ar'), ('@يرتاد', 'move', 'a1', 43.35, 35.75), ('@الموصل.', 'show', 'ms'), ('@الموصل.', 'show', 'l2')]},
    "rivers": {'center': (43.6, 33.6), 'zoom': 6.45, 'vcenter': (43.6, 33.6), 'vzoom': 6.4, 'title': 'ميرةٌ من كل جهة', 'year': '١٤٥هـ', 'legend': [('a', 'موضع بغداد'), ('n', 'سفن الميرة')], 'els': {'bg': ('ring', 44.36, 33.33, 34, 'a'), 'l0': ('label', 46.3, 33.9, 'بغداد', 'plain'), 'ar1': ('arrow', [(39.2, 35.7), (40.8, 34.9), (43.6, 33.6)], 'n'), 's1': ('ship', 39.0, 35.9, 'n'), 'l1': ('label', 37.6, 34.7, 'الشام', 'plain'), 'ar2': ('arrow', [(48.3, 30.3), (46.9, 31.6), (44.9, 32.8)], 'n'), 's2': ('ship', 48.9, 29.6, 'n'), 'l2': ('label', 49.4, 31.3, 'البصرة', 'plain'), 'ar3': ('arrow', [(43.1, 36.9), (43.0, 35.2), (44.1, 34.0)], 'n'), 's3': ('ship', 43.0, 37.2, 'n'), 'l3': ('label', 44.9, 36.6, 'الموصل', 'plain'), 'l4': ('label', 44.6, 39.6, 'أرمينية', 'plain')}, 'acts': [(0.0, 'show', 'bg'), (0.0, 'show', 'l0'), ('@الشام', 'show', 'l1'), ('@الشام', 'show', 's1'), ('@الفرات،', 'show', 'ar1'), ('@الفرات،', 'move', 's1', 42.4, 34.3), ('@الهند', 'show', 's2'), ('@والبصرة', 'show', 'l2'), ('@والبصرة', 'show', 'ar2'), ('@دجلة،', 'move', 's2', 46.4, 31.9), ('@أرمينية', 'show', 'l4'), ('@والموصل.', 'show', 'l3'), ('@والموصل.', 'show', 's3'), ('@والموصل.', 'show', 'ar3'), ('@والموصل.', 'move', 's3', 43.3, 34.9)]},
    "plan": {'center': (44.36, 33.34), 'zoom': 13, 'vcenter': (44.36, 33.34), 'vzoom': 13, 'title': 'خطوطٌ من نار', 'year': '١٤٥هـ', 'legend': [('a', 'رسم المدينة')], 'els': {'w': ('ring', 44.36, 33.34, 300, 'a'), 'w2': ('ring', 44.36, 33.34, 150, 'a'), 'rv': ('zone', [(44.43381, 33.42891), (44.44926, 33.38302), (44.43381, 33.33426), (44.44583, 33.28837), (44.43553, 33.19659), (44.48016, 33.19659), (44.46986, 33.28837), (44.45613, 33.33426), (44.4733, 33.38302), (44.45613, 33.42891)], 'b'), 'lr': ('label', 44.46042, 33.35291, 'دجلة', 'plain'), 'f0': ('fire', 44.41047, 33.33145, 0.8), 'f1': ('fire', 44.40271, 33.31597, 0.8), 'f2': ('fire', 44.38845, 33.30414, 0.8), 'f3': ('fire', 44.36986, 33.29777, 0.8), 'f4': ('fire', 44.34977, 33.29783, 0.8), 'f5': ('fire', 44.33123, 33.30432, 0.8), 'f6': ('fire', 44.31708, 33.31623, 0.8), 'f7': ('fire', 44.30945, 33.33176, 0.8), 'f8': ('fire', 44.30953, 33.34855, 0.8), 'f9': ('fire', 44.31729, 33.36403, 0.8), 'f10': ('fire', 44.33155, 33.37586, 0.8), 'f11': ('fire', 44.35014, 33.38223, 0.8), 'f12': ('fire', 44.37023, 33.38217, 0.8), 'f13': ('fire', 44.38877, 33.37568, 0.8), 'f14': ('fire', 44.40292, 33.36377, 0.8), 'f15': ('fire', 44.41055, 33.34824, 0.8)}, 'acts': [(0.0, 'show', 'w'), (0.0, 'show', 'w2'), (0.0, 'show', 'rv'), (0.0, 'show', 'lr'), ('@ونظر', 'show', 'f0'), ('@ونظر', 'show', 'f1'), ('@ونظر', 'show', 'f2'), ('@ونظر', 'show', 'f3'), ('@ونظر', 'show', 'f4'), ('@ونظر', 'show', 'f5'), ('@ونظر', 'show', 'f6'), ('@ونظر', 'show', 'f7'), ('@والنار', 'show', 'f8'), ('@والنار', 'show', 'f9'), ('@والنار', 'show', 'f10'), ('@والنار', 'show', 'f11'), ('@والنار', 'show', 'f12'), ('@والنار', 'show', 'f13'), ('@والنار', 'show', 'f14'), ('@والنار', 'show', 'f15')]},
    "gates": {'center': (44.36, 33.34), 'zoom': 13, 'vcenter': (44.36, 33.34), 'vzoom': 13, 'title': 'المدينة المدوّرة', 'year': 'أربعة أبواب', 'legend': [('a', 'سور بغداد وأبوابها')], 'els': {'w': ('walls', [(44.4115, 33.34), (44.40974, 33.32886), (44.4046, 33.31849), (44.39642, 33.30958), (44.38575, 33.30274), (44.37333, 33.29844), (44.36, 33.29698), (44.34667, 33.29844), (44.33425, 33.30274), (44.32358, 33.30958), (44.3154, 33.31849), (44.31026, 33.32886), (44.3085, 33.34), (44.31026, 33.35114), (44.3154, 33.36151), (44.32358, 33.37042), (44.33425, 33.37726), (44.34667, 33.38156), (44.36, 33.38302), (44.37333, 33.38156), (44.38575, 33.37726), (44.39642, 33.37042), (44.4046, 33.36151), (44.40974, 33.35114)], 'a'), 'w2': ('zone', [(44.38575, 33.34), (44.38379, 33.33177), (44.37821, 33.32479), (44.36985, 33.32013), (44.36, 33.31849), (44.35015, 33.32013), (44.34179, 33.32479), (44.33621, 33.33177), (44.33425, 33.34), (44.33621, 33.34823), (44.34179, 33.35521), (44.35015, 33.35987), (44.36, 33.36151), (44.36985, 33.35987), (44.37821, 33.35521), (44.38379, 33.34823)], 'n'), 'cq': ('castle', 44.36, 33.34, 'a'), 'rv': ('zone', [(44.43381, 33.42891), (44.44926, 33.38302), (44.43381, 33.33426), (44.44583, 33.28837), (44.43553, 33.19659), (44.48016, 33.19659), (44.46986, 33.28837), (44.45613, 33.33426), (44.4733, 33.38302), (44.45613, 33.42891)], 'b'), 'lr': ('label', 44.46042, 33.35291, 'دجلة', 'plain'), 'g1': ('castle', 44.32361, 33.3096, 'a'), 'g2': ('castle', 44.32361, 33.3704, 'a'), 'g3': ('castle', 44.39639, 33.3096, 'a'), 'g4': ('castle', 44.39639, 33.3704, 'a'), 'l1': ('label', 44.29854, 33.30816, 'باب الكوفة', 'plain'), 'l2': ('label', 44.29854, 33.36897, 'باب الشام', 'plain'), 'l3': ('label', 44.42043, 33.30816, 'باب البصرة', 'plain'), 'l4': ('label', 44.42043, 33.36897, 'باب خراسان', 'plain'), 'r1': ('arrow', [(44.3085, 33.27116), (44.31502, 33.2855), (44.32189, 33.30243)], 'n'), 'r2': ('arrow', [(44.3085, 33.40884), (44.31502, 33.3945), (44.32189, 33.37757)], 'n'), 'r3': ('arrow', [(44.4115, 33.27116), (44.40498, 33.2855), (44.39811, 33.30243)], 'n'), 'r4': ('arrow', [(44.4115, 33.40884), (44.40498, 33.3945), (44.39811, 33.37757)], 'n')}, 'acts': [(0.0, 'show', 'w'), (0.0, 'show', 'w2'), (0.0, 'show', 'rv'), (0.0, 'show', 'lr'), (0.0, 'show', 'cq'), ('@الحجاز', 'show', 'r1'), ('@الكوفة،', 'show', 'g1'), ('@الكوفة،', 'show', 'l1'), ('@المغرب', 'show', 'r2'), ('@الشام،', 'show', 'g2'), ('@الشام،', 'show', 'l2'), ('@الأهواز', 'show', 'r3'), ('@البصرة،', 'show', 'g3'), ('@البصرة،', 'show', 'l3'), ('@المشرق', 'show', 'r4'), ('@خراسان.', 'show', 'g4'), ('@خراسان.', 'show', 'l4')]},
    "spread": {'center': (44.36, 33.34), 'zoom': 13, 'vcenter': (44.36, 33.34), 'vzoom': 13, 'title': 'خارج الدائرة', 'year': '', 'legend': [('a', 'المدينة المدوّرة'), ('n', 'الأسواق والأحياء الجديدة')], 'els': {'w': ('walls', [(44.38918, 33.35291), (44.38819, 33.3466), (44.38527, 33.34072), (44.38064, 33.33567), (44.37459, 33.33179), (44.36755, 33.32936), (44.36, 33.32853), (44.35245, 33.32936), (44.34541, 33.33179), (44.33936, 33.33567), (44.33473, 33.34072), (44.33181, 33.3466), (44.33082, 33.35291), (44.33181, 33.35922), (44.33473, 33.3651), (44.33936, 33.37015), (44.34541, 33.37402), (44.35245, 33.37646), (44.36, 33.37729), (44.36755, 33.37646), (44.37459, 33.37402), (44.38064, 33.37015), (44.38527, 33.3651), (44.38819, 33.35922)], 'a'), 'rv': ('zone', [(44.43381, 33.42891), (44.44926, 33.38302), (44.43381, 33.33426), (44.44583, 33.28837), (44.43553, 33.19659), (44.48016, 33.19659), (44.46986, 33.28837), (44.45613, 33.33426), (44.4733, 33.38302), (44.45613, 33.42891)], 'b'), 'lr': ('label', 44.46042, 33.35291, 'دجلة', 'plain'), 'cv': ('caravan', 44.36, 33.3314, 5, 90), 'k1': ('zone', [(44.3188, 33.32136), (44.4012, 33.32136), (44.40463, 33.29267), (44.31537, 33.29267)], 'n'), 'l1': ('label', 44.36, 33.30558, 'الأسواق', 'plain'), 'z2': ('zone', [(44.28447, 33.37585), (44.32052, 33.37585), (44.32052, 33.3314), (44.28447, 33.3314)], 'n'), 'z3': ('zone', [(44.33253, 33.4031), (44.39433, 33.4031), (44.39433, 33.38302), (44.33253, 33.38302)], 'n')}, 'acts': [(0.0, 'show', 'w'), (0.0, 'show', 'rv'), (0.0, 'show', 'lr'), (0.0, 'show', 'cv'), ('@بنقلها', 'move', 'cv', 44.36, 33.31132), ('@خارج', 'show', 'k1'), ('@خارج', 'show', 'l1'), ('@وخرجت', 'show', 'z2'), ('@وصارت', 'show', 'z3')]},
    "mongol": {'center': (46.6, 34.0), 'zoom': 6.6, 'vcenter': (46.3, 34.0), 'vzoom': 6.5, 'title': 'سقوط بغداد', 'year': '٦٥٦هـ', 'legend': [('a', 'بغداد'), ('b', 'جيش هولاكو')], 'els': {'bg': ('castle', 44.36, 33.33, 'a'), 'l0': ('label', 44.3, 32.35, 'بغداد', 'plain'), 'b1': ('unit', 50.2, 35.3, 'b', 'ci', 12), 'b2': ('unit', 50.6, 33.8, 'b', 'ci', 12), 'b3': ('unit', 47.8, 36.6, 'b', 'ci', 12), 'ar': ('arrow', [(49.6, 34.9), (47.6, 34.9), (45.4, 33.7)], 'b'), 'rg': ('ring', 44.36, 33.33, 78, 'b')}, 'acts': [(0.0, 'show', 'bg'), (0.0, 'show', 'l0'), (0.0, 'show', 'b1'), (0.0, 'show', 'b2'), (0.0, 'show', 'b3'), ('@سنة', 'show', 'ar'), ('@ستٍّ', 'move', 'b1', 45.9, 33.9), ('@ستٍّ', 'move', 'b2', 45.8, 32.9), ('@ستٍّ', 'move', 'b3', 44.6, 34.6), ('@دخل', 'show', 'rg')]},
    "leave": {'center': (46.6, 34.0), 'zoom': 6.6, 'vcenter': (46.3, 34.0), 'vzoom': 6.5, 'title': 'الرحيل', 'year': '٦٥٦هـ', 'legend': [('a', 'بغداد'), ('b', 'جيش هولاكو')], 'els': {'bg': ('castle', 44.36, 33.33, 'a'), 'l0': ('label', 44.3, 32.35, 'بغداد', 'plain'), 'b1': ('unit', 45.9, 33.9, 'b', 'ci', 12), 'b2': ('unit', 45.6, 34.6, 'b', 'ci', 12)}, 'acts': [(0.0, 'show', 'bg'), (0.0, 'show', 'l0'), (0.0, 'show', 'b1'), (0.0, 'show', 'b2'), ('@هولاكو', 'move', 'b1', 50.4, 35.4), ('@هولاكو', 'move', 'b2', 49.0, 36.6)]},
    "trace": {'center': (44.36, 33.34), 'zoom': 13, 'vcenter': (44.36, 33.34), 'vzoom': 13, 'title': 'ما بقي من الدائرة', 'year': 'اليوم', 'legend': [('a', 'المدينة المدوّرة')], 'els': {'w': ('walls', [(44.4115, 33.34), (44.40974, 33.32886), (44.4046, 33.31849), (44.39642, 33.30958), (44.38575, 33.30274), (44.37333, 33.29844), (44.36, 33.29698), (44.34667, 33.29844), (44.33425, 33.30274), (44.32358, 33.30958), (44.3154, 33.31849), (44.31026, 33.32886), (44.3085, 33.34), (44.31026, 33.35114), (44.3154, 33.36151), (44.32358, 33.37042), (44.33425, 33.37726), (44.34667, 33.38156), (44.36, 33.38302), (44.37333, 33.38156), (44.38575, 33.37726), (44.39642, 33.37042), (44.4046, 33.36151), (44.40974, 33.35114)], 'a'), 'w2': ('zone', [(44.38575, 33.34), (44.38379, 33.33177), (44.37821, 33.32479), (44.36985, 33.32013), (44.36, 33.31849), (44.35015, 33.32013), (44.34179, 33.32479), (44.33621, 33.33177), (44.33425, 33.34), (44.33621, 33.34823), (44.34179, 33.35521), (44.35015, 33.35987), (44.36, 33.36151), (44.36985, 33.35987), (44.37821, 33.35521), (44.38379, 33.34823)], 'n'), 'rv': ('zone', [(44.43381, 33.42891), (44.44926, 33.38302), (44.43381, 33.33426), (44.44583, 33.28837), (44.43553, 33.19659), (44.48016, 33.19659), (44.46986, 33.28837), (44.45613, 33.33426), (44.4733, 33.38302), (44.45613, 33.42891)], 'b'), 'lr': ('label', 44.46042, 33.35291, 'دجلة', 'plain'), 'g1': ('castle', 44.32361, 33.3096, 'a'), 'g2': ('castle', 44.32361, 33.3704, 'a'), 'g3': ('castle', 44.39639, 33.3096, 'a'), 'g4': ('castle', 44.39639, 33.3704, 'a'), 'cq': ('castle', 44.36, 33.34, 'a')}, 'acts': [(0.0, 'show', 'w'), (0.0, 'show', 'w2'), (0.0, 'show', 'rv'), (0.0, 'show', 'lr'), (0.0, 'show', 'cq'), (0.0, 'show', 'g1'), (0.0, 'show', 'g2'), (0.0, 'show', 'g3'), (0.0, 'show', 'g4'), ('@سورٌ', 'fade', 'w', 0.06), ('@باب،', 'fade', 'g1', 0.0), ('@باب،', 'fade', 'g2', 0.0), ('@باب،', 'fade', 'g3', 0.0), ('@باب،', 'fade', 'g4', 0.0), ('@أثرٌ', 'fade', 'cq', 0.0), ('@أثرٌ', 'fade', 'w2', 0.05)]},
}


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
                svg.append(f'<g id="{eid}" class="el"><path class="fill" d="{d}" fill="{f}" fill-opacity=".38" stroke="{f}" stroke-width="5" stroke-dasharray="14 8" stroke-linejoin="round" /></g>')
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
    <div id="tit">{esc(sc["title"])}<span>{esc(sc["year"])}</span></div>
    <div id="leg">{legend}</div>
    <div id="cr" data-layout-ignore>{"" if name in ("plan", "gates", "spread", "trace") else "Imagery: Esri, Maxar, Earthstar Geographics"}</div>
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
