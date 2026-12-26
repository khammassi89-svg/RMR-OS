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
    "daw": {'center': (-3.0, 16.77), 'zoom': 13, 'vcenter': (-3.0, 16.77), 'vzoom': 12.564, 'title': 'خمسة عشر قاربًا', 'year': 'يناير ٢٠١٣م', 'legend': [('a', 'قوارب الصناديق'), ('b', 'نهر النيجر'), ('c', 'المروحية')], 'els': {'rv': ('zone', [(-3.08939, 16.73771), (-3.05838, 16.74492), (-3.02165, 16.74125), (-2.98456, 16.75477), (-2.94846, 16.7587), (-2.90131, 16.7782), (-2.91312, 16.8042), (-2.95678, 16.78591), (-2.99175, 16.78227), (-3.02573, 16.76933), (-3.06007, 16.77322), (-3.09617, 16.76531)], 'b'), 'b0': ('unit', -3.02961, 16.76235, 'a', 'sq', 2), 'b1': ('unit', -3.02211, 16.75588, 'a', 'sq', 2), 'b2': ('unit', -3.01461, 16.75224, 'a', 'sq', 2), 'b3': ('unit', -3.00711, 16.76789, 'a', 'sq', 2), 'b4': ('unit', -2.99961, 16.76426, 'a', 'sq', 2), 'b5': ('unit', -2.9921, 16.76062, 'a', 'sq', 2), 'b6': ('unit', -2.9846, 16.77533, 'a', 'sq', 2), 'b7': ('unit', -2.9771, 16.7697, 'a', 'sq', 2), 'b8': ('unit', -2.9696, 16.76407, 'a', 'sq', 2), 'b9': ('unit', -2.9621, 16.77772, 'a', 'sq', 2), 'b10': ('unit', -2.9546, 16.77209, 'a', 'sq', 2), 'b11': ('unit', -2.94709, 16.76818, 'a', 'sq', 2), 'b12': ('unit', -2.93959, 16.78415, 'a', 'sq', 2), 'b13': ('unit', -2.93209, 16.78085, 'a', 'sq', 2), 'b14': ('unit', -2.92459, 16.77754, 'a', 'sq', 2), 'li': ('zone', [(-2.95854, 16.76852), (-2.95899, 16.7636), (-2.96033, 16.75882), (-2.96251, 16.75434), (-2.96547, 16.7503), (-2.96912, 16.7468), (-2.97335, 16.74397), (-2.97803, 16.74188), (-2.98301, 16.7406), (-2.98816, 16.74017), (-2.9933, 16.7406), (-2.99828, 16.74188), (-3.00296, 16.74397), (-3.00719, 16.7468), (-3.01084, 16.7503), (-3.0138, 16.75434), (-3.01598, 16.75882), (-3.01732, 16.7636), (-3.01777, 16.76852), (-3.01732, 16.77344), (-3.01598, 16.77822), (-3.0138, 16.7827), (-3.01084, 16.78674), (-3.00719, 16.79024), (-3.00296, 16.79307), (-2.99828, 16.79516), (-2.9933, 16.79644), (-2.98816, 16.79687), (-2.98301, 16.79644), (-2.97803, 16.79516), (-2.97335, 16.79307), (-2.96912, 16.79024), (-2.96547, 16.78674), (-2.96251, 16.7827), (-2.96033, 16.77822), (-2.95899, 16.77344)], 'n'), 'he': ('unit', -2.98816, 16.81577, 'c', 'tri', 3), 'lh': ('label', -2.98816, 16.82522, 'المروحية', 'plain')}, 'acts': [(0.0, 'show', 'rv'), (0.0, 'show', 'b0'), (0.04, 'move', 'b0', -3.05527, 16.76508), (0.0, 'show', 'b1'), (0.052, 'move', 'b1', -3.04777, 16.75785), (0.0, 'show', 'b2'), (0.064, 'move', 'b2', -3.04027, 16.75063), (0.0, 'show', 'b3'), (0.076, 'move', 'b3', -3.03277, 16.76268), (0.0, 'show', 'b4'), (0.088, 'move', 'b4', -3.02527, 16.75546), (0.0, 'show', 'b5'), (0.1, 'move', 'b5', -3.01777, 16.75107), (0.0, 'show', 'b6'), (0.112, 'move', 'b6', -3.01027, 16.76671), (0.0, 'show', 'b7'), (0.124, 'move', 'b7', -3.00276, 16.76308), (0.0, 'show', 'b8'), (0.136, 'move', 'b8', -2.99526, 16.75945), (0.0, 'show', 'b9'), (0.148, 'move', 'b9', -2.98776, 16.77499), (0.0, 'show', 'b10'), (0.16, 'move', 'b10', -2.98026, 16.76936), (0.0, 'show', 'b11'), (0.172, 'move', 'b11', -2.97276, 16.76373), (0.0, 'show', 'b12'), (0.184, 'move', 'b12', -2.96526, 16.77738), (0.0, 'show', 'b13'), (0.196, 'move', 'b13', -2.95775, 16.77175), (0.0, 'show', 'b14'), (0.208, 'move', 'b14', -2.95025, 16.76686), (0.02, 'show', 'he'), (0.02, 'show', 'lh'), ('@وسلّطت', 'show', 'li')]},
    "mujallad": {'center': (-3.0, 16.77), 'zoom': 13, 'vcenter': (-3.0, 16.77), 'vzoom': 12.564, 'title': 'معجمٌ نُسخ في تنبكتو', 'year': 'القرن العاشر الهجري', 'legend': [('a', 'مجلدات النسخة')], 'els': {'mj0': ('zone', [(-3.07186, 16.8186), (-3.05843, 16.8186), (-3.05843, 16.80349), (-3.07186, 16.80349)], 'a'), 'mj1': ('zone', [(-3.05014, 16.8186), (-3.03672, 16.8186), (-3.03672, 16.80349), (-3.05014, 16.80349)], 'a'), 'mj2': ('zone', [(-3.02843, 16.8186), (-3.015, 16.8186), (-3.015, 16.80349), (-3.02843, 16.80349)], 'a'), 'mj3': ('zone', [(-3.00671, 16.8186), (-2.99329, 16.8186), (-2.99329, 16.80349), (-3.00671, 16.80349)], 'a'), 'mj4': ('zone', [(-2.985, 16.8186), (-2.97157, 16.8186), (-2.97157, 16.80349), (-2.985, 16.80349)], 'a'), 'mj5': ('zone', [(-2.96328, 16.8186), (-2.94986, 16.8186), (-2.94986, 16.80349), (-2.96328, 16.80349)], 'a'), 'mj6': ('zone', [(-2.94157, 16.8186), (-2.92814, 16.8186), (-2.92814, 16.80349), (-2.94157, 16.80349)], 'a'), 'mj7': ('zone', [(-3.07186, 16.79876), (-3.05843, 16.79876), (-3.05843, 16.78364), (-3.07186, 16.78364)], 'a'), 'mj8': ('zone', [(-3.05014, 16.79876), (-3.03672, 16.79876), (-3.03672, 16.78364), (-3.05014, 16.78364)], 'a'), 'mj9': ('zone', [(-3.02843, 16.79876), (-3.015, 16.79876), (-3.015, 16.78364), (-3.02843, 16.78364)], 'a'), 'mj10': ('zone', [(-3.00671, 16.79876), (-2.99329, 16.79876), (-2.99329, 16.78364), (-3.00671, 16.78364)], 'a'), 'mj11': ('zone', [(-2.985, 16.79876), (-2.97157, 16.79876), (-2.97157, 16.78364), (-2.985, 16.78364)], 'a'), 'mj12': ('zone', [(-2.96328, 16.79876), (-2.94986, 16.79876), (-2.94986, 16.78364), (-2.96328, 16.78364)], 'a'), 'mj13': ('zone', [(-2.94157, 16.79876), (-2.92814, 16.79876), (-2.92814, 16.78364), (-2.94157, 16.78364)], 'a'), 'mj14': ('zone', [(-3.07186, 16.77892), (-3.05843, 16.77892), (-3.05843, 16.7638), (-3.07186, 16.7638)], 'a'), 'mj15': ('zone', [(-3.05014, 16.77892), (-3.03672, 16.77892), (-3.03672, 16.7638), (-3.05014, 16.7638)], 'a'), 'mj16': ('zone', [(-3.02843, 16.77892), (-3.015, 16.77892), (-3.015, 16.7638), (-3.02843, 16.7638)], 'a'), 'mj17': ('zone', [(-3.00671, 16.77892), (-2.99329, 16.77892), (-2.99329, 16.7638), (-3.00671, 16.7638)], 'a'), 'mj18': ('zone', [(-2.985, 16.77892), (-2.97157, 16.77892), (-2.97157, 16.7638), (-2.985, 16.7638)], 'a'), 'mj19': ('zone', [(-2.96328, 16.77892), (-2.94986, 16.77892), (-2.94986, 16.7638), (-2.96328, 16.7638)], 'a'), 'mj20': ('zone', [(-2.94157, 16.77892), (-2.92814, 16.77892), (-2.92814, 16.7638), (-2.94157, 16.7638)], 'a'), 'mj21': ('zone', [(-3.07186, 16.75907), (-3.05843, 16.75907), (-3.05843, 16.74395), (-3.07186, 16.74395)], 'a'), 'mj22': ('zone', [(-3.05014, 16.75907), (-3.03672, 16.75907), (-3.03672, 16.74395), (-3.05014, 16.74395)], 'a'), 'mj23': ('zone', [(-3.02843, 16.75907), (-3.015, 16.75907), (-3.015, 16.74395), (-3.02843, 16.74395)], 'a'), 'mj24': ('zone', [(-3.00671, 16.75907), (-2.99329, 16.75907), (-2.99329, 16.74395), (-3.00671, 16.74395)], 'a'), 'mj25': ('zone', [(-2.985, 16.75907), (-2.97157, 16.75907), (-2.97157, 16.74395), (-2.985, 16.74395)], 'a'), 'mj26': ('zone', [(-2.96328, 16.75907), (-2.94986, 16.75907), (-2.94986, 16.74395), (-2.96328, 16.74395)], 'a'), 'mj27': ('zone', [(-2.94157, 16.75907), (-2.92814, 16.75907), (-2.92814, 16.74395), (-2.94157, 16.74395)], 'a'), 'lv': ('label', -3.0, 16.73355, '٢٨ مجلدًا', 'plain')}, 'acts': [(0.12, 'show', 'mj0'), (0.138, 'show', 'mj1'), (0.156, 'show', 'mj2'), (0.174, 'show', 'mj3'), (0.192, 'show', 'mj4'), (0.21, 'show', 'mj5'), (0.228, 'show', 'mj6'), (0.246, 'show', 'mj7'), (0.264, 'show', 'mj8'), (0.282, 'show', 'mj9'), (0.3, 'show', 'mj10'), (0.318, 'show', 'mj11'), (0.336, 'show', 'mj12'), (0.354, 'show', 'mj13'), (0.372, 'show', 'mj14'), (0.39, 'show', 'mj15'), (0.408, 'show', 'mj16'), (0.426, 'show', 'mj17'), (0.444, 'show', 'mj18'), (0.462, 'show', 'mj19'), (0.48, 'show', 'mj20'), (0.498, 'show', 'mj21'), (0.516, 'show', 'mj22'), (0.534, 'show', 'mj23'), (0.552, 'show', 'mj24'), (0.57, 'show', 'mj25'), (0.588, 'show', 'mj26'), (0.606, 'show', 'mj27'), (0.6, 'show', 'lv')]},
    "wadai": {'center': (-3.0, 16.77), 'zoom': 13, 'vcenter': (-3.0, 16.77), 'vzoom': 12.564, 'title': 'ودائع الناس', 'year': 'المحرّم ١٠٠٢هـ', 'legend': [('n', 'بيوت المدينة'), ('a', 'بيوت الفقهاء')], 'els': {'h0': ('zone', [(-3.08607, 16.81501), (-3.07186, 16.81501), (-3.07186, 16.80141), (-3.08607, 16.80141)], 'n'), 'h1': ('zone', [(-3.08607, 16.79423), (-3.07186, 16.79423), (-3.07186, 16.78062), (-3.08607, 16.78062)], 'n'), 'h2': ('zone', [(-3.08607, 16.77344), (-3.07186, 16.77344), (-3.07186, 16.75983), (-3.08607, 16.75983)], 'n'), 'h3': ('zone', [(-3.08607, 16.75264), (-3.07186, 16.75264), (-3.07186, 16.73903), (-3.08607, 16.73903)], 'n'), 'h4': ('zone', [(-3.06436, 16.81501), (-3.05014, 16.81501), (-3.05014, 16.80141), (-3.06436, 16.80141)], 'n'), 'h5': ('zone', [(-3.06436, 16.79423), (-3.05014, 16.79423), (-3.05014, 16.78062), (-3.06436, 16.78062)], 'n'), 'h6': ('zone', [(-3.06436, 16.77344), (-3.05014, 16.77344), (-3.05014, 16.75983), (-3.06436, 16.75983)], 'n'), 'h7': ('zone', [(-3.06436, 16.75264), (-3.05014, 16.75264), (-3.05014, 16.73903), (-3.06436, 16.73903)], 'n'), 'h8': ('zone', [(-3.04264, 16.81501), (-3.02843, 16.81501), (-3.02843, 16.80141), (-3.04264, 16.80141)], 'n'), 'h9': ('zone', [(-3.04264, 16.79423), (-3.02843, 16.79423), (-3.02843, 16.78062), (-3.04264, 16.78062)], 'n'), 'h10': ('zone', [(-3.04264, 16.77344), (-3.02843, 16.77344), (-3.02843, 16.75983), (-3.04264, 16.75983)], 'n'), 'h11': ('zone', [(-3.04264, 16.75264), (-3.02843, 16.75264), (-3.02843, 16.73903), (-3.04264, 16.73903)], 'n'), 'f0': ('zone', [(-2.95302, 16.81426), (-2.93249, 16.81426), (-2.93249, 16.7946), (-2.95302, 16.7946)], 'a'), 'f1': ('zone', [(-2.9313, 16.78969), (-2.91077, 16.78969), (-2.91077, 16.77003), (-2.9313, 16.77003)], 'a'), 'f2': ('zone', [(-2.95302, 16.76512), (-2.93249, 16.76512), (-2.93249, 16.74546), (-2.95302, 16.74546)], 'a'), 'g0': ('unit', -3.07896, 16.80821, 'a', 'sq', 1), 'g1': ('unit', -3.07896, 16.78742, 'a', 'sq', 1), 'g2': ('unit', -3.07896, 16.76663, 'a', 'sq', 1), 'g3': ('unit', -3.07896, 16.74584, 'a', 'sq', 1), 'g4': ('unit', -3.05725, 16.80821, 'a', 'sq', 1), 'g5': ('unit', -3.05725, 16.78742, 'a', 'sq', 1), 'g6': ('unit', -3.05725, 16.76663, 'a', 'sq', 1), 'g7': ('unit', -3.05725, 16.74584, 'a', 'sq', 1), 'g8': ('unit', -3.03553, 16.80821, 'a', 'sq', 1), 'g9': ('unit', -3.03553, 16.78742, 'a', 'sq', 1), 'g10': ('unit', -3.03553, 16.76663, 'a', 'sq', 1), 'g11': ('unit', -3.03553, 16.74584, 'a', 'sq', 1), 'l1': ('label', -3.05725, 16.82238, 'بيوت الناس', 'plain'), 'l2': ('label', -2.93485, 16.82049, 'بيوت الفقهاء', 'plain')}, 'acts': [(0.0, 'show', 'h0'), (0.0, 'show', 'h1'), (0.0, 'show', 'h2'), (0.0, 'show', 'h3'), (0.0, 'show', 'h4'), (0.0, 'show', 'h5'), (0.0, 'show', 'h6'), (0.0, 'show', 'h7'), (0.0, 'show', 'h8'), (0.0, 'show', 'h9'), (0.0, 'show', 'h10'), (0.0, 'show', 'h11'), (0.06, 'show', 'f0'), (0.06, 'show', 'f1'), (0.06, 'show', 'f2'), ('@فأسرع', 'show', 'g0'), ('@فأسرع+0.50', 'move', 'g0', -2.94867, 16.80443), ('@فأسرع', 'show', 'g1'), ('@فأسرع+0.62', 'move', 'g1', -2.92696, 16.77986), ('@فأسرع', 'show', 'g2'), ('@فأسرع+0.74', 'move', 'g2', -2.94867, 16.75529), ('@فأسرع', 'show', 'g3'), ('@فأسرع+0.86', 'move', 'g3', -2.94473, 16.80443), ('@فأسرع', 'show', 'g4'), ('@فأسرع+0.98', 'move', 'g4', -2.92301, 16.77986), ('@فأسرع', 'show', 'g5'), ('@فأسرع+1.10', 'move', 'g5', -2.94473, 16.75529), ('@فأسرع', 'show', 'g6'), ('@فأسرع+1.22', 'move', 'g6', -2.94078, 16.80443), ('@فأسرع', 'show', 'g7'), ('@فأسرع+1.34', 'move', 'g7', -2.91906, 16.77986), ('@فأسرع', 'show', 'g8'), ('@فأسرع+1.46', 'move', 'g8', -2.94078, 16.75529), ('@فأسرع', 'show', 'g9'), ('@فأسرع+1.58', 'move', 'g9', -2.93683, 16.80443), ('@فأسرع', 'show', 'g10'), ('@فأسرع+1.70', 'move', 'g10', -2.91511, 16.77986), ('@فأسرع', 'show', 'g11'), ('@فأسرع+1.82', 'move', 'g11', -2.93683, 16.75529), (0.0, 'show', 'l1'), (0.06, 'show', 'l2'), ('@وكان', 'side', 'f0', 'b'), ('@وكان', 'side', 'f1', 'b'), ('@وكان', 'side', 'f2', 'b')]},
    "bab": {'center': (-3.0, 16.77), 'zoom': 13, 'vcenter': (-3.0, 16.77), 'vzoom': 12.564, 'title': 'اليوم الثالث', 'year': '٢٤ محرّم ١٠٠٢هـ', 'legend': [('n', 'أهل المدينة'), ('a', 'العلماء'), ('b', 'الباب المغلق')], 'els': {'ms': ('walls', [(-3.0454, 16.81577), (-2.9546, 16.81577), (-2.9546, 16.74773), (-2.98816, 16.74773), (-2.98816, 16.75907), (-3.01184, 16.75907), (-3.01184, 16.74773), (-3.0454, 16.74773)], 'n'), 'lm': ('label', -3.0, 16.82238, 'جامع سنكري', 'plain'), 'p0': ('unit', -3.07107, 16.79498, 'n', 'dia', 9), 'p1': ('unit', -3.07107, 16.76852, 'n', 'dia', 9), 'p2': ('unit', -2.92893, 16.79498, 'n', 'dia', 9), 'p3': ('unit', -2.92893, 16.76852, 'n', 'dia', 9), 'al': ('unit', -3.0, 16.73034, 'a', 'sq', 9), 'dr': ('zone', [(-3.01224, 16.75756), (-2.98776, 16.75756), (-2.98776, 16.74848), (-3.01224, 16.74848)], 'b')}, 'acts': [(0.0, 'show', 'ms'), (0.0, 'show', 'lm'), (0.0, 'show', 'p0'), (0.05, 'move', 'p0', -3.02172, 16.80065), (0.3, 'move', 'p0', -3.07107, 16.79498), (0.0, 'show', 'p1'), (0.08, 'move', 'p1', -3.02172, 16.77608), (0.32, 'move', 'p1', -3.07107, 16.76852), (0.0, 'show', 'p2'), (0.11, 'move', 'p2', -2.97828, 16.80065), (0.34, 'move', 'p2', -2.92893, 16.79498), (0.0, 'show', 'p3'), (0.14, 'move', 'p3', -2.97828, 16.77608), (0.36, 'move', 'p3', -2.92893, 16.76852), ('@جاء', 'show', 'al'), ('@فلما', 'move', 'al', -3.0, 16.78553), ('@أُغلقت', 'show', 'dr')]},
    "tawzi": {'center': (-3.0, 16.77), 'zoom': 13, 'vcenter': (-3.0, 16.77), 'vzoom': 12.564, 'title': 'صندوقان في كل قارب', 'year': 'شتاء ٢٠١٣م', 'legend': [('a', 'الصناديق'), ('n', 'القوارب'), ('b', 'النهر')], 'els': {'rv': ('zone', [(-3.09278, 16.78175), (-2.90722, 16.78175), (-2.90722, 16.73639), (-3.09278, 16.73639)], 'b'), 'b0': ('zone', [(-3.08883, 16.77268), (-3.0612, 16.77268), (-3.06554, 16.76361), (-3.08449, 16.76361)], 'n'), 'b1': ('zone', [(-3.05133, 16.77268), (-3.02369, 16.77268), (-3.02803, 16.76361), (-3.04698, 16.76361)], 'n'), 'b2': ('zone', [(-3.01382, 16.77268), (-2.98618, 16.77268), (-2.99052, 16.76361), (-3.00948, 16.76361)], 'n'), 'b3': ('zone', [(-2.97631, 16.77268), (-2.94867, 16.77268), (-2.95302, 16.76361), (-2.97197, 16.76361)], 'n'), 'b4': ('zone', [(-2.9388, 16.77268), (-2.91117, 16.77268), (-2.91551, 16.76361), (-2.93446, 16.76361)], 'n'), 'b5': ('zone', [(-3.07008, 16.75189), (-3.04244, 16.75189), (-3.04679, 16.74281), (-3.06574, 16.74281)], 'n'), 'b6': ('zone', [(-3.03257, 16.75189), (-3.00494, 16.75189), (-3.00928, 16.74281), (-3.02823, 16.74281)], 'n'), 'b7': ('zone', [(-2.99506, 16.75189), (-2.96743, 16.75189), (-2.97177, 16.74281), (-2.99072, 16.74281)], 'n'), 'b8': ('zone', [(-2.95756, 16.75189), (-2.92992, 16.75189), (-2.93426, 16.74281), (-2.95321, 16.74281)], 'n'), 't0': ('unit', -3.03751, 16.81577, 'a', 'sq', 1), 't1': ('unit', -3.02803, 16.81577, 'a', 'sq', 1), 't2': ('unit', -3.01856, 16.81577, 'a', 'sq', 1), 't3': ('unit', -3.00908, 16.81577, 'a', 'sq', 1), 't4': ('unit', -2.99961, 16.81577, 'a', 'sq', 1), 't5': ('unit', -2.99013, 16.81577, 'a', 'sq', 1), 't6': ('unit', -2.98065, 16.81577, 'a', 'sq', 1), 't7': ('unit', -2.97118, 16.81577, 'a', 'sq', 1), 't8': ('unit', -2.9617, 16.81577, 'a', 'sq', 1), 't9': ('unit', -3.03751, 16.80632, 'a', 'sq', 1), 't10': ('unit', -3.02803, 16.80632, 'a', 'sq', 1), 't11': ('unit', -3.01856, 16.80632, 'a', 'sq', 1), 't12': ('unit', -3.00908, 16.80632, 'a', 'sq', 1), 't13': ('unit', -2.99961, 16.80632, 'a', 'sq', 1), 't14': ('unit', -2.99013, 16.80632, 'a', 'sq', 1), 't15': ('unit', -2.98065, 16.80632, 'a', 'sq', 1), 't16': ('unit', -2.97118, 16.80632, 'a', 'sq', 1), 't17': ('unit', -2.9617, 16.80632, 'a', 'sq', 1)}, 'acts': [(0.0, 'show', 'rv'), (0.0, 'show', 'b0'), (0.0, 'show', 'b1'), (0.0, 'show', 'b2'), (0.0, 'show', 'b3'), (0.0, 'show', 'b4'), (0.0, 'show', 'b5'), (0.0, 'show', 'b6'), (0.0, 'show', 'b7'), (0.0, 'show', 'b8'), (0.0, 'show', 't0'), (0.1, 'move', 't0', -3.07817, 16.76852), (0.0, 'show', 't1'), (0.12, 'move', 't1', -3.04067, 16.76852), (0.0, 'show', 't2'), (0.14, 'move', 't2', -3.00316, 16.76852), (0.0, 'show', 't3'), (0.16, 'move', 't3', -2.96565, 16.76852), (0.0, 'show', 't4'), (0.18, 'move', 't4', -2.92814, 16.76852), (0.0, 'show', 't5'), (0.2, 'move', 't5', -3.05942, 16.74773), (0.0, 'show', 't6'), (0.22, 'move', 't6', -3.02191, 16.74773), (0.0, 'show', 't7'), (0.24, 'move', 't7', -2.9844, 16.74773), (0.0, 'show', 't8'), (0.26, 'move', 't8', -2.9469, 16.74773), (0.0, 'show', 't9'), (0.28, 'move', 't9', -3.07186, 16.76852), (0.0, 'show', 't10'), (0.3, 'move', 't10', -3.03435, 16.76852), (0.0, 'show', 't11'), (0.32, 'move', 't11', -2.99684, 16.76852), (0.0, 'show', 't12'), (0.34, 'move', 't12', -2.95933, 16.76852), (0.0, 'show', 't13'), (0.36, 'move', 't13', -2.92183, 16.76852), (0.0, 'show', 't14'), (0.38, 'move', 't14', -3.0531, 16.74773), (0.0, 'show', 't15'), (0.4, 'move', 't15', -3.0156, 16.74773), (0.0, 'show', 't16'), (0.42, 'move', 't16', -2.97809, 16.74773), (0.0, 'show', 't17'), (0.44, 'move', 't17', -2.94058, 16.74773), ('@غرق', 'fade', 'b2', 0.12), ('@غرق', 'fade', 't2', 0.12), ('@غرق', 'fade', 't11', 0.12)]},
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
    <div id="tit">{esc(sc["title"])}&#8204; <span>{esc(sc["year"])}</span></div>
    <div id="leg">{legend}</div>
    <div id="cr" data-layout-ignore>{"" if name in ('daw', 'mujallad', 'wadai', 'bab', 'tawzi') else "Imagery: Esri, Maxar, Earthstar Geographics"}</div>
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
