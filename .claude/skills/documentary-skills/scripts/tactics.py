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


def _coast_zone():
    coast = [(35.195, 33.27), (35.07, 32.92), (34.99, 32.82), (34.89, 32.50), (34.81, 32.20), (34.75, 32.05)]
    sea = [(x - 0.06, y) for x, y in coast]
    land = [(x + 0.13, y) for x, y in reversed(coast)]
    return sea + land


SCENES = {
    # s01: one army at the water, one marching thirsty; they meet
    "intro_lake": dict(
        center=(35.45, 32.785), zoom=12.0, title="قرب بحيرة طبرية", year="٥٨٣هـ",
        legend=[("a", "جيش صلاح الدين"), ("b", "الصليبيون")],
        els={
            "lake_l": ("label", 35.585, 32.745, "بحيرة طبرية", "plain"),
            "w1": ("well", 35.545, 32.765), "w2": ("well", 35.515, 32.748),
            "a1": ("unit", 35.535, 32.778, "a"), "a2": ("unit", 35.548, 32.795, "a"), "a3": ("unit", 35.522, 32.792, "a"),
            "b1": ("unit", 35.300, 32.765, "b"), "b2": ("unit", 35.312, 32.750, "b"), "b3": ("unit", 35.290, 32.748, "b"),
            "ar_b": ("arrow", [(35.32, 32.755), (35.37, 32.78), (35.43, 32.795)], "b"),
            "ar_a": ("arrow", [(35.52, 32.785), (35.49, 32.795), (35.455, 32.797)], "a"),
            "cl": ("clash", 35.445, 32.797, 1.2),
        },
        acts=[(0.0, "show", "lake_l"), (0.02, "show", "w1"), (0.03, "show", "w2"),
              (0.05, "show", "a1"), (0.06, "show", "a2"), (0.07, "show", "a3"),
              (0.14, "show", "b1"), (0.15, "show", "b2"), (0.16, "show", "b3"), (0.20, "show", "ar_b"),
              (0.26, "move", "b1", 35.420, 32.800), (0.26, "move", "b2", 35.428, 32.788), (0.26, "move", "b3", 35.412, 32.786),
              (0.44, "show", "ar_a"), (0.48, "move", "a2", 35.462, 32.804), (0.48, "move", "a3", 35.458, 32.790),
              (0.62, "show", "cl"), (0.80, "scatter", "b1"), (0.82, "scatter", "b3")]),
    # s03: three campaigns from Damascus to Egypt; the Franks covet Egypt too
    "egypt_campaigns": dict(
        center=(33.8, 31.6), zoom=7.5, title="ثلاث حملات إلى مصر", year="٥٥٩–٥٦٤هـ",
        legend=[("a", "جيش نور الدين بقيادة شيركوه"), ("b", "الصليبيون"), ("c", "الدولة الفاطمية")],
        els={
            "dam": ("castle", 36.29, 33.51, "a"), "dam_l": ("label", 36.29, 33.51, "دمشق", "right"),
            "cai": ("castle", 31.24, 30.05, "c"), "cai_l": ("label", 31.24, 30.05, "القاهرة", "left"),
            "qud": ("castle", 35.23, 31.78, "b"), "qud_l": ("label", 35.23, 31.78, "القدس", "right"),
            "c1": ("unit", 31.45, 30.35, "c"), "c2": ("unit", 31.15, 30.45, "c", "tri", 4),
            "ar1": ("arrow", [(36.0, 33.3), (34.6, 31.2), (31.75, 30.3)], "a"),
            "ar2": ("arrow", [(36.0, 33.15), (33.9, 31.9), (31.80, 30.55)], "a"),
            "ar3": ("arrow", [(35.9, 33.0), (34.0, 30.6), (31.70, 30.15)], "a"),
            "n1": ("label", 34.55, 31.05, "١", "plain"), "n2": ("label", 33.65, 32.15, "٢", "plain"), "n3": ("label", 33.85, 30.45, "٣", "plain"),
            "u": ("unit", 36.0, 33.2, "a"),
            "b1": ("unit", 35.0, 31.6, "b"), "ar_b": ("arrow", [(34.9, 31.55), (33.4, 31.0), (32.1, 30.7)], "b"),
            "cl": ("clash", 31.95, 30.55, 1.0),
        },
        acts=[(0.0, "show", "dam"), (0.0, "show", "dam_l"), (0.02, "show", "cai"), (0.02, "show", "cai_l"), (0.04, "show", "c1"), (0.05, "show", "c2"),
              (0.06, "show", "qud"), (0.06, "show", "qud_l"), (0.12, "show", "b1"), (0.16, "show", "ar_b"), (0.22, "move", "b1", 32.3, 30.75),
              (0.30, "show", "u"), (0.32, "show", "ar1"), (0.34, "show", "n1"), (0.36, "move", "u", 32.0, 30.45),
              (0.50, "show", "ar2"), (0.52, "show", "n2"), (0.56, "show", "cl"),
              (0.68, "show", "ar3"), (0.70, "show", "n3"), (0.74, "fade", "b1", 0.25)]),
    # s04: the third campaign enters Cairo; the Franks withdraw; Cairo changes hands
    "cairo_entry": dict(
        center=(31.75, 30.35), zoom=9.2, title="دخول القاهرة", year="٥٦٤هـ",
        legend=[("a", "جيش شيركوه وصلاح الدين"), ("b", "الصليبيون")],
        els={
            "nile_l": ("label", 31.10, 30.60, "النيل", "plain"),
            "cai": ("castle", 31.26, 30.05, "c"), "cai_l": ("label", 31.26, 30.05, "القاهرة", "below"),
            "b1": ("unit", 31.55, 30.20, "b"), "b2": ("unit", 31.62, 30.12, "b"),
            "a1": ("unit", 32.45, 30.75, "a"), "a2": ("unit", 32.55, 30.65, "a"), "a3": ("unit", 32.40, 30.62, "a"),
            "ar_a": ("arrow", [(32.35, 30.68), (31.85, 30.45), (31.42, 30.15)], "a"),
            "ar_b": ("arrow", [(31.70, 30.18), (32.10, 30.35), (32.55, 30.40)], "b"),
            "fa": ("flag", 31.26, 30.09, "a"),
        },
        acts=[(0.0, "show", "nile_l"), (0.0, "show", "cai"), (0.0, "show", "cai_l"), (0.05, "show", "b1"), (0.06, "show", "b2"),
              (0.14, "show", "a1"), (0.15, "show", "a2"), (0.16, "show", "a3"), (0.22, "show", "ar_a"),
              (0.30, "move", "a1", 31.42, 30.20), (0.30, "move", "a2", 31.50, 30.12), (0.30, "move", "a3", 31.38, 30.10),
              (0.40, "show", "ar_b"), (0.44, "move", "b1", 32.45, 30.42), (0.44, "move", "b2", 32.55, 30.32), (0.56, "fade", "b1", 0), (0.56, "fade", "b2", 0),
              (0.64, "side", "cai", "a"), (0.68, "show", "fa")]),
    # s06: Damascus, Aleppo and Mosul joined one after another
    "unification": dict(
        center=(38.3, 34.5), zoom=7.0, title="توحيد البلاد", year="٥٧٠–٥٨١هـ",
        legend=[("a", "صلاح الدين"), ("n", "إمارات متفرقة"), ("b", "الصليبيون")],
        els={
            "egy_l": ("label", 33.2, 31.15, "من مصر", "plain"),
            "dam": ("castle", 36.29, 33.51, "n"), "dam_l": ("label", 36.29, 33.51, "دمشق", "right"),
            "ale": ("castle", 37.16, 36.20, "n"), "ale_l": ("label", 37.16, 36.20, "حلب", "left"),
            "mos": ("castle", 43.13, 36.34, "n"), "mos_l": ("label", 43.13, 36.34, "الموصل", "below"),
            "f1": ("unit", 35.25, 32.95, "b"), "f2": ("unit", 35.55, 34.40, "b"), "f3": ("unit", 35.85, 34.95, "b"),
            "ar1": ("arrow", [(33.4, 31.3), (34.9, 32.1), (36.05, 33.35)], "a"),
            "ar2": ("arrow", [(36.5, 33.8), (37.3, 34.9), (37.25, 35.95)], "a"),
            "ar3": ("arrow", [(37.5, 36.1), (40.3, 36.9), (42.85, 36.4)], "a"),
            "u": ("unit", 33.6, 31.5, "a"),
            "cl": ("clash", 37.16, 36.05, 0.8),
            "ring": ("ring", 37.16, 36.20, 60, "a"),
        },
        acts=[(0.0, "show", "dam"), (0.0, "show", "dam_l"), (0.0, "show", "ale"), (0.0, "show", "ale_l"), (0.0, "show", "mos"), (0.0, "show", "mos_l"),
              (0.04, "show", "f1"), (0.05, "show", "f2"), (0.06, "show", "f3"), (0.08, "show", "egy_l"),
              (0.12, "show", "u"), (0.14, "show", "ar1"), (0.18, "move", "u", 36.10, 33.30), (0.28, "fade", "egy_l", 0), (0.30, "side", "dam", "a"),
              (0.38, "show", "ar2"), (0.42, "move", "u", 37.20, 35.80), (0.52, "show", "ring"), (0.54, "show", "cl"), (0.64, "side", "ale", "a"), (0.66, "fade", "ring", 0),
              (0.72, "show", "ar3"), (0.76, "move", "u", 42.70, 36.25), (0.88, "side", "mos", "a")]),
    # s07: Arnat's raiders (triangles) strike a caravan; his ships on the Red Sea are chased down
    "karak_raids": dict(
        center=(35.9, 28.9), zoom=7.3, title="أرناط والبحر الأحمر", year="٥٧٨هـ",
        legend=[("b", "قوات أرناط"), ("a", "أسطول صلاح الدين"), ("n", "قوافل الحجاج والتجار")],
        els={
            "kar": ("castle", 35.70, 31.18, "b"), "kar_l": ("label", 35.70, 31.18, "الكرك", "right"),
            "ail_l": ("label", 35.00, 29.53, "أيلة", "right"),
            "sea_l": ("label", 36.75, 26.4, "البحر الأحمر", "plain"),
            "hij_l": ("label", 38.6, 27.6, "الحجاز", "plain"),
            "car": ("caravan", 36.35, 31.6, 6, 70),
            "r1": ("unit", 35.85, 31.05, "b", "tri", 5),
            "ar_r": ("arrow", [(35.9, 31.1), (36.1, 31.0), (36.30, 30.80)], "b"),
            "cl1": ("clash", 36.38, 30.72, 0.8),
            "s1": ("ship", 34.95, 29.40, "b"), "s2": ("ship", 34.90, 29.30, "b"),
            "ar_s": ("arrow", [(34.85, 29.2), (34.55, 28.0), (35.55, 26.9)], "b"),
            "e1": ("ship", 32.60, 29.70, "a"), "e2": ("ship", 32.70, 29.55, "a"), "e3": ("ship", 32.55, 29.50, "a"),
            "ar_e": ("arrow", [(32.7, 29.4), (33.9, 27.6), (35.35, 26.95)], "a"),
            "cl2": ("clash", 35.65, 26.95, 1.0),
        },
        acts=[(0.0, "show", "kar"), (0.0, "show", "kar_l"), (0.0, "show", "ail_l"), (0.80, "show", "sea_l"), (0.02, "show", "hij_l"),
              (0.04, "show", "car"), (0.06, "move", "car", 36.40, 30.75), (0.10, "show", "r1"), (0.14, "show", "ar_r"), (0.20, "move", "r1", 36.30, 30.80),
              (0.28, "show", "cl1"), (0.36, "scatter", "car"), (0.40, "move", "r1", 35.85, 31.05),
              (0.46, "show", "s1"), (0.47, "show", "s2"), (0.50, "show", "ar_s"), (0.54, "move", "s1", 35.55, 26.95), (0.54, "move", "s2", 35.45, 27.05),
              (0.58, "show", "e1"), (0.59, "show", "e2"), (0.60, "show", "e3"), (0.62, "show", "ar_e"),
              (0.66, "move", "e1", 35.40, 27.00), (0.66, "move", "e2", 35.50, 26.85), (0.66, "move", "e3", 35.30, 26.90),
              (0.80, "show", "cl2"), (0.88, "fade", "s1", 0.15), (0.89, "fade", "s2", 0.15)]),
    "hattin_march": dict(
        center=(35.40, 32.775), zoom=12.2, title="الطريق إلى حطين", year="٥٨٣هـ",
        legend=[("a", "جيش صلاح الدين"), ("b", "الصليبيون")],
        els={
            "tib": ("castle", 35.533, 32.792, "b"), "tib_l": ("label", 35.533, 32.792, "طبرية", "below"),
            "saf": ("castle", 35.280, 32.747, "b"), "saf_l": ("label", 35.280, 32.747, "صفورية", "below"),
            "lake_l": ("label", 35.585, 32.740, "بحيرة طبرية", "plain"),
            "a1": ("unit", 35.600, 32.700, "a"), "a2": ("unit", 35.612, 32.688, "a"), "a3": ("unit", 35.588, 32.688, "a"),
            "ar_jordan": ("arrow", [(35.62, 32.69), (35.57, 32.73), (35.53, 32.775)], "a"),
            "ring_tib": ("ring", 35.533, 32.792, 70, "a"),
            "b1": ("unit", 35.290, 32.760, "b"), "b2": ("unit", 35.300, 32.748, "b"), "b3": ("unit", 35.288, 32.736, "b"),
            "fb": ("flag", 35.275, 32.765, "b"),
            "ar_march": ("arrow", [(35.31, 32.75), (35.36, 32.77), (35.42, 32.79)], "b"),
            "w1": ("well", 35.545, 32.760), "w2": ("well", 35.452, 32.818), "w3": ("well", 35.515, 32.745),
            "g1": ("unit", 35.470, 32.770, "a"), "g2": ("unit", 35.450, 32.770, "a"), "g3": ("unit", 35.430, 32.790, "a"),
            "g4": ("unit", 35.405, 32.812, "a"), "g5": ("unit", 35.395, 32.780, "a"),
            "ring_b": ("ring", 35.420, 32.792, 110, "a"),
            "x1": ("fire", 35.432, 32.806), "x2": ("fire", 35.405, 32.800), "x3": ("fire", 35.420, 32.778),
            "x4": ("fire", 35.438, 32.786), "x5": ("fire", 35.404, 32.784),
        },
        acts=[(0.00, "show", "tib"), (0.00, "show", "tib_l"), (0.00, "show", "saf"), (0.00, "show", "saf_l"), (0.02, "show", "lake_l"),
              (0.06, "show", "a1"), (0.08, "show", "a2"), (0.10, "show", "a3"), (0.12, "show", "ar_jordan"),
              (0.20, "move", "a1", 35.548, 32.776), (0.20, "move", "a2", 35.556, 32.795), (0.20, "move", "a3", 35.530, 32.770),
              (0.26, "show", "ring_tib"),
              (0.34, "show", "b1"), (0.35, "show", "b2"), (0.36, "show", "b3"), (0.36, "show", "fb"), (0.42, "show", "ar_march"),
              (0.50, "move", "b1", 35.410, 32.800), (0.50, "move", "b2", 35.425, 32.792), (0.50, "move", "b3", 35.412, 32.783), (0.50, "move", "fb", 35.418, 32.808),
              (0.58, "show", "w1"), (0.59, "show", "w2"), (0.60, "show", "w3"),
              (0.64, "show", "g1"), (0.65, "show", "g2"), (0.66, "show", "g3"), (0.67, "show", "g4"), (0.68, "show", "g5"),
              (0.72, "show", "ring_b"),
              (0.86, "show", "x1"), (0.88, "show", "x2"), (0.90, "show", "x3"), (0.92, "show", "x4"), (0.94, "show", "x5")]),
    "hattin_battle": dict(
        center=(35.44, 32.795), zoom=13.0, title="قرنا حطين", year="٥٨٣هـ",
        legend=[("a", "جيش صلاح الدين"), ("b", "الصليبيون")],
        els={
            "horns_l": ("label", 35.445, 32.812, "قرنا حطين", "above"),
            "b1": ("unit", 35.440, 32.806, "b"), "b2": ("unit", 35.452, 32.800, "b"), "b3": ("unit", 35.436, 32.796, "b"),
            "fb": ("flag", 35.446, 32.809, "b"),
            "g1": ("unit", 35.470, 32.792, "a"), "g2": ("unit", 35.455, 32.778, "a"), "g3": ("unit", 35.425, 32.780, "a"),
            "g4": ("unit", 35.415, 32.805, "a"), "g5": ("unit", 35.430, 32.825, "a"), "g6": ("unit", 35.462, 32.820, "a"),
            "ring": ("ring", 35.444, 32.801, 190, "a"),
            "ar1": ("arrow", [(35.476, 32.786), (35.462, 32.796), (35.452, 32.801)], "a"),
            "ar2": ("arrow", [(35.418, 32.776), (35.430, 32.787), (35.437, 32.795)], "a"),
            "ar3": ("arrow", [(35.428, 32.830), (35.437, 32.818), (35.442, 32.809)], "a"),
            "cl1": ("clash", 35.452, 32.797, 1.1), "cl2": ("clash", 35.436, 32.791, 0.9), "cl3": ("clash", 35.441, 32.811, 0.9),
            "fa": ("flag", 35.444, 32.812, "a"),
        },
        acts=[(0.00, "show", "horns_l"), (0.00, "show", "b1"), (0.00, "show", "b2"), (0.00, "show", "b3"), (0.00, "show", "fb"),
              (0.02, "show", "g1"), (0.02, "show", "g2"), (0.02, "show", "g3"), (0.02, "show", "g4"), (0.02, "show", "g5"), (0.02, "show", "g6"),
              (0.06, "show", "ring"), (0.14, "show", "ar1"), (0.17, "show", "ar2"), (0.20, "show", "ar3"),
              (0.28, "move", "g1", 35.460, 32.797), (0.28, "move", "g3", 35.430, 32.788), (0.28, "move", "g5", 35.438, 32.818),
              (0.34, "show", "cl1"), (0.38, "show", "cl2"), (0.42, "show", "cl3"),
              (0.54, "scatter", "b1"), (0.56, "scatter", "b2"), (0.58, "scatter", "b3"), (0.58, "fall", "fb"),
              (0.68, "show", "fa")]),
    "quds_siege": dict(
        center=(35.229, 31.7775), zoom=14.6, title="فتح القدس", year="٥٨٣هـ",
        legend=[("a", "جيش صلاح الدين"), ("b", "حامية المدينة")],
        els={
            "walls": ("walls", [(35.2252, 31.7812), (35.2300, 31.7826), (35.2360, 31.7808), (35.2368, 31.7760),
                                (35.2345, 31.7722), (35.2290, 31.7718), (35.2262, 31.7738), (35.2248, 31.7770)], "b"),
            "q_l": ("label", 35.2310, 31.7790, "القدس", "plain"),
            "def": ("cubes", 35.2305, 31.7765, "b", 7),
            "a1": ("unit", 35.2185, 31.7775, "a"), "a2": ("unit", 35.2180, 31.7745, "a"), "a3": ("unit", 35.2190, 31.7805, "a"),
            "fa0": ("flag", 35.2175, 31.7790, "a"),
            "ar_n": ("arrow", [(35.2195, 31.7820), (35.2240, 31.7850), (35.2300, 31.7850)], "a"),
            "ring": ("ring", 35.2308, 31.7768, 235, "a"),
            "x1": ("clash", 35.2300, 31.7830, 0.8),
            "fa": ("flag", 35.2310, 31.7800, "a"),
        },
        acts=[(0.00, "show", "walls"), (0.00, "show", "q_l"), (0.03, "show", "def"), (0.05, "show", "a1"), (0.06, "show", "a2"), (0.07, "show", "a3"), (0.08, "show", "fa0"),
              (0.20, "show", "ar_n"), (0.28, "move", "a1", 35.2290, 31.7848), (0.28, "move", "a2", 35.2320, 31.7842), (0.28, "move", "a3", 35.2260, 31.7840),
              (0.28, "move", "fa0", 35.2300, 31.7860), (0.40, "show", "ring"), (0.48, "show", "x1"),
              (0.64, "move", "def", 35.2200, 31.7720), (0.66, "side", "walls", "a"), (0.72, "fade", "def", 0.35), (0.74, "fade", "fa0", 0), (0.76, "show", "fa")]),
    "acre_arsuf": dict(
        center=(35.00, 32.38), zoom=9.6, title="عكا وأرسوف", year="٥٨٥–٥٨٧هـ",
        legend=[("a", "جيش صلاح الدين"), ("b", "الحملة الصليبية الثالثة")],
        els={
            "acre": ("castle", 35.070, 32.925, "a"), "acre_l": ("label", 35.070, 32.925, "عكا", "right"),
            "def": ("cubes", 35.072, 32.905, "a", 5),
            "arsuf_l": ("label", 34.810, 32.200, "أرسوف", "left"),
            "quds": ("castle", 35.235, 31.778, "a"), "quds_l": ("label", 35.235, 31.778, "القدس", "right"),
            "ring": ("ring", 35.070, 32.925, 75, "b"),
            "b1": ("unit", 35.020, 32.995, "b"), "b2": ("unit", 35.120, 32.960, "b"), "b3": ("unit", 35.110, 32.870, "b"),
            "x1": ("clash", 35.095, 32.945, 0.7), "x2": ("clash", 35.050, 32.900, 0.7),
            "a1": ("unit", 35.250, 32.900, "a"), "a2": ("unit", 35.230, 32.980, "a"),
            "ar_s": ("arrow", [(35.03, 32.86), (34.92, 32.55), (34.83, 32.26)], "b"),
            "ar_a": ("arrow", [(35.05, 32.25), (34.95, 32.22), (34.88, 32.21)], "a"),
            "cl": ("clash", 34.865, 32.215, 1.0),
            "ar_r": ("arrow", [(34.95, 32.18), (35.05, 32.05), (35.15, 31.92)], "a"),
            "c1": ("unit", 35.120, 31.930, "a"), "c2": ("unit", 35.150, 31.880, "a"),
        },
        acts=[(0.00, "show", "acre"), (0.00, "show", "acre_l"), (0.01, "show", "def"), (0.04, "show", "b1"), (0.05, "show", "b2"), (0.06, "show", "b3"), (0.08, "show", "ring"),
              (0.12, "show", "a1"), (0.13, "show", "a2"), (0.17, "show", "x1"), (0.24, "show", "x2"),
              (0.34, "side", "acre", "b"), (0.35, "fade", "def", 0), (0.36, "fade", "ring", 0), (0.38, "fade", "a1", 0), (0.38, "fade", "a2", 0),
              (0.42, "show", "ar_s"), (0.48, "move", "b1", 34.840, 32.270), (0.48, "move", "b2", 34.860, 32.240), (0.48, "move", "b3", 34.880, 32.300),
              (0.54, "show", "arsuf_l"), (0.58, "show", "ar_a"), (0.64, "show", "cl"),
              (0.76, "show", "ar_r"), (0.80, "show", "quds"), (0.80, "show", "quds_l"), (0.86, "show", "c1"), (0.87, "show", "c2")]),
    # s13: the truce of Ramla: the coast to the Franks, Jerusalem to the Muslims, pilgrims allowed
    "ramla_truce": dict(
        center=(35.05, 32.45), zoom=8.6, title="صلح الرملة", year="٥٨٨هـ",
        legend=[("a", "بلاد المسلمين"), ("b", "الساحل للصليبيين"), ("n", "الحجاج")],
        els={
            "coast": ("zone", _coast_zone(), "b"),
            "tyre_l": ("label", 35.195, 33.27, "صور", "left"), "jaffa_l": ("label", 34.75, 32.05, "يافا", "left"),
            "quds": ("castle", 35.235, 31.778, "a"), "quds_l": ("label", 35.235, 31.778, "القدس", "right"),
            "ram_l": ("label", 34.87, 31.93, "الرملة", "left"),
            "fa": ("flag", 35.24, 31.80, "a"),
            "car": ("caravan", 34.85, 32.08, 5, 150),
            "ar_p": ("arrow", [(34.88, 32.05), (35.05, 31.95), (35.20, 31.80)], "n"),
        },
        acts=[(0.42, "show", "tyre_l"), (0.0, "show", "jaffa_l"), (0.08, "show", "coast"), (0.24, "show", "quds"), (0.24, "show", "quds_l"),
              (0.30, "show", "fa"), (0.36, "show", "ram_l"), (0.50, "show", "car"), (0.54, "show", "ar_p"), (0.58, "move", "car", 35.15, 31.84)]),
}


# v3: weapons drawn as shapes: crossed sabres at hand-to-hand clashes, arrow volleys, trebuchet stones at sieges
EXTRA = {
    "intro_lake": ({"vo1": ("volley", 35.470, 32.800, 35.425, 32.795, "a", 7), "sw": ("swords", 35.445, 32.797, 1.0)},
                   [(0.54, "show", "vo1"), (0.66, "show", "sw")]),
    "egypt_campaigns": ({"sw": ("swords", 31.95, 30.55, 0.9)}, [(0.58, "show", "sw")]),
    "unification": ({"tr": ("stones", 36.40, 35.75, 37.10, 36.15, "a", 2)}, [(0.46, "show", "tr")]),
    "karak_raids": ({"sw": ("swords", 36.38, 30.72, 0.85)}, [(0.30, "show", "sw")]),
    "hattin_battle": ({"vo1": ("volley", 35.470, 32.790, 35.452, 32.801, "a", 8), "vo2": ("volley", 35.414, 32.806, 35.436, 32.797, "a", 7),
                       "sw1": ("swords", 35.452, 32.797, 1.0), "sw3": ("swords", 35.441, 32.811, 0.9)},
                      [(0.22, "show", "vo1"), (0.26, "show", "vo2"), (0.36, "show", "sw1"), (0.45, "show", "sw3")]),
    "quds_siege": ({"tr": ("stones", 35.2238, 31.7872, 35.2300, 31.7824, "a", 2), "vo1": ("volley", 35.2300, 31.7850, 35.2305, 31.7800, "a", 7)},
                   [(0.30, "show", "tr"), (0.46, "show", "vo1")]),
    "acre_arsuf": ({"tr": ("stones", 35.125, 32.995, 35.075, 32.930, "b", 2), "vo1": ("volley", 34.845, 32.268, 34.940, 32.230, "b", 7),
                    "sw": ("swords", 34.865, 32.215, 0.9)},
                   [(0.06, "show", "tr"), (0.60, "show", "vo1"), (0.66, "show", "sw")]),
}
for _n, (_e, _a) in EXTRA.items():
    SCENES[_n]["els"].update(_e)
    SCENES[_n]["acts"] = sorted(SCENES[_n]["acts"] + _a, key=lambda x: x[0])


def plates(W=1920, H=1080):
    """Render each scene's close plate (cached) and return {scene: px(lon, lat)}.
    A tall frame (W < H) gets its own 1080x1920 plate 0.3 zoom level wider."""
    sys.path.insert(0, ROOT)
    import make_map
    out = {}
    for name, sc in SCENES.items():
        v = "_v" if W < H else ""
        f = os.path.join(ROOT, f"hf/assets/map/tac_{name}{v}.jpg")
        px = make_map.plate(sc["center"][0], sc["center"][1], sc["zoom"] - (0.3 if v else 0), W, H, out=None if os.path.exists(f) else f)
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
