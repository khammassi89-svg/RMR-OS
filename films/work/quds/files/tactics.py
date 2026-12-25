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
    "hadaba": {'center': (35.0, 32.05), 'zoom': 8.6, 'vcenter': (35.0, 32.0), 'vzoom': 8.6, 'title': 'بين بحرين', 'year': 'القدس على هضبتها', 'legend': [('a', 'القدس')], 'els': {'cq': ('castle', 35.23, 31.78, 'a'), 'lq': ('label', 35.23, 31.78, 'القدس', 'above'), 'lb': ('label', 33.0, 32.3, 'البحر المتوسط', 'plain'), 'lm': ('label', 36.25, 31.35, 'البحر الميت', 'plain')}, 'acts': [(0.0, 'show', 'cq'), (0.0, 'show', 'lq'), ('@المتوسط', 'show', 'lb'), ('@والبحر', 'show', 'lm')]},
    "zahf": {'center': (35.0, 32.05), 'zoom': 8.6, 'vcenter': (35.0, 32.0), 'vzoom': 8.6, 'title': 'الصليبيون على الأسوار', 'year': '٤٩٢هـ', 'legend': [('a', 'أهل القدس'), ('b', 'الصليبيون')], 'els': {'cq': ('castle', 35.23, 31.78, 'a'), 'lq': ('label', 35.23, 31.78, 'القدس', 'right'), 'u1': ('unit', 35.55, 33.75, 'b', 'ci', 12), 'ar': ('arrow', [(35.5, 33.7), (34.7, 32.8), (35.12, 31.98)], 'b'), 'lt': ('label', 36.3, 33.75, 'من جهة أنطاكية', 'plain')}, 'acts': [(0.0, 'show', 'cq'), (0.0, 'show', 'lq'), (0.0, 'show', 'u1'), (0.03, 'show', 'lt'), (0.05, 'show', 'ar'), (0.08, 'move', 'u1', 35.0, 32.12), ('@دخلوها', 'side', 'cq', 'b')]},
    "hudna": {'center': (35.0, 32.05), 'zoom': 8.6, 'vcenter': (35.0, 32.0), 'vzoom': 8.6, 'title': 'معاهدةٌ بلا قتال', 'year': '٦٢٦هـ', 'legend': [('a', 'المسلمون'), ('b', 'الفرنج')], 'els': {'zn': ('zone', [(34.72, 32.12), (35.0, 31.98), (35.3, 31.9), (35.33, 31.62), (35.1, 31.62), (34.95, 31.85), (34.7, 31.98)], 'b'), 'cq': ('castle', 35.23, 31.78, 'a'), 'lq': ('label', 35.23, 31.78, 'القدس', 'below'), 'rg': ('ring', 35.23, 31.78, 46, 'a'), 'lm': ('label', 36.2, 31.78, 'المسجد للمسلمين', 'plain'), 'cy': ('castle', 34.75, 32.05, 'b'), 'ly': ('label', 34.75, 32.05, 'يافا', 'above')}, 'acts': [(0.0, 'show', 'cq'), (0.0, 'show', 'lq'), (0.0, 'show', 'cy'), (0.0, 'show', 'ly'), ('@للإمبراطور', 'show', 'zn'), ('@في', 'side', 'cq', 'b'), ('@وبقي', 'show', 'rg'), ('@المسجد', 'show', 'lm')]},
    "abwab": {'center': (31.25, 30.03), 'zoom': 13, 'vcenter': (31.25, 30.03), 'vzoom': 13, 'title': 'مجير الدين يعدّ الأبواب', 'year': 'من أبواب القدس', 'legend': [('a', 'سور المدينة'), ('c', 'المسجد')], 'els': {'wl': ('walls', [(31.20185, 30.0738), (31.29231, 30.07885), (31.29815, 30.01948), (31.21352, 30.01696)], 'a'), 'hm': ('zone', [(31.26386, 30.0719), (31.28823, 30.0738), (31.29231, 30.02517), (31.26751, 30.02391)], 'c'), 'dm': ('ring', 31.27845, 30.05233, 30, 'a'), 'lh': ('label', 31.27889, 30.03907, 'المسجد الأقصى', 'plain'), 'g0': ('zone', [(31.23906, 30.07796), (31.24343, 30.07796), (31.24343, 30.07417), (31.23906, 30.07417)], 'n'), 'l0': ('label', 31.24125, 30.08137, 'العمود', 'plain'), 'g1': ('zone', [(31.26678, 30.07948), (31.27116, 30.07948), (31.27116, 30.07569), (31.26678, 30.07569)], 'n'), 'l1': ('label', 31.26897, 30.08289, 'الساهرة', 'plain'), 'g2': ('zone', [(31.29158, 30.06622), (31.29596, 30.06622), (31.29596, 30.06243), (31.29158, 30.06243)], 'n'), 'l2': ('label', 31.30661, 30.06432, 'الأسباط', 'plain'), 'g3': ('zone', [(31.25803, 30.01999), (31.2624, 30.01999), (31.2624, 30.0162), (31.25803, 30.0162)], 'n'), 'l3': ('label', 31.26021, 30.01304, 'المغاربة', 'plain'), 'g4': ('zone', [(31.2052, 30.04728), (31.20958, 30.04728), (31.20958, 30.04349), (31.2052, 30.04349)], 'n'), 'l4': ('label', 31.19601, 30.04538, 'الخليل', 'plain')}, 'acts': [(0.0, 'show', 'wl'), (0.0, 'show', 'hm'), (0.0, 'show', 'dm'), (0.0, 'show', 'lh'), (0.12, 'show', 'g0'), (0.12, 'show', 'l0'), (0.25, 'show', 'g1'), (0.25, 'show', 'l1'), (0.38, 'show', 'g2'), (0.38, 'show', 'l2'), (0.51, 'show', 'g3'), (0.51, 'show', 'l3'), (0.64, 'show', 'g4'), (0.64, 'show', 'l4')]},
    "sur": {'center': (31.25, 30.03), 'zoom': 13, 'vcenter': (31.25, 30.03), 'vzoom': 13, 'title': 'سور السلطان سليمان', 'year': 'نحو خمس سنين', 'legend': [('a', 'السور وأبراجه'), ('c', 'المسجد')], 'els': {'hm': ('zone', [(31.26386, 30.0719), (31.28823, 30.0738), (31.29231, 30.02517), (31.26751, 30.02391)], 'c'), 'dm': ('ring', 31.27845, 30.05233, 30, 'a'), 'lh': ('label', 31.27889, 30.03907, 'المسجد الأقصى', 'plain'), 'w0': ('zone', [(31.20178, 30.07468), (31.29225, 30.07973), (31.29238, 30.07796), (31.20191, 30.07291)], 'a'), 't00': ('zone', [(31.19995, 30.07544), (31.20375, 30.07544), (31.20375, 30.07215), (31.19995, 30.07215)], 'a'), 't01': ('zone', [(31.21503, 30.07628), (31.21882, 30.07628), (31.21882, 30.073), (31.21503, 30.073)], 'a'), 't02': ('zone', [(31.23011, 30.07712), (31.2339, 30.07712), (31.2339, 30.07384), (31.23011, 30.07384)], 'a'), 't03': ('zone', [(31.24518, 30.07796), (31.24898, 30.07796), (31.24898, 30.07468), (31.24518, 30.07468)], 'a'), 't04': ('zone', [(31.26026, 30.0788), (31.26406, 30.0788), (31.26406, 30.07552), (31.26026, 30.07552)], 'a'), 't05': ('zone', [(31.27534, 30.07965), (31.27913, 30.07965), (31.27913, 30.07636), (31.27534, 30.07636)], 'a'), 'w1': ('zone', [(31.29333, 30.07892), (31.29917, 30.01956), (31.29713, 30.01941), (31.2913, 30.07877)], 'a'), 't10': ('zone', [(31.29042, 30.08049), (31.29421, 30.08049), (31.29421, 30.0772), (31.29042, 30.0772)], 'a'), 't11': ('zone', [(31.29158, 30.06862), (31.29538, 30.06862), (31.29538, 30.06534), (31.29158, 30.06534)], 'a'), 't12': ('zone', [(31.29275, 30.05675), (31.29655, 30.05675), (31.29655, 30.05346), (31.29275, 30.05346)], 'a'), 't13': ('zone', [(31.29392, 30.04488), (31.29771, 30.04488), (31.29771, 30.04159), (31.29392, 30.04159)], 'a'), 't14': ('zone', [(31.29509, 30.033), (31.29888, 30.033), (31.29888, 30.02972), (31.29509, 30.02972)], 'a'), 'w2': ('zone', [(31.29819, 30.0186), (31.21356, 30.01607), (31.21349, 30.01784), (31.29812, 30.02037)], 'a'), 't20': ('zone', [(31.29625, 30.02113), (31.30005, 30.02113), (31.30005, 30.01784), (31.29625, 30.01784)], 'a'), 't21': ('zone', [(31.28215, 30.02071), (31.28594, 30.02071), (31.28594, 30.01742), (31.28215, 30.01742)], 'a'), 't22': ('zone', [(31.26804, 30.02028), (31.27184, 30.02028), (31.27184, 30.017), (31.26804, 30.017)], 'a'), 't23': ('zone', [(31.25394, 30.01986), (31.25773, 30.01986), (31.25773, 30.01658), (31.25394, 30.01658)], 'a'), 't24': ('zone', [(31.23983, 30.01944), (31.24363, 30.01944), (31.24363, 30.01616), (31.23983, 30.01616)], 'a'), 't25': ('zone', [(31.22573, 30.01902), (31.22952, 30.01902), (31.22952, 30.01574), (31.22573, 30.01574)], 'a'), 'w3': ('zone', [(31.21252, 30.0168), (31.20084, 30.07364), (31.20285, 30.07395), (31.21453, 30.01711)], 'a'), 't30': ('zone', [(31.21163, 30.0186), (31.21542, 30.0186), (31.21542, 30.01532), (31.21163, 30.01532)], 'a'), 't31': ('zone', [(31.20929, 30.02997), (31.21308, 30.02997), (31.21308, 30.02669), (31.20929, 30.02669)], 'a'), 't32': ('zone', [(31.20696, 30.04134), (31.21075, 30.04134), (31.21075, 30.03805), (31.20696, 30.03805)], 'a'), 't33': ('zone', [(31.20462, 30.05271), (31.20842, 30.05271), (31.20842, 30.04942), (31.20462, 30.04942)], 'a'), 't34': ('zone', [(31.20229, 30.06407), (31.20608, 30.06407), (31.20608, 30.06079), (31.20229, 30.06079)], 'a')}, 'acts': [(0.0, 'show', 'hm'), (0.0, 'show', 'dm'), (0.0, 'show', 'lh'), (0.02, 'show', 'w0'), (0.04, 'show', 't00'), (0.065, 'show', 't01'), (0.09, 'show', 't02'), (0.115, 'show', 't03'), (0.14, 'show', 't04'), (0.165, 'show', 't05'), (0.19, 'show', 'w1'), (0.21, 'show', 't10'), (0.235, 'show', 't11'), (0.26, 'show', 't12'), (0.285, 'show', 't13'), (0.31, 'show', 't14'), (0.36, 'show', 'w2'), (0.38, 'show', 't20'), (0.405, 'show', 't21'), (0.43, 'show', 't22'), (0.455, 'show', 't23'), (0.48, 'show', 't24'), (0.505, 'show', 't25'), (0.53, 'show', 'w3'), (0.55, 'show', 't30'), (0.575, 'show', 't31'), (0.6, 'show', 't32'), (0.625, 'show', 't33'), (0.65, 'show', 't34')]},
    "hara": {'center': (31.25, 30.03), 'zoom': 13, 'vcenter': (31.25, 30.03), 'vzoom': 13, 'title': 'وقفٌ على أهل المغرب', 'year': 'الملك الأفضل', 'legend': [('n', 'بيوت الحارة'), ('c', 'المسجد')], 'els': {'hm': ('zone', [(31.25875, 30.07948), (31.29815, 30.07948), (31.29815, 30.01506), (31.25875, 30.01506)], 'c'), 'dm': ('ring', 31.27918, 30.05801, 44, 'a'), 'lh': ('label', 31.27918, 30.03907, 'المسجد الأقصى', 'plain'), 'lx': ('label', 31.22957, 30.06811, 'حارة المغاربة', 'plain'), 'h0': ('zone', [(31.20666, 30.06268), (31.21163, 30.06268), (31.21163, 30.05839), (31.20666, 30.05839)], 'n'), 'h1': ('zone', [(31.21425, 30.06268), (31.21921, 30.06268), (31.21921, 30.05839), (31.21425, 30.05839)], 'n'), 'h2': ('zone', [(31.22184, 30.06268), (31.2268, 30.06268), (31.2268, 30.05839), (31.22184, 30.05839)], 'n'), 'h3': ('zone', [(31.22943, 30.06268), (31.23439, 30.06268), (31.23439, 30.05839), (31.22943, 30.05839)], 'n'), 'h4': ('zone', [(31.23701, 30.06268), (31.24197, 30.06268), (31.24197, 30.05839), (31.23701, 30.05839)], 'n'), 'h5': ('zone', [(31.2446, 30.06268), (31.24956, 30.06268), (31.24956, 30.05839), (31.2446, 30.05839)], 'n'), 'h6': ('zone', [(31.20666, 30.05574), (31.21163, 30.05574), (31.21163, 30.05144), (31.20666, 30.05144)], 'n'), 'h7': ('zone', [(31.21425, 30.05574), (31.21921, 30.05574), (31.21921, 30.05144), (31.21425, 30.05144)], 'n'), 'h8': ('zone', [(31.22184, 30.05574), (31.2268, 30.05574), (31.2268, 30.05144), (31.22184, 30.05144)], 'n'), 'h9': ('zone', [(31.22943, 30.05574), (31.23439, 30.05574), (31.23439, 30.05144), (31.22943, 30.05144)], 'n'), 'h10': ('zone', [(31.23701, 30.05574), (31.24197, 30.05574), (31.24197, 30.05144), (31.23701, 30.05144)], 'n'), 'h11': ('zone', [(31.2446, 30.05574), (31.24956, 30.05574), (31.24956, 30.05144), (31.2446, 30.05144)], 'n'), 'h12': ('zone', [(31.22943, 30.04879), (31.23439, 30.04879), (31.23439, 30.0445), (31.22943, 30.0445)], 'n'), 'h13': ('zone', [(31.23701, 30.04879), (31.24197, 30.04879), (31.24197, 30.0445), (31.23701, 30.0445)], 'n'), 'h14': ('zone', [(31.2446, 30.04879), (31.24956, 30.04879), (31.24956, 30.0445), (31.2446, 30.0445)], 'n'), 'h15': ('zone', [(31.20666, 30.04184), (31.21163, 30.04184), (31.21163, 30.03755), (31.20666, 30.03755)], 'n'), 'h16': ('zone', [(31.21425, 30.04184), (31.21921, 30.04184), (31.21921, 30.03755), (31.21425, 30.03755)], 'n'), 'h17': ('zone', [(31.22184, 30.04184), (31.2268, 30.04184), (31.2268, 30.03755), (31.22184, 30.03755)], 'n'), 'h18': ('zone', [(31.22943, 30.04184), (31.23439, 30.04184), (31.23439, 30.03755), (31.22943, 30.03755)], 'n'), 'h19': ('zone', [(31.23701, 30.04184), (31.24197, 30.04184), (31.24197, 30.03755), (31.23701, 30.03755)], 'n'), 'h20': ('zone', [(31.2446, 30.04184), (31.24956, 30.04184), (31.24956, 30.03755), (31.2446, 30.03755)], 'n'), 'h21': ('zone', [(31.20666, 30.0349), (31.21163, 30.0349), (31.21163, 30.0306), (31.20666, 30.0306)], 'n'), 'h22': ('zone', [(31.21425, 30.0349), (31.21921, 30.0349), (31.21921, 30.0306), (31.21425, 30.0306)], 'n'), 'h23': ('zone', [(31.22184, 30.0349), (31.2268, 30.0349), (31.2268, 30.0306), (31.22184, 30.0306)], 'n'), 'h24': ('zone', [(31.22943, 30.0349), (31.23439, 30.0349), (31.23439, 30.0306), (31.22943, 30.0306)], 'n'), 'h25': ('zone', [(31.23701, 30.0349), (31.24197, 30.0349), (31.24197, 30.0306), (31.23701, 30.0306)], 'n'), 'h26': ('zone', [(31.2446, 30.0349), (31.24956, 30.0349), (31.24956, 30.0306), (31.2446, 30.0306)], 'n'), 'h27': ('zone', [(31.20666, 30.02795), (31.21163, 30.02795), (31.21163, 30.02365), (31.20666, 30.02365)], 'n'), 'h28': ('zone', [(31.21425, 30.02795), (31.21921, 30.02795), (31.21921, 30.02365), (31.21425, 30.02365)], 'n'), 'h29': ('zone', [(31.22184, 30.02795), (31.2268, 30.02795), (31.2268, 30.02365), (31.22184, 30.02365)], 'n'), 'h30': ('zone', [(31.22943, 30.02795), (31.23439, 30.02795), (31.23439, 30.02365), (31.22943, 30.02365)], 'n'), 'h31': ('zone', [(31.23701, 30.02795), (31.24197, 30.02795), (31.24197, 30.02365), (31.23701, 30.02365)], 'n'), 'h32': ('zone', [(31.2446, 30.02795), (31.24956, 30.02795), (31.24956, 30.02365), (31.2446, 30.02365)], 'n'), 'h33': ('zone', [(31.20666, 30.021), (31.21163, 30.021), (31.21163, 30.01671), (31.20666, 30.01671)], 'n'), 'h34': ('zone', [(31.21425, 30.021), (31.21921, 30.021), (31.21921, 30.01671), (31.21425, 30.01671)], 'n'), 'h35': ('zone', [(31.22184, 30.021), (31.2268, 30.021), (31.2268, 30.01671), (31.22184, 30.01671)], 'n'), 'h36': ('zone', [(31.22943, 30.021), (31.23439, 30.021), (31.23439, 30.01671), (31.22943, 30.01671)], 'n'), 'h37': ('zone', [(31.23701, 30.021), (31.24197, 30.021), (31.24197, 30.01671), (31.23701, 30.01671)], 'n'), 'h38': ('zone', [(31.2446, 30.021), (31.24956, 30.021), (31.24956, 30.01671), (31.2446, 30.01671)], 'n')}, 'acts': [(0.0, 'show', 'hm'), (0.0, 'show', 'dm'), (0.0, 'show', 'lh'), (0.0, 'show', 'lx'), (0.03, 'show', 'h0'), (0.045, 'show', 'h1'), (0.061, 'show', 'h2'), (0.076, 'show', 'h3'), (0.092, 'show', 'h4'), (0.107, 'show', 'h5'), (0.122, 'show', 'h6'), (0.138, 'show', 'h7'), (0.153, 'show', 'h8'), (0.168, 'show', 'h9'), (0.184, 'show', 'h10'), (0.199, 'show', 'h11'), (0.215, 'show', 'h12'), (0.23, 'show', 'h13'), (0.245, 'show', 'h14'), (0.261, 'show', 'h15'), (0.276, 'show', 'h16'), (0.292, 'show', 'h17'), (0.307, 'show', 'h18'), (0.322, 'show', 'h19'), (0.338, 'show', 'h20'), (0.353, 'show', 'h21'), (0.368, 'show', 'h22'), (0.384, 'show', 'h23'), (0.399, 'show', 'h24'), (0.415, 'show', 'h25'), (0.43, 'show', 'h26'), (0.445, 'show', 'h27'), (0.461, 'show', 'h28'), (0.476, 'show', 'h29'), (0.492, 'show', 'h30'), (0.507, 'show', 'h31'), (0.522, 'show', 'h32'), (0.538, 'show', 'h33'), (0.553, 'show', 'h34'), (0.568, 'show', 'h35'), (0.584, 'show', 'h36'), (0.599, 'show', 'h37'), (0.615, 'show', 'h38')]},
    "hadm": {'center': (31.25, 30.03), 'zoom': 13, 'vcenter': (31.25, 30.03), 'vzoom': 13, 'title': 'حارةٌ أُزيلت', 'year': 'حزيران ١٩٦٧م', 'legend': [('n', 'بيوت الحارة'), ('c', 'المسجد')], 'els': {'hm': ('zone', [(31.25875, 30.07948), (31.29815, 30.07948), (31.29815, 30.01506), (31.25875, 30.01506)], 'c'), 'dm': ('ring', 31.27918, 30.05801, 44, 'a'), 'lh': ('label', 31.27918, 30.03907, 'المسجد الأقصى', 'plain'), 'lx': ('label', 31.22957, 30.06811, 'حارة المغاربة', 'plain'), 'h0': ('zone', [(31.20666, 30.06268), (31.21163, 30.06268), (31.21163, 30.05839), (31.20666, 30.05839)], 'n'), 'h1': ('zone', [(31.21425, 30.06268), (31.21921, 30.06268), (31.21921, 30.05839), (31.21425, 30.05839)], 'n'), 'h2': ('zone', [(31.22184, 30.06268), (31.2268, 30.06268), (31.2268, 30.05839), (31.22184, 30.05839)], 'n'), 'h3': ('zone', [(31.22943, 30.06268), (31.23439, 30.06268), (31.23439, 30.05839), (31.22943, 30.05839)], 'n'), 'h4': ('zone', [(31.23701, 30.06268), (31.24197, 30.06268), (31.24197, 30.05839), (31.23701, 30.05839)], 'n'), 'h5': ('zone', [(31.2446, 30.06268), (31.24956, 30.06268), (31.24956, 30.05839), (31.2446, 30.05839)], 'n'), 'h6': ('zone', [(31.20666, 30.05574), (31.21163, 30.05574), (31.21163, 30.05144), (31.20666, 30.05144)], 'n'), 'h7': ('zone', [(31.21425, 30.05574), (31.21921, 30.05574), (31.21921, 30.05144), (31.21425, 30.05144)], 'n'), 'h8': ('zone', [(31.22184, 30.05574), (31.2268, 30.05574), (31.2268, 30.05144), (31.22184, 30.05144)], 'n'), 'h9': ('zone', [(31.22943, 30.05574), (31.23439, 30.05574), (31.23439, 30.05144), (31.22943, 30.05144)], 'n'), 'h10': ('zone', [(31.23701, 30.05574), (31.24197, 30.05574), (31.24197, 30.05144), (31.23701, 30.05144)], 'n'), 'h11': ('zone', [(31.2446, 30.05574), (31.24956, 30.05574), (31.24956, 30.05144), (31.2446, 30.05144)], 'n'), 'h12': ('zone', [(31.22943, 30.04879), (31.23439, 30.04879), (31.23439, 30.0445), (31.22943, 30.0445)], 'n'), 'h13': ('zone', [(31.23701, 30.04879), (31.24197, 30.04879), (31.24197, 30.0445), (31.23701, 30.0445)], 'n'), 'h14': ('zone', [(31.2446, 30.04879), (31.24956, 30.04879), (31.24956, 30.0445), (31.2446, 30.0445)], 'n'), 'h15': ('zone', [(31.20666, 30.04184), (31.21163, 30.04184), (31.21163, 30.03755), (31.20666, 30.03755)], 'n'), 'h16': ('zone', [(31.21425, 30.04184), (31.21921, 30.04184), (31.21921, 30.03755), (31.21425, 30.03755)], 'n'), 'h17': ('zone', [(31.22184, 30.04184), (31.2268, 30.04184), (31.2268, 30.03755), (31.22184, 30.03755)], 'n'), 'h18': ('zone', [(31.22943, 30.04184), (31.23439, 30.04184), (31.23439, 30.03755), (31.22943, 30.03755)], 'n'), 'h19': ('zone', [(31.23701, 30.04184), (31.24197, 30.04184), (31.24197, 30.03755), (31.23701, 30.03755)], 'n'), 'h20': ('zone', [(31.2446, 30.04184), (31.24956, 30.04184), (31.24956, 30.03755), (31.2446, 30.03755)], 'n'), 'h21': ('zone', [(31.20666, 30.0349), (31.21163, 30.0349), (31.21163, 30.0306), (31.20666, 30.0306)], 'n'), 'h22': ('zone', [(31.21425, 30.0349), (31.21921, 30.0349), (31.21921, 30.0306), (31.21425, 30.0306)], 'n'), 'h23': ('zone', [(31.22184, 30.0349), (31.2268, 30.0349), (31.2268, 30.0306), (31.22184, 30.0306)], 'n'), 'h24': ('zone', [(31.22943, 30.0349), (31.23439, 30.0349), (31.23439, 30.0306), (31.22943, 30.0306)], 'n'), 'h25': ('zone', [(31.23701, 30.0349), (31.24197, 30.0349), (31.24197, 30.0306), (31.23701, 30.0306)], 'n'), 'h26': ('zone', [(31.2446, 30.0349), (31.24956, 30.0349), (31.24956, 30.0306), (31.2446, 30.0306)], 'n'), 'h27': ('zone', [(31.20666, 30.02795), (31.21163, 30.02795), (31.21163, 30.02365), (31.20666, 30.02365)], 'n'), 'h28': ('zone', [(31.21425, 30.02795), (31.21921, 30.02795), (31.21921, 30.02365), (31.21425, 30.02365)], 'n'), 'h29': ('zone', [(31.22184, 30.02795), (31.2268, 30.02795), (31.2268, 30.02365), (31.22184, 30.02365)], 'n'), 'h30': ('zone', [(31.22943, 30.02795), (31.23439, 30.02795), (31.23439, 30.02365), (31.22943, 30.02365)], 'n'), 'h31': ('zone', [(31.23701, 30.02795), (31.24197, 30.02795), (31.24197, 30.02365), (31.23701, 30.02365)], 'n'), 'h32': ('zone', [(31.2446, 30.02795), (31.24956, 30.02795), (31.24956, 30.02365), (31.2446, 30.02365)], 'n'), 'h33': ('zone', [(31.20666, 30.021), (31.21163, 30.021), (31.21163, 30.01671), (31.20666, 30.01671)], 'n'), 'h34': ('zone', [(31.21425, 30.021), (31.21921, 30.021), (31.21921, 30.01671), (31.21425, 30.01671)], 'n'), 'h35': ('zone', [(31.22184, 30.021), (31.2268, 30.021), (31.2268, 30.01671), (31.22184, 30.01671)], 'n'), 'h36': ('zone', [(31.22943, 30.021), (31.23439, 30.021), (31.23439, 30.01671), (31.22943, 30.01671)], 'n'), 'h37': ('zone', [(31.23701, 30.021), (31.24197, 30.021), (31.24197, 30.01671), (31.23701, 30.01671)], 'n'), 'h38': ('zone', [(31.2446, 30.021), (31.24956, 30.021), (31.24956, 30.01671), (31.2446, 30.01671)], 'n')}, 'acts': [(0.0, 'show', 'hm'), (0.0, 'show', 'dm'), (0.0, 'show', 'lh'), (0.0, 'show', 'lx'), (0.0, 'show', 'h0'), (0.0, 'show', 'h1'), (0.0, 'show', 'h2'), (0.0, 'show', 'h3'), (0.0, 'show', 'h4'), (0.0, 'show', 'h5'), (0.0, 'show', 'h6'), (0.0, 'show', 'h7'), (0.0, 'show', 'h8'), (0.0, 'show', 'h9'), (0.0, 'show', 'h10'), (0.0, 'show', 'h11'), (0.0, 'show', 'h12'), (0.0, 'show', 'h13'), (0.0, 'show', 'h14'), (0.0, 'show', 'h15'), (0.0, 'show', 'h16'), (0.0, 'show', 'h17'), (0.0, 'show', 'h18'), (0.0, 'show', 'h19'), (0.0, 'show', 'h20'), (0.0, 'show', 'h21'), (0.0, 'show', 'h22'), (0.0, 'show', 'h23'), (0.0, 'show', 'h24'), (0.0, 'show', 'h25'), (0.0, 'show', 'h26'), (0.0, 'show', 'h27'), (0.0, 'show', 'h28'), (0.0, 'show', 'h29'), (0.0, 'show', 'h30'), (0.0, 'show', 'h31'), (0.0, 'show', 'h32'), (0.0, 'show', 'h33'), (0.0, 'show', 'h34'), (0.0, 'show', 'h35'), (0.0, 'show', 'h36'), (0.0, 'show', 'h37'), (0.0, 'show', 'h38'), ('@هُدمت+0.0', 'fade', 'h5', 0.07), ('@هُدمت+0.06', 'fade', 'h9', 0.07), ('@هُدمت+0.12', 'fade', 'h19', 0.07), ('@هُدمت+0.18', 'fade', 'h3', 0.07), ('@هُدمت+0.25', 'fade', 'h18', 0.07), ('@هُدمت+0.31', 'fade', 'h16', 0.07), ('@هُدمت+0.37', 'fade', 'h14', 0.07), ('@هُدمت+0.43', 'fade', 'h10', 0.07), ('@هُدمت+0.49', 'fade', 'h2', 0.07), ('@هُدمت+0.55', 'fade', 'h1', 0.07), ('@هُدمت+0.62', 'fade', 'h31', 0.07), ('@هُدمت+0.68', 'fade', 'h11', 0.07), ('@هُدمت+0.74', 'fade', 'h24', 0.07), ('@هُدمت+0.8', 'fade', 'h27', 0.07), ('@هُدمت+0.86', 'fade', 'h13', 0.07), ('@هُدمت+0.92', 'fade', 'h20', 0.07), ('@هُدمت+0.98', 'fade', 'h25', 0.07), ('@هُدمت+1.05', 'fade', 'h32', 0.07), ('@هُدمت+1.11', 'fade', 'h12', 0.07), ('@هُدمت+1.17', 'fade', 'h36', 0.07), ('@هُدمت+1.23', 'fade', 'h21', 0.07), ('@هُدمت+1.29', 'fade', 'h33', 0.07), ('@هُدمت+1.35', 'fade', 'h28', 0.07), ('@هُدمت+1.42', 'fade', 'h22', 0.07), ('@هُدمت+1.48', 'fade', 'h6', 0.07), ('@هُدمت+1.54', 'fade', 'h7', 0.07), ('@هُدمت+1.6', 'fade', 'h17', 0.07), ('@هُدمت+1.66', 'fade', 'h35', 0.07), ('@هُدمت+1.72', 'fade', 'h38', 0.07), ('@هُدمت+1.78', 'fade', 'h26', 0.07), ('@هُدمت+1.85', 'fade', 'h29', 0.07), ('@هُدمت+1.91', 'fade', 'h0', 0.07), ('@هُدمت+1.97', 'fade', 'h4', 0.07), ('@هُدمت+2.03', 'fade', 'h30', 0.07), ('@هُدمت+2.09', 'fade', 'h23', 0.07), ('@هُدمت+2.15', 'fade', 'h8', 0.07), ('@هُدمت+2.22', 'fade', 'h34', 0.07), ('@هُدمت+2.28', 'fade', 'h37', 0.07), ('@هُدمت+2.34', 'fade', 'h15', 0.07)]},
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
    <div id="cr" data-layout-ignore>{"" if name in ('abwab', 'sur', 'hara', 'hadm') else "Imagery: Esri, Maxar, Earthstar Geographics"}</div>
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
