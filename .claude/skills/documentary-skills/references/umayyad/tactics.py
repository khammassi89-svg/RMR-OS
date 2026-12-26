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
    "barada": {'center': (31.25, 30.03), 'zoom': 13, 'vcenter': (31.25, 30.03), 'vzoom': 12.564, 'title': 'نهرٌ يتفرّع', 'year': 'بردى والغوطة', 'legend': [('b', 'النهر وسواقيه'), ('c', 'البساتين')], 'els': {'mt': ('zone', [(31.16117, 30.05942), (31.17696, 30.08163), (31.19078, 30.06796), (31.20854, 30.08846), (31.22631, 30.06967), (31.2421, 30.08163), (31.2579, 30.05942)], 'n'), 'lm': ('label', 31.20854, 30.06455, 'جبل قاسيون', 'plain'), 'gh': ('zone', [(31.23816, 30.04575), (31.28948, 30.0543), (31.33291, 30.03892), (31.33686, 30.00986), (31.30922, 29.98934), (31.2579, 29.98934), (31.23421, 30.01328)], 'c'), 'rv': ('zone', [(31.16353, 30.02681), (31.18475, 30.0302), (31.20442, 30.02508), (31.22272, 30.02766), (31.22201, 30.03137), (31.20477, 30.02883), (31.18496, 30.03396), (31.16275, 30.03051)], 'b'), 'lr': ('label', 31.18683, 30.02012, 'بردى', 'plain'), 'b0': ('zone', [(31.22285, 30.02953), (31.25035, 30.04145), (31.28556, 30.04823), (31.32089, 30.04312), (31.32125, 30.04497), (31.2855, 30.05011), (31.24965, 30.04322), (31.22188, 30.03121)], 'b'), 'b1': ('zone', [(31.22252, 30.02876), (31.25409, 30.03286), (31.28943, 30.03627), (31.33074, 30.02945), (31.33114, 30.03129), (31.28954, 30.03815), (31.25381, 30.03472), (31.2222, 30.03062)], 'b'), 'b2': ('zone', [(31.22222, 30.02807), (31.25586, 30.02431), (31.29332, 30.02431), (31.3327, 30.01749), (31.33313, 30.01933), (31.29354, 30.02618), (31.25599, 30.02618), (31.2225, 30.02994)], 'b'), 'b3': ('zone', [(31.22191, 30.02746), (31.25167, 30.01579), (31.28931, 30.01064), (31.32682, 30.00551), (31.32716, 30.00737), (31.28965, 30.0125), (31.25227, 30.0176), (31.22281, 30.02918)], 'b'), 'b4': ('zone', [(31.22162, 30.02695), (31.2435, 30.00906), (31.2734, 29.9987), (31.30706, 29.99355), (31.30744, 29.9954), (31.27398, 30.00051), (31.24466, 30.01066), (31.22311, 30.02832)], 'b'), 'ct': ('zone', [(31.25355, 30.0367), (31.27014, 30.0367), (31.27014, 30.02234), (31.25355, 30.02234)], 'a'), 'lc': ('label', 31.26184, 30.01755, 'دمشق', 'plain'), 'lg': ('label', 31.3033, 30.06028, 'الغوطة', 'plain')}, 'acts': [(0.0, 'show', 'mt'), (0.0, 'show', 'lm'), (0.0, 'show', 'rv'), (0.04, 'show', 'lr'), (0.12, 'show', 'b0'), (0.21, 'show', 'b1'), (0.3, 'show', 'b2'), (0.39, 'show', 'b3'), (0.48, 'show', 'b4'), (0.0, 'show', 'ct'), (0.0, 'show', 'lc'), (0.62, 'show', 'gh'), (0.66, 'show', 'lg')]},
    "nisfan": {'center': (31.25, 30.03), 'zoom': 13, 'vcenter': (31.25, 30.03), 'vzoom': 12.564, 'title': 'المعبد القديم نصفان', 'year': '١٤هـ', 'legend': [('a', 'للمسلمين'), ('b', 'للنصارى')], 'els': {'wl': ('walls', [(31.17893, 30.07138), (31.32107, 30.07138), (31.32107, 30.00644), (31.17893, 30.00644)], 'n'), 'wh': ('zone', [(31.18189, 30.06882), (31.24882, 30.06882), (31.24882, 30.00901), (31.18189, 30.00901)], 'b'), 'eh': ('zone', [(31.25118, 30.06882), (31.31811, 30.06882), (31.31811, 30.00901), (31.25118, 30.00901)], 'a'), 'dr': ('zone', [(31.24487, 30.00986), (31.25513, 30.00986), (31.25513, 30.00097), (31.24487, 30.00097)], 'a'), 'ld': ('label', 31.25, 29.99413, 'الباب', 'plain'), 'le': ('label', 31.28553, 30.04063, 'المسجد', 'plain'), 'lw': ('label', 31.21447, 30.04063, 'الكنيسة', 'plain')}, 'acts': [(0.0, 'show', 'wl'), (0.05, 'show', 'eh'), (0.08, 'show', 'le'), ('@وبقي', 'show', 'wh'), ('@النصف', 'show', 'lw'), (0.8, 'show', 'dr'), (0.8, 'show', 'ld')]},
    "bab": {'center': (31.25, 30.03), 'zoom': 13, 'vcenter': (31.25, 30.03), 'vzoom': 12.564, 'title': 'يدخلون من بابٍ واحد', 'year': 'ثم يفترقون', 'legend': [('a', 'المسلمون'), ('b', 'النصارى')], 'els': {'wl': ('walls', [(31.17893, 30.07138), (31.32107, 30.07138), (31.32107, 30.00644), (31.17893, 30.00644)], 'n'), 'wh': ('zone', [(31.18189, 30.06882), (31.24882, 30.06882), (31.24882, 30.00901), (31.18189, 30.00901)], 'b'), 'eh': ('zone', [(31.25118, 30.06882), (31.31811, 30.06882), (31.31811, 30.00901), (31.25118, 30.00901)], 'a'), 'dr': ('zone', [(31.24487, 30.00986), (31.25513, 30.00986), (31.25513, 30.00097), (31.24487, 30.00097)], 'a'), 'u1': ('unit', 31.2579, 29.98251, 'a', 'sq', 9), 'u2': ('unit', 31.2421, 29.98251, 'b', 'ci', 9), 'le': ('label', 31.29146, 30.05771, 'المسجد', 'plain'), 'lw': ('label', 31.20854, 30.05771, 'الكنيسة', 'plain')}, 'acts': [(0.0, 'show', 'wl'), (0.0, 'show', 'eh'), (0.0, 'show', 'wh'), (0.0, 'show', 'dr'), (0.0, 'show', 'le'), (0.0, 'show', 'lw'), (0.0, 'show', 'u1'), (0.0, 'show', 'u2'), (0.1, 'move', 'u1', 31.25474, 30.00901), (0.1, 'move', 'u2', 31.24526, 30.00901), ('@أخذ', 'move', 'u1', 31.28751, 30.0355), ('@ومضى', 'move', 'u2', 31.21249, 30.0355)]},
    "kanais": {'center': (31.25, 30.03), 'zoom': 13, 'vcenter': (31.25, 30.03), 'vzoom': 12.564, 'title': 'اتفاقٌ على النصف الثاني', 'year': '٨٦هـ', 'legend': [('a', 'المسجد'), ('b', 'كنائس النصارى')], 'els': {'cw': ('walls', [(31.16511, 30.06796), (31.23816, 30.07821), (31.33291, 30.07138), (31.33686, 30.00815), (31.25, 29.99789), (31.16709, 30.00473)], 'n'), 'eh': ('zone', [(31.25, 30.0543), (31.27566, 30.0543), (31.27566, 30.02695), (31.25, 30.02695)], 'a'), 'wh': ('zone', [(31.22434, 30.0543), (31.25, 30.0543), (31.25, 30.02695), (31.22434, 30.02695)], 'b'), 'lm': ('label', 31.25, 30.06028, 'المسجد', 'plain'), 'k0': ('zone', [(31.18485, 30.0543), (31.1967, 30.0543), (31.1967, 30.04404), (31.18485, 30.04404)], 'b'), 'k1': ('zone', [(31.29935, 30.05942), (31.3112, 30.05942), (31.3112, 30.04917), (31.29935, 30.04917)], 'b'), 'k2': ('zone', [(31.3033, 30.03037), (31.31515, 30.03037), (31.31515, 30.02012), (31.3033, 30.02012)], 'b'), 'k3': ('zone', [(31.19473, 30.02524), (31.20657, 30.02524), (31.20657, 30.01499), (31.19473, 30.01499)], 'b'), 'lk': ('label', 31.24605, 30.01071, 'كنائس باقية', 'plain')}, 'acts': [(0.0, 'show', 'cw'), (0.0, 'show', 'eh'), (0.0, 'show', 'wh'), (0.5, 'show', 'k0'), (0.56, 'show', 'k1'), (0.62, 'show', 'k2'), (0.68, 'show', 'k3'), ('@تركوه', 'side', 'wh', 'a'), ('@تركوه', 'show', 'lm'), ('@وبقيت', 'show', 'lk')]},
    "rasas": {'center': (38.0, 33.2), 'zoom': 7.0, 'vcenter': (38.0, 33.4), 'vzoom': 6.75, 'title': 'رصاصٌ من كل إقليم', 'year': 'سقف الجامع', 'legend': [('n', 'طرق الرصاص')], 'els': {'cd': ('castle', 36.3, 33.51, 'a'), 'ld': ('label', 36.3, 33.51, 'دمشق', 'below'), 'r0': ('arrow', [(37.16, 36.2), (36.2, 35.0), (36.4032, 33.8328)], 'n'), 'l0': ('label', 38.1, 36.6, 'حلب', 'plain'), 'r1': ('arrow', [(44.0, 33.6), (40.5, 35.0), (37.224, 33.5208)], 'n'), 'l1': ('label', 44.0, 32.7, 'العراق', 'plain'), 'r2': ('arrow', [(31.6, 30.3), (33.2, 32.6), (35.736, 33.1248)], 'n'), 'l2': ('label', 31.9, 29.6, 'مصر', 'plain'), 'r3': ('arrow', [(39.4, 27.4), (38.6, 30.6), (36.672, 32.776799999999994)], 'n'), 'l3': ('label', 39.8, 26.9, 'الحجاز', 'plain')}, 'acts': [(0.0, 'show', 'cd'), (0.0, 'show', 'ld'), (0.06, 'show', 'l0'), (0.08, 'show', 'r0'), (0.21, 'show', 'l1'), (0.23, 'show', 'r1'), (0.36, 'show', 'l2'), (0.38, 'show', 'r2'), (0.51, 'show', 'l3'), (0.53, 'show', 'r3')]},
    "harik": {'center': (31.25, 30.03), 'zoom': 13, 'vcenter': (31.25, 30.03), 'vzoom': 12.564, 'title': 'النار تنتقل إلى الجامع', 'year': 'شعبان ٤٦١هـ', 'legend': [('a', 'الجامع'), ('n', 'الدار المجاورة')], 'els': {'jm': ('walls', [(31.19867, 30.06796), (31.30133, 30.06796), (31.30133, 30.03208), (31.19867, 30.03208)], 'a'), 'lj': ('label', 31.25, 30.04917, 'الجامع', 'plain'), 'kh': ('zone', [(31.22828, 30.02012), (31.27172, 30.02012), (31.27172, 30.00302), (31.22828, 30.00302)], 'n'), 'lk': ('label', 31.25, 29.99413, 'دار الإمارة', 'plain'), 'f1': ('fire', 31.25, 30.01157, 1.7), 'f2': ('fire', 31.23816, 30.03721, 1.5), 'f3': ('fire', 31.27172, 30.04404, 1.6), 'f4': ('fire', 31.21644, 30.0543, 1.6), 'f5': ('fire', 31.28948, 30.05942, 1.5), 'u1': ('unit', 31.17498, 30.01328, 'b', 'ci', 7), 'u2': ('unit', 31.32502, 30.01328, 'n', 'tri', 7)}, 'acts': [(0.0, 'show', 'jm'), (0.0, 'show', 'lj'), (0.0, 'show', 'kh'), (0.0, 'show', 'lk'), (0.0, 'show', 'u1'), (0.0, 'show', 'u2'), (0.05, 'move', 'u1', 31.2046, 30.01328), (0.05, 'move', 'u2', 31.2954, 30.01328), ('@وأُلقيت', 'show', 'f1'), ('@فوصلت', 'show', 'f2'), ('@فوصلت+0.2', 'show', 'f3'), ('@فوصلت+0.4', 'show', 'f4'), ('@فوصلت+0.6', 'show', 'f5')]},
    "saa": {'center': (31.25, 30.03), 'zoom': 13, 'vcenter': (31.25, 30.03), 'vzoom': 12.564, 'title': 'ساعة باب جيرون', 'year': 'اثنا عشر بابًا', 'legend': [('n', 'بابٌ مفتوح'), ('a', 'بابٌ أُغلق')], 'els': {'d0': ('zone', [(31.17952, 30.03157), (31.19018, 30.03157), (31.19018, 30.02234), (31.17952, 30.02234)], 'n'), 'd1': ('zone', [(31.18216, 30.0436), (31.19282, 30.0436), (31.19282, 30.03438), (31.18216, 30.03438)], 'n'), 'd2': ('zone', [(31.18987, 30.05467), (31.20053, 30.05467), (31.20053, 30.04544), (31.18987, 30.04544)], 'n'), 'd3': ('zone', [(31.20201, 30.06385), (31.21267, 30.06385), (31.21267, 30.05463), (31.20201, 30.05463)], 'n'), 'd4': ('zone', [(31.21761, 30.07043), (31.22827, 30.07043), (31.22827, 30.0612), (31.21761, 30.0612)], 'n'), 'd5': ('zone', [(31.2354, 30.07385), (31.24606, 30.07385), (31.24606, 30.06463), (31.2354, 30.06463)], 'n'), 'd6': ('zone', [(31.25394, 30.07385), (31.2646, 30.07385), (31.2646, 30.06463), (31.25394, 30.06463)], 'n'), 'd7': ('zone', [(31.27173, 30.07043), (31.28239, 30.07043), (31.28239, 30.0612), (31.27173, 30.0612)], 'n'), 'd8': ('zone', [(31.28733, 30.06385), (31.29799, 30.06385), (31.29799, 30.05463), (31.28733, 30.05463)], 'n'), 'd9': ('zone', [(31.29947, 30.05467), (31.31013, 30.05467), (31.31013, 30.04544), (31.29947, 30.04544)], 'n'), 'd10': ('zone', [(31.30718, 30.0436), (31.31784, 30.0436), (31.31784, 30.03438), (31.30718, 30.03438)], 'n'), 'd11': ('zone', [(31.30982, 30.03157), (31.32048, 30.03157), (31.32048, 30.02234), (31.30982, 30.02234)], 'n'), 'wl': ('zone', [(31.23302, 30.00644), (31.23289, 30.00514), (31.2325, 30.00387), (31.23186, 30.00268), (31.23099, 30.00161), (31.22992, 30.00068), (31.22868, 29.99993), (31.22731, 29.99937), (31.22584, 29.99903), (31.22434, 29.99892), (31.22283, 29.99903), (31.22137, 29.99937), (31.21999, 29.99993), (31.21875, 30.00068), (31.21768, 30.00161), (31.21681, 30.00268), (31.21617, 30.00387), (31.21578, 30.00514), (31.21565, 30.00644), (31.21578, 30.00775), (31.21617, 30.00901), (31.21681, 30.0102), (31.21768, 30.01128), (31.21875, 30.0122), (31.21999, 30.01296), (31.22137, 30.01351), (31.22283, 30.01385), (31.22434, 30.01396), (31.22584, 30.01385), (31.22731, 30.01351), (31.22868, 30.01296), (31.22992, 30.0122), (31.23099, 30.01128), (31.23186, 30.0102), (31.2325, 30.00901), (31.23289, 30.00775)], 'a'), 'fl': ('zone', [(31.2196, 30.03892), (31.22907, 30.03892), (31.22434, 30.03106)], 'a'), 'al': ('arrow', [(31.22434, 30.02952), (31.22434, 30.02268), (31.22434, 30.01584)], 'a'), 'wr': ('zone', [(31.28435, 30.00644), (31.28422, 30.00514), (31.28383, 30.00387), (31.28319, 30.00268), (31.28232, 30.00161), (31.28125, 30.00068), (31.28001, 29.99993), (31.27863, 29.99937), (31.27717, 29.99903), (31.27566, 29.99892), (31.27416, 29.99903), (31.27269, 29.99937), (31.27132, 29.99993), (31.27008, 30.00068), (31.26901, 30.00161), (31.26814, 30.00268), (31.2675, 30.00387), (31.26711, 30.00514), (31.26698, 30.00644), (31.26711, 30.00775), (31.2675, 30.00901), (31.26814, 30.0102), (31.26901, 30.01128), (31.27008, 30.0122), (31.27132, 30.01296), (31.27269, 30.01351), (31.27416, 30.01385), (31.27566, 30.01396), (31.27717, 30.01385), (31.27863, 30.01351), (31.28001, 30.01296), (31.28125, 30.0122), (31.28232, 30.01128), (31.28319, 30.0102), (31.28383, 30.00901), (31.28422, 30.00775)], 'a'), 'fr': ('zone', [(31.27093, 30.03892), (31.2804, 30.03892), (31.27566, 30.03106)], 'a'), 'ar': ('arrow', [(31.27566, 30.02952), (31.27566, 30.02268), (31.27566, 30.01584)], 'a'), 'lt': ('label', 31.25, 30.00559, 'بازٍ وطست', 'plain')}, 'acts': [(0.0, 'show', 'd0'), (0.12, 'side', 'd0', 'a'), (0.0, 'show', 'd1'), (0.186, 'side', 'd1', 'a'), (0.0, 'show', 'd2'), (0.252, 'side', 'd2', 'a'), (0.0, 'show', 'd3'), (0.318, 'side', 'd3', 'a'), (0.0, 'show', 'd4'), (0.384, 'side', 'd4', 'a'), (0.0, 'show', 'd5'), (0.45, 'side', 'd5', 'a'), (0.0, 'show', 'd6'), (0.516, 'side', 'd6', 'a'), (0.0, 'show', 'd7'), (0.582, 'side', 'd7', 'a'), (0.0, 'show', 'd8'), (0.648, 'side', 'd8', 'a'), (0.0, 'show', 'd9'), (0.714, 'side', 'd9', 'a'), (0.0, 'show', 'd10'), (0.78, 'side', 'd10', 'a'), (0.0, 'show', 'd11'), (0.846, 'side', 'd11', 'a'), (0.0, 'show', 'wl'), (0.0, 'show', 'fl'), (0.3, 'show', 'al'), (0.0, 'show', 'wr'), (0.0, 'show', 'fr'), (0.3, 'show', 'ar'), (0.1, 'show', 'lt')]},
    "qamar": {'center': (31.25, 30.03), 'zoom': 13, 'vcenter': (31.25, 30.03), 'vzoom': 12.564, 'title': 'نموذجان للقمر', 'year': 'دائرةٌ على دائرة', 'legend': [('a', 'دمشق · القرن الثامن الهجري'), ('b', 'بولندا · القرن العاشر الهجري')], 'els': {'os': ('zone', [(31.23618, 30.03892), (31.23569, 30.03402), (31.23422, 30.02927), (31.23182, 30.02482), (31.22856, 30.02079), (31.22455, 30.01731), (31.21989, 30.01449), (31.21475, 30.01242), (31.20926, 30.01114), (31.20361, 30.01071), (31.19795, 30.01114), (31.19247, 30.01242), (31.18732, 30.01449), (31.18267, 30.01731), (31.17866, 30.02079), (31.1754, 30.02482), (31.173, 30.02927), (31.17153, 30.03402), (31.17104, 30.03892), (31.17153, 30.04381), (31.173, 30.04856), (31.1754, 30.05301), (31.17866, 30.05704), (31.18267, 30.06052), (31.18732, 30.06333), (31.19247, 30.06541), (31.19795, 30.06668), (31.20361, 30.06711), (31.20926, 30.06668), (31.21475, 30.06541), (31.21989, 30.06333), (31.22455, 30.06052), (31.22856, 30.05704), (31.23182, 30.05301), (31.23422, 30.04856), (31.23569, 30.04381)], 'a'), 'ps': ('zone', [(31.23776, 30.05891), (31.23759, 30.05725), (31.23709, 30.05564), (31.23628, 30.05413), (31.23517, 30.05276), (31.23381, 30.05158), (31.23223, 30.05062), (31.23049, 30.04992), (31.22863, 30.04949), (31.22671, 30.04934), (31.22479, 30.04949), (31.22292, 30.04992), (31.22118, 30.05062), (31.2196, 30.05158), (31.21824, 30.05276), (31.21713, 30.05413), (31.21632, 30.05564), (31.21582, 30.05725), (31.21565, 30.05891), (31.21582, 30.06057), (31.21632, 30.06218), (31.21713, 30.06369), (31.21824, 30.06506), (31.2196, 30.06624), (31.22118, 30.0672), (31.22292, 30.0679), (31.22479, 30.06833), (31.22671, 30.06848), (31.22863, 30.06833), (31.23049, 30.0679), (31.23223, 30.0672), (31.23381, 30.06624), (31.23517, 30.06506), (31.23628, 30.06369), (31.23709, 30.06218), (31.23759, 30.06057)], 'a'), 'qs': ('zone', [(31.23855, 30.06574), (31.23849, 30.06515), (31.23831, 30.06457), (31.23802, 30.06404), (31.23763, 30.06355), (31.23714, 30.06313), (31.23658, 30.06278), (31.23595, 30.06253), (31.23529, 30.06238), (31.2346, 30.06233), (31.23392, 30.06238), (31.23325, 30.06253), (31.23263, 30.06278), (31.23206, 30.06313), (31.23158, 30.06355), (31.23118, 30.06404), (31.23089, 30.06457), (31.23071, 30.06515), (31.23065, 30.06574), (31.23071, 30.06634), (31.23089, 30.06691), (31.23118, 30.06745), (31.23158, 30.06794), (31.23206, 30.06836), (31.23263, 30.0687), (31.23325, 30.06895), (31.23392, 30.06911), (31.2346, 30.06916), (31.23529, 30.06911), (31.23595, 30.06895), (31.23658, 30.0687), (31.23714, 30.06836), (31.23763, 30.06794), (31.23802, 30.06745), (31.23831, 30.06691), (31.23849, 30.06634)], 'n'), 'es': ('zone', [(31.20124, 30.04097), (31.20598, 30.04097), (31.20598, 30.03687), (31.20124, 30.03687)], 'n'), 'ls': ('label', 31.20361, 29.99533, 'ابن الشاطر', 'plain'), 'ok': ('zone', [(31.32896, 30.03892), (31.32847, 30.03402), (31.327, 30.02927), (31.3246, 30.02482), (31.32134, 30.02079), (31.31733, 30.01731), (31.31268, 30.01449), (31.30753, 30.01242), (31.30205, 30.01114), (31.29639, 30.01071), (31.29074, 30.01114), (31.28525, 30.01242), (31.28011, 30.01449), (31.27545, 30.01731), (31.27144, 30.02079), (31.26818, 30.02482), (31.26578, 30.02927), (31.26431, 30.03402), (31.26382, 30.03892), (31.26431, 30.04381), (31.26578, 30.04856), (31.26818, 30.05301), (31.27144, 30.05704), (31.27545, 30.06052), (31.28011, 30.06333), (31.28525, 30.06541), (31.29074, 30.06668), (31.29639, 30.06711), (31.30205, 30.06668), (31.30753, 30.06541), (31.31268, 30.06333), (31.31733, 30.06052), (31.32134, 30.05704), (31.3246, 30.05301), (31.327, 30.04856), (31.32847, 30.04381)], 'b'), 'pk': ('zone', [(31.33054, 30.05891), (31.33038, 30.05725), (31.32988, 30.05564), (31.32906, 30.05413), (31.32796, 30.05276), (31.32659, 30.05158), (31.32502, 30.05062), (31.32327, 30.04992), (31.32141, 30.04949), (31.31949, 30.04934), (31.31757, 30.04949), (31.31571, 30.04992), (31.31396, 30.05062), (31.31238, 30.05158), (31.31102, 30.05276), (31.30991, 30.05413), (31.3091, 30.05564), (31.3086, 30.05725), (31.30843, 30.05891), (31.3086, 30.06057), (31.3091, 30.06218), (31.30991, 30.06369), (31.31102, 30.06506), (31.31238, 30.06624), (31.31396, 30.0672), (31.31571, 30.0679), (31.31757, 30.06833), (31.31949, 30.06848), (31.32141, 30.06833), (31.32327, 30.0679), (31.32502, 30.0672), (31.32659, 30.06624), (31.32796, 30.06506), (31.32906, 30.06369), (31.32988, 30.06218), (31.33038, 30.06057)], 'b'), 'qk': ('zone', [(31.33133, 30.06574), (31.33127, 30.06515), (31.3311, 30.06457), (31.3308, 30.06404), (31.33041, 30.06355), (31.32992, 30.06313), (31.32936, 30.06278), (31.32874, 30.06253), (31.32807, 30.06238), (31.32738, 30.06233), (31.3267, 30.06238), (31.32603, 30.06253), (31.32541, 30.06278), (31.32485, 30.06313), (31.32436, 30.06355), (31.32397, 30.06404), (31.32367, 30.06457), (31.3235, 30.06515), (31.32344, 30.06574), (31.3235, 30.06634), (31.32367, 30.06691), (31.32397, 30.06745), (31.32436, 30.06794), (31.32485, 30.06836), (31.32541, 30.0687), (31.32603, 30.06895), (31.3267, 30.06911), (31.32738, 30.06916), (31.32807, 30.06911), (31.32874, 30.06895), (31.32936, 30.0687), (31.32992, 30.06836), (31.33041, 30.06794), (31.3308, 30.06745), (31.3311, 30.06691), (31.33127, 30.06634)], 'n'), 'ek': ('zone', [(31.29402, 30.04097), (31.29876, 30.04097), (31.29876, 30.03687), (31.29402, 30.03687)], 'n'), 'lk': ('label', 31.29639, 29.99533, 'كوبرنيكوس', 'plain')}, 'acts': [(0.0, 'show', 'ls'), (0.05, 'show', 'es'), (0.1, 'show', 'os'), (0.15, 'show', 'ps'), (0.2, 'show', 'qs'), ('@كوبرنيكوس', 'show', 'lk'), ('@كوبرنيكوس+0.3', 'show', 'ek'), ('@كوبرنيكوس+0.6', 'show', 'ok'), ('@كوبرنيكوس+0.9', 'show', 'pk'), ('@كوبرنيكوس+1.2', 'show', 'qk')]},
    "lajna": {'center': (31.25, 30.03), 'zoom': 13, 'vcenter': (31.25, 30.03), 'vzoom': 12.564, 'title': 'لجنةٌ في كل حيّ', 'year': 'بعد حريق ١٨٩٣م', 'legend': [('c', 'أحياء دمشق'), ('a', 'الجامع')], 'els': {'cw': ('walls', [(31.16511, 30.06796), (31.23816, 30.07821), (31.33291, 30.07138), (31.33686, 30.00815), (31.25, 29.99789), (31.16709, 30.00473)], 'n'), 'jm': ('zone', [(31.23421, 30.04917), (31.26579, 30.04917), (31.26579, 30.03037), (31.23421, 30.03037)], 'a'), 'lj': ('label', 31.25, 30.02268, 'الجامع', 'plain'), 'h0': ('ring', 31.18683, 30.05259, 30, 'c'), 'h1': ('ring', 31.21052, 30.06284, 30, 'c'), 'h2': ('ring', 31.28553, 30.06455, 30, 'c'), 'h3': ('ring', 31.31515, 30.0543, 30, 'c'), 'h4': ('ring', 31.31712, 30.02866, 30, 'c'), 'h5': ('ring', 31.28948, 30.01328, 30, 'c'), 'h6': ('ring', 31.21447, 30.01328, 30, 'c'), 'h7': ('ring', 31.18683, 30.02524, 30, 'c')}, 'acts': [(0.0, 'show', 'cw'), (0.0, 'show', 'jm'), (0.0, 'show', 'lj'), (0.08, 'show', 'h0'), (0.17, 'show', 'h1'), (0.26, 'show', 'h2'), (0.35, 'show', 'h3'), (0.44, 'show', 'h4'), (0.53, 'show', 'h5'), (0.62, 'show', 'h6'), (0.71, 'show', 'h7')]},
    "araba": {'center': (31.25, 30.03), 'zoom': 13, 'vcenter': (31.25, 30.03), 'vzoom': 12.564, 'title': 'عمودًا بعد عمود', 'year': 'من المزّة إلى الجامع', 'legend': [('n', 'طريق العربة'), ('a', 'الجامع')], 'els': {'rd': ('zone', [(31.16783, 30.00181), (31.20092, 30.01706), (31.23457, 30.01195), (31.26868, 30.03096), (31.30229, 30.05321), (31.30037, 30.05538), (31.26686, 30.0332), (31.23385, 30.01461), (31.20037, 30.01975), (31.16635, 30.00423)], 'n'), 'mz': ('castle', 31.16709, 30.00302, 'n'), 'lm': ('label', 31.17104, 29.9902, 'المزّة', 'plain'), 'jm': ('zone', [(31.2954, 30.07138), (31.33094, 30.07138), (31.33094, 30.0543), (31.2954, 30.0543)], 'a'), 'lj': ('label', 31.31317, 30.07565, 'الجامع', 'plain'), 'c1': ('caravan', 31.17104, 30.00559, 3, -25)}, 'acts': [(0.0, 'show', 'rd'), (0.0, 'show', 'mz'), (0.0, 'show', 'lm'), (0.0, 'show', 'jm'), (0.0, 'show', 'lj'), (0.0, 'show', 'c1'), (0.08, 'move', 'c1', 31.20065, 30.01841), (0.3, 'move', 'c1', 31.23421, 30.01328), (0.52, 'move', 'c1', 31.26777, 30.03208), (0.74, 'move', 'c1', 31.29639, 30.05173)]},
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
    <div id="cr" data-layout-ignore>{"" if name in ('barada', 'nisfan', 'bab', 'kanais', 'harik', 'saa', 'qamar', 'lajna', 'araba') else "Imagery: Esri, Maxar, Earthstar Geographics"}</div>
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
