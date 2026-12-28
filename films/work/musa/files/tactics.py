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


SCENES = {
    "daraja": {'center': (-3.0, 16.77), 'zoom': 13, 'vcenter': (-3.0, 16.77), 'vzoom': 12.564, 'title': 'قياس الأرض', 'year': 'طول درجةٍ × ٣٦٠', 'legend': [('a', 'ما قيس'), ('c', 'الأرض')], 'els': {'o': ('zone', [(-2.96644, 16.77608), (-2.96695, 16.7705), (-2.96846, 16.76509), (-2.97094, 16.76001), (-2.97429, 16.75543), (-2.97843, 16.75147), (-2.98322, 16.74825), (-2.98852, 16.74589), (-2.99417, 16.74444), (-3.0, 16.74395), (-3.00583, 16.74444), (-3.01148, 16.74589), (-3.01678, 16.74825), (-3.02157, 16.75147), (-3.02571, 16.75543), (-3.02906, 16.76001), (-3.03154, 16.76509), (-3.03305, 16.7705), (-3.03356, 16.77608), (-3.03305, 16.78166), (-3.03154, 16.78707), (-3.02906, 16.79215), (-3.02571, 16.79673), (-3.02157, 16.80069), (-3.01678, 16.80391), (-3.01148, 16.80627), (-3.00583, 16.80772), (-3.0, 16.80821), (-2.99417, 16.80772), (-2.98852, 16.80627), (-2.98322, 16.80391), (-2.97843, 16.80069), (-2.97429, 16.79673), (-2.97094, 16.79215), (-2.96846, 16.78707), (-2.96695, 16.78166)], 'n'), 'i': ('zone', [(-2.96881, 16.77608), (-2.96928, 16.7709), (-2.97069, 16.76587), (-2.97299, 16.76115), (-2.97611, 16.75688), (-2.97995, 16.7532), (-2.9844, 16.75022), (-2.98933, 16.74802), (-2.99458, 16.74667), (-3.0, 16.74622), (-3.00542, 16.74667), (-3.01067, 16.74802), (-3.0156, 16.75022), (-3.02005, 16.7532), (-3.02389, 16.75688), (-3.02701, 16.76115), (-3.02931, 16.76587), (-3.03072, 16.7709), (-3.03119, 16.77608), (-3.03072, 16.78127), (-3.02931, 16.78629), (-3.02701, 16.79101), (-3.02389, 16.79528), (-3.02005, 16.79896), (-3.0156, 16.80194), (-3.01067, 16.80414), (-3.00542, 16.80549), (-3.0, 16.80594), (-2.99458, 16.80549), (-2.98933, 16.80414), (-2.9844, 16.80194), (-2.97995, 16.79896), (-2.97611, 16.79528), (-2.97299, 16.79101), (-2.97069, 16.78629), (-2.96928, 16.78127)], 'c'), 'l1': ('label', -3.0, 16.81993, 'درجةٌ واحدة: ٦٦ ميلًا وثلثان', 'plain'), 'r0': ('zone', [(-2.99941, 16.77608), (-2.99941, 16.7946), (-2.99941, 16.81312), (-3.00059, 16.81312), (-3.00059, 16.7946), (-3.00059, 16.77608)], 'a'), 'r1': ('zone', [(-2.99941, 16.776), (-2.99672, 16.79434), (-2.99403, 16.81268), (-2.9952, 16.81284), (-2.99789, 16.7945), (-3.00059, 16.77616)], 'a'), 'l2': ('label', -3.0, 16.73185, 'المحيط: ٢٤ ألف ميل', 'plain'), 'k0': ('zone', [(-2.99941, 16.8033), (-2.99941, 16.80632), (-2.99941, 16.80934), (-3.00059, 16.80934), (-3.00059, 16.80632), (-3.00059, 16.8033)], 'a'), 'k1': ('zone', [(-2.99448, 16.80278), (-2.99393, 16.80576), (-2.99338, 16.80874), (-2.99455, 16.80894), (-2.9951, 16.80596), (-2.99565, 16.80298)], 'a'), 'k2': ('zone', [(-2.98972, 16.80146), (-2.98864, 16.8043), (-2.98756, 16.80714), (-2.98867, 16.80753), (-2.98975, 16.80469), (-2.99083, 16.80185)], 'a'), 'k3': ('zone', [(-2.98527, 16.79937), (-2.98369, 16.80199), (-2.98211, 16.8046), (-2.98314, 16.80517), (-2.98472, 16.80255), (-2.9863, 16.79993)], 'a'), 'k4': ('zone', [(-2.98127, 16.79657), (-2.97924, 16.79888), (-2.97721, 16.8012), (-2.97812, 16.80193), (-2.98015, 16.79961), (-2.98218, 16.79729)], 'a'), 'k5': ('zone', [(-2.97784, 16.79314), (-2.97542, 16.79508), (-2.973, 16.79703), (-2.97377, 16.7979), (-2.97618, 16.79595), (-2.9786, 16.79401)], 'a'), 'k6': ('zone', [(-2.97509, 16.7892), (-2.97235, 16.79071), (-2.96961, 16.79222), (-2.97021, 16.7932), (-2.97294, 16.79169), (-2.97568, 16.79018)], 'a'), 'k7': ('zone', [(-2.97308, 16.78486), (-2.97012, 16.78589), (-2.96715, 16.78693), (-2.96755, 16.78799), (-2.97052, 16.78696), (-2.97349, 16.78592)], 'a'), 'k8': ('zone', [(-2.9719, 16.78025), (-2.96879, 16.78077), (-2.96568, 16.7813), (-2.96589, 16.78242), (-2.969, 16.78189), (-2.97211, 16.78137)], 'a'), 'k9': ('zone', [(-2.97157, 16.77551), (-2.96841, 16.77551), (-2.96526, 16.77551), (-2.96526, 16.77665), (-2.96841, 16.77665), (-2.97157, 16.77665)], 'a'), 'k10': ('zone', [(-2.97211, 16.7708), (-2.969, 16.77027), (-2.96589, 16.76975), (-2.96568, 16.77086), (-2.96879, 16.77139), (-2.9719, 16.77191)], 'a'), 'k11': ('zone', [(-2.97349, 16.76624), (-2.97052, 16.7652), (-2.96755, 16.76417), (-2.96715, 16.76524), (-2.97012, 16.76627), (-2.97308, 16.76731)], 'a'), 'k12': ('zone', [(-2.97568, 16.76198), (-2.97294, 16.76047), (-2.97021, 16.75896), (-2.96961, 16.75994), (-2.97235, 16.76145), (-2.97509, 16.76296)], 'a'), 'k13': ('zone', [(-2.9786, 16.75815), (-2.97618, 16.75621), (-2.97377, 16.75426), (-2.973, 16.75513), (-2.97542, 16.75708), (-2.97784, 16.75902)], 'a'), 'k14': ('zone', [(-2.98218, 16.75487), (-2.98015, 16.75255), (-2.97812, 16.75023), (-2.97721, 16.75096), (-2.97924, 16.75328), (-2.98127, 16.75559)], 'a'), 'k15': ('zone', [(-2.9863, 16.75223), (-2.98472, 16.74961), (-2.98314, 16.74699), (-2.98211, 16.74755), (-2.98369, 16.75017), (-2.98527, 16.75279)], 'a'), 'k16': ('zone', [(-2.99083, 16.75031), (-2.98975, 16.74747), (-2.98867, 16.74463), (-2.98756, 16.74501), (-2.98864, 16.74786), (-2.98972, 16.7507)], 'a'), 'k17': ('zone', [(-2.99565, 16.74918), (-2.9951, 16.7462), (-2.99455, 16.74322), (-2.99338, 16.74342), (-2.99393, 16.7464), (-2.99448, 16.74937)], 'a'), 'k18': ('zone', [(-3.00059, 16.74886), (-3.00059, 16.74584), (-3.00059, 16.74281), (-2.99941, 16.74281), (-2.99941, 16.74584), (-2.99941, 16.74886)], 'a'), 'k19': ('zone', [(-3.00552, 16.74937), (-3.00607, 16.7464), (-3.00662, 16.74342), (-3.00545, 16.74322), (-3.0049, 16.7462), (-3.00435, 16.74918)], 'a'), 'k20': ('zone', [(-3.01028, 16.7507), (-3.01136, 16.74786), (-3.01244, 16.74501), (-3.01133, 16.74463), (-3.01025, 16.74747), (-3.00917, 16.75031)], 'a'), 'k21': ('zone', [(-3.01473, 16.75279), (-3.01631, 16.75017), (-3.01789, 16.74755), (-3.01686, 16.74699), (-3.01528, 16.74961), (-3.0137, 16.75223)], 'a'), 'k22': ('zone', [(-3.01873, 16.75559), (-3.02076, 16.75328), (-3.02279, 16.75096), (-3.02188, 16.75023), (-3.01985, 16.75255), (-3.01782, 16.75487)], 'a'), 'k23': ('zone', [(-3.02216, 16.75902), (-3.02458, 16.75708), (-3.027, 16.75513), (-3.02623, 16.75426), (-3.02382, 16.75621), (-3.0214, 16.75815)], 'a'), 'k24': ('zone', [(-3.02491, 16.76296), (-3.02765, 16.76145), (-3.03039, 16.75994), (-3.02979, 16.75896), (-3.02706, 16.76047), (-3.02432, 16.76198)], 'a'), 'k25': ('zone', [(-3.02692, 16.76731), (-3.02988, 16.76627), (-3.03285, 16.76524), (-3.03245, 16.76417), (-3.02948, 16.7652), (-3.02651, 16.76624)], 'a'), 'k26': ('zone', [(-3.0281, 16.77191), (-3.03121, 16.77139), (-3.03432, 16.77086), (-3.03411, 16.76975), (-3.031, 16.77027), (-3.02789, 16.7708)], 'a'), 'k27': ('zone', [(-3.02843, 16.77665), (-3.03159, 16.77665), (-3.03474, 16.77665), (-3.03474, 16.77551), (-3.03159, 16.77551), (-3.02843, 16.77551)], 'a'), 'k28': ('zone', [(-3.02789, 16.78137), (-3.031, 16.78189), (-3.03411, 16.78242), (-3.03432, 16.7813), (-3.03121, 16.78077), (-3.0281, 16.78025)], 'a'), 'k29': ('zone', [(-3.02651, 16.78592), (-3.02948, 16.78696), (-3.03245, 16.78799), (-3.03285, 16.78693), (-3.02988, 16.78589), (-3.02692, 16.78486)], 'a'), 'k30': ('zone', [(-3.02432, 16.79018), (-3.02706, 16.79169), (-3.02979, 16.7932), (-3.03039, 16.79222), (-3.02765, 16.79071), (-3.02491, 16.7892)], 'a'), 'k31': ('zone', [(-3.0214, 16.79401), (-3.02382, 16.79595), (-3.02623, 16.7979), (-3.027, 16.79703), (-3.02458, 16.79508), (-3.02216, 16.79314)], 'a'), 'k32': ('zone', [(-3.01782, 16.79729), (-3.01985, 16.79961), (-3.02188, 16.80193), (-3.02279, 16.8012), (-3.02076, 16.79888), (-3.01873, 16.79657)], 'a'), 'k33': ('zone', [(-3.0137, 16.79993), (-3.01528, 16.80255), (-3.01686, 16.80517), (-3.01789, 16.8046), (-3.01631, 16.80199), (-3.01473, 16.79937)], 'a'), 'k34': ('zone', [(-3.00917, 16.80185), (-3.01025, 16.80469), (-3.01133, 16.80753), (-3.01244, 16.80714), (-3.01136, 16.8043), (-3.01028, 16.80146)], 'a'), 'k35': ('zone', [(-3.00435, 16.80298), (-3.0049, 16.80596), (-3.00545, 16.80894), (-3.00662, 16.80874), (-3.00607, 16.80576), (-3.00552, 16.80278)], 'a')}, 'acts': [(0.0, 'show', 'o'), (0.0, 'show', 'i'), (0.3, 'show', 'r0'), (0.8, 'show', 'r1'), (1.0, 'show', 'l1'), ('@أربعةٌ', 'show', 'l2'), ('@الدائرة+0.00', 'show', 'k0'), ('@الدائرة+0.05', 'show', 'k1'), ('@الدائرة+0.10', 'show', 'k2'), ('@الدائرة+0.15', 'show', 'k3'), ('@الدائرة+0.20', 'show', 'k4'), ('@الدائرة+0.25', 'show', 'k5'), ('@الدائرة+0.30', 'show', 'k6'), ('@الدائرة+0.35', 'show', 'k7'), ('@الدائرة+0.40', 'show', 'k8'), ('@الدائرة+0.45', 'show', 'k9'), ('@الدائرة+0.50', 'show', 'k10'), ('@الدائرة+0.55', 'show', 'k11'), ('@الدائرة+0.60', 'show', 'k12'), ('@الدائرة+0.65', 'show', 'k13'), ('@الدائرة+0.70', 'show', 'k14'), ('@الدائرة+0.75', 'show', 'k15'), ('@الدائرة+0.80', 'show', 'k16'), ('@الدائرة+0.85', 'show', 'k17'), ('@الدائرة+0.90', 'show', 'k18'), ('@الدائرة+0.95', 'show', 'k19'), ('@الدائرة+1.00', 'show', 'k20'), ('@الدائرة+1.05', 'show', 'k21'), ('@الدائرة+1.10', 'show', 'k22'), ('@الدائرة+1.15', 'show', 'k23'), ('@الدائرة+1.20', 'show', 'k24'), ('@الدائرة+1.25', 'show', 'k25'), ('@الدائرة+1.30', 'show', 'k26'), ('@الدائرة+1.35', 'show', 'k27'), ('@الدائرة+1.40', 'show', 'k28'), ('@الدائرة+1.45', 'show', 'k29'), ('@الدائرة+1.50', 'show', 'k30'), ('@الدائرة+1.55', 'show', 'k31'), ('@الدائرة+1.60', 'show', 'k32'), ('@الدائرة+1.65', 'show', 'k33'), ('@الدائرة+1.70', 'show', 'k34'), ('@الدائرة+1.75', 'show', 'k35')]},
    "awwama": {'center': (-3.0, 16.77), 'zoom': 13, 'vcenter': (-3.0, 16.77), 'vzoom': 12.564, 'title': 'آلةٌ تعمل وحدها', 'year': 'الماء يحرّك العوّامة، والعوّامة تحرّك الصمّام', 'legend': [('c', 'العوّامة'), ('a', 'الصمّام'), ('b', 'الماء')], 'els': {'w1': ('zone', [(-3.03751, 16.80821), (-3.03514, 16.80821), (-3.03514, 16.74395), (-3.03751, 16.74395)], 'n'), 'w2': ('zone', [(-2.96486, 16.80821), (-2.96249, 16.80821), (-2.96249, 16.74395), (-2.96486, 16.74395)], 'n'), 'b1': ('zone', [(-3.03751, 16.74622), (-3.00434, 16.74622), (-3.00434, 16.74395), (-3.03751, 16.74395)], 'n'), 'b2': ('zone', [(-2.99566, 16.74622), (-2.96249, 16.74622), (-2.96249, 16.74395), (-2.99566, 16.74395)], 'n'), 'wt': ('zone', [(-3.03494, 16.77684), (-2.96506, 16.77684), (-2.96506, 16.7464), (-3.03494, 16.7464)], 'b'), 'cn': ('zone', [(-3.00592, 16.75151), (-2.99408, 16.75151), (-3.0, 16.74281)], 'a'), 'rd': ('zone', [(-3.00079, 16.77608), (-2.99921, 16.77608), (-2.99921, 16.75151), (-3.00079, 16.75151)], 'n'), 'fl': ('zone', [(-2.98737, 16.77797), (-2.98756, 16.77699), (-2.98813, 16.77603), (-2.98906, 16.77514), (-2.99032, 16.77433), (-2.99188, 16.77363), (-2.99368, 16.77306), (-2.99568, 16.77264), (-2.99781, 16.77239), (-3.0, 16.7723), (-3.00219, 16.77239), (-3.00432, 16.77264), (-3.00632, 16.77306), (-3.00812, 16.77363), (-3.00968, 16.77433), (-3.01094, 16.77514), (-3.01187, 16.77603), (-3.01244, 16.77699), (-3.01263, 16.77797), (-3.01244, 16.77896), (-3.01187, 16.77991), (-3.01094, 16.78081), (-3.00968, 16.78162), (-3.00812, 16.78231), (-3.00632, 16.78288), (-3.00432, 16.7833), (-3.00219, 16.78356), (-3.0, 16.78364), (-2.99781, 16.78356), (-2.99568, 16.7833), (-2.99368, 16.78288), (-2.99188, 16.78231), (-2.99032, 16.78162), (-2.98906, 16.78081), (-2.98813, 16.77991), (-2.98756, 16.77896)], 'c'), 'l1': ('label', -2.97671, 16.78251, 'عوّامة', 'plain'), 'l2': ('label', -2.97789, 16.7534, 'صمّام مخروطيّ', 'plain'), 'l3': ('label', -3.02329, 16.75529, 'الماء', 'plain')}, 'acts': [(0.0, 'show', 'w1'), (0.0, 'show', 'w2'), (0.0, 'show', 'b1'), (0.0, 'show', 'b2'), (0.5, 'show', 'wt'), (0.5, 'show', 'l3'), ('@عوّامةً', 'show', 'fl'), ('@عوّامةً', 'show', 'l1'), ('@وصمّامًا', 'show', 'rd'), ('@وصمّامًا', 'show', 'cn'), ('@وصمّامًا', 'show', 'l2')]},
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
    <div id="cr" data-layout-ignore>{"" if name in ('daraja', 'awwama') else "Imagery: Esri, Maxar, Earthstar Geographics"}</div>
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
