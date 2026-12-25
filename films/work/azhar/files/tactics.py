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
    "khayma": {'center': (31.25, 30.03), 'zoom': 13, 'vcenter': (31.25, 30.03), 'vzoom': 13, 'title': 'الفسطاط', 'year': 'أول مدينةٍ إسلامية في مصر', 'legend': [('a', 'خيمة القائد'), ('n', 'بيوت الناس'), ('b', 'الحصن')], 'els': {'rv': ('zone', [(31.17962, 30.16367), (31.17866, 30.15031), (31.17725, 30.13695), (31.17565, 30.12359), (31.17415, 30.11022), (31.17301, 30.09686), (31.17245, 30.08349), (31.17256, 30.07012), (31.17333, 30.05675), (31.17462, 30.04337), (31.17619, 30.03), (31.17776, 30.01662), (31.17904, 30.00325), (31.17981, 29.98986), (31.17992, 29.97648), (31.17936, 29.9631), (31.17822, 29.94971), (31.17672, 29.93633), (31.17512, 29.92294), (31.17371, 29.90955), (31.17275, 29.89615), (31.18339, 29.89615), (31.18435, 29.90955), (31.18576, 29.92294), (31.18736, 29.93633), (31.18887, 29.94971), (31.19, 29.9631), (31.19057, 29.97648), (31.19045, 29.98986), (31.18968, 30.00325), (31.1884, 30.01662), (31.18683, 30.03), (31.18526, 30.04337), (31.18397, 30.05675), (31.1832, 30.07012), (31.18309, 30.08349), (31.18365, 30.09686), (31.18479, 30.11022), (31.1863, 30.12359), (31.1879, 30.13695), (31.18931, 30.15031), (31.19027, 30.16367)], 'b'), 'lr': ('label', 31.18134, 30.05229, 'النيل', 'plain'), 'cq': ('castle', 31.20623, 30.00027, 'b'), 'lq': ('label', 31.20623, 29.99105, 'الحصن', 'plain'), 'tn': ('zone', [(31.25515, 30.03), (31.26545, 30.03), (31.26545, 30.02108), (31.25515, 30.02108)], 'a'), 'rg': ('ring', 31.2603, 30.02554, 58, 'a'), 'lt': ('label', 31.2603, 30.03921, 'الخيمة', 'plain'), 'ms': ('zone', [(31.23713, 30.02108), (31.24571, 30.02108), (31.24571, 30.01365), (31.23713, 30.01365)], 'c'), 'lm': ('label', 31.24142, 30.00622, 'المسجد', 'plain'), 'h0': ('zone', [(31.24062, 30.03555), (31.24577, 30.03555), (31.24577, 30.03109), (31.24062, 30.03109)], 'n'), 'h1': ('zone', [(31.27403, 30.03874), (31.27918, 30.03874), (31.27918, 30.03428), (31.27403, 30.03428)], 'n'), 'h2': ('zone', [(31.26418, 30.00852), (31.26933, 30.00852), (31.26933, 30.00406), (31.26418, 30.00406)], 'n'), 'h3': ('zone', [(31.25416, 30.00497), (31.25931, 30.00497), (31.25931, 30.00051), (31.25416, 30.00051)], 'n'), 'h4': ('zone', [(31.28568, 30.02383), (31.29083, 30.02383), (31.29083, 30.01937), (31.28568, 30.01937)], 'n'), 'h5': ('zone', [(31.2289, 30.03008), (31.23405, 30.03008), (31.23405, 30.02562), (31.2289, 30.02562)], 'n'), 'h6': ('zone', [(31.26349, 30.00138), (31.26864, 30.00138), (31.26864, 29.99692), (31.26349, 29.99692)], 'n'), 'h7': ('zone', [(31.28243, 30.04501), (31.28758, 30.04501), (31.28758, 30.04056), (31.28243, 30.04056)], 'n'), 'h8': ('zone', [(31.24483, 30.0552), (31.24998, 30.0552), (31.24998, 30.05074), (31.24483, 30.05074)], 'n'), 'h9': ('zone', [(31.28845, 30.01447), (31.2936, 30.01447), (31.2936, 30.01001), (31.28845, 30.01001)], 'n'), 'h10': ('zone', [(31.22421, 30.03939), (31.22936, 30.03939), (31.22936, 30.03493), (31.22421, 30.03493)], 'n'), 'h11': ('zone', [(31.22019, 30.0287), (31.22534, 30.0287), (31.22534, 30.02425), (31.22019, 30.02425)], 'n'), 'h12': ('zone', [(31.27297, 29.99598), (31.27812, 29.99598), (31.27812, 29.99152), (31.27297, 29.99152)], 'n'), 'h13': ('zone', [(31.26376, 29.99369), (31.26891, 29.99369), (31.26891, 29.98923), (31.26376, 29.98923)], 'n'), 'h14': ('zone', [(31.26558, 30.06174), (31.27073, 30.06174), (31.27073, 30.05728), (31.26558, 30.05728)], 'n'), 'h15': ('zone', [(31.22629, 30.04982), (31.23144, 30.04982), (31.23144, 30.04536), (31.22629, 30.04536)], 'n'), 'h16': ('zone', [(31.21844, 30.01676), (31.22359, 30.01676), (31.22359, 30.0123), (31.21844, 30.0123)], 'n'), 'h17': ('zone', [(31.29439, 30.04489), (31.29954, 30.04489), (31.29954, 30.04043), (31.29439, 30.04043)], 'n'), 'h18': ('zone', [(31.24633, 30.0625), (31.25148, 30.0625), (31.25148, 30.05804), (31.24633, 30.05804)], 'n'), 'h19': ('zone', [(31.27515, 30.06102), (31.2803, 30.06102), (31.2803, 30.05657), (31.27515, 30.05657)], 'n'), 'h20': ('zone', [(31.22027, 30.00932), (31.22542, 30.00932), (31.22542, 30.00486), (31.22027, 30.00486)], 'n'), 'h21': ('zone', [(31.21519, 30.03528), (31.22034, 30.03528), (31.22034, 30.03082), (31.21519, 30.03082)], 'n'), 'h22': ('zone', [(31.23039, 30.05771), (31.23554, 30.05771), (31.23554, 30.05325), (31.23039, 30.05325)], 'n'), 'h23': ('zone', [(31.2174, 30.04565), (31.22255, 30.04565), (31.22255, 30.04119), (31.2174, 30.04119)], 'n'), 'h24': ('zone', [(31.29164, 30.05441), (31.29679, 30.05441), (31.29679, 30.04995), (31.29164, 30.04995)], 'n'), 'h25': ('zone', [(31.30348, 30.03318), (31.30863, 30.03318), (31.30863, 30.02872), (31.30348, 30.02872)], 'n'), 'h26': ('zone', [(31.29819, 30.00845), (31.30334, 30.00845), (31.30334, 30.00399), (31.29819, 30.00399)], 'n'), 'h27': ('zone', [(31.30316, 30.0151), (31.30831, 30.0151), (31.30831, 30.01064), (31.30316, 30.01064)], 'n'), 'h28': ('zone', [(31.29267, 29.99621), (31.29782, 29.99621), (31.29782, 29.99175), (31.29267, 29.99175)], 'n'), 'h29': ('zone', [(31.21717, 30.00144), (31.22232, 30.00144), (31.22232, 29.99698), (31.21717, 29.99698)], 'n'), 'h30': ('zone', [(31.22128, 30.05967), (31.22643, 30.05967), (31.22643, 30.05521), (31.22128, 30.05521)], 'n'), 'h31': ('zone', [(31.21483, 30.05517), (31.21998, 30.05517), (31.21998, 30.05071), (31.21483, 30.05071)], 'n'), 'h32': ('zone', [(31.30359, 30.05519), (31.30874, 30.05519), (31.30874, 30.05074), (31.30359, 30.05074)], 'n'), 'h33': ('zone', [(31.30531, 30.06294), (31.31046, 30.06294), (31.31046, 30.05849), (31.30531, 30.05849)], 'n')}, 'acts': [(0.0, 'show', 'rv'), (0.0, 'show', 'lr'), (0.0, 'show', 'cq'), (0.0, 'show', 'lq'), (0.0, 'show', 'tn'), (0.0, 'show', 'rg'), (0.0, 'show', 'lt'), ('@حول', 'show', 'h0'), ('@حول', 'show', 'h1'), ('@حول', 'show', 'h2'), ('@حول', 'show', 'h3'), ('@حول', 'show', 'h4'), ('@حول', 'show', 'h5'), ('@حول', 'show', 'h6'), ('@حول', 'show', 'h7'), ('@حول', 'show', 'h8'), ('@حول', 'show', 'h9'), ('@وبنوا', 'show', 'h10'), ('@وبنوا', 'show', 'h11'), ('@وبنوا', 'show', 'h12'), ('@وبنوا', 'show', 'h13'), ('@وبنوا', 'show', 'h14'), ('@وبنوا', 'show', 'h15'), ('@وبنوا', 'show', 'h16'), ('@وبنوا', 'show', 'h17'), ('@وبنوا', 'show', 'h18'), ('@وبنوا', 'show', 'h19'), ('@وبنوا', 'show', 'h20'), ('@وبنوا', 'show', 'h21'), ('@بيوتهم.', 'show', 'h22'), ('@بيوتهم.', 'show', 'h23'), ('@بيوتهم.', 'show', 'h24'), ('@بيوتهم.', 'show', 'h25'), ('@بيوتهم.', 'show', 'h26'), ('@بيوتهم.', 'show', 'h27'), ('@بيوتهم.', 'show', 'h28'), ('@بيوتهم.', 'show', 'h29'), ('@بيوتهم.', 'show', 'h30'), ('@بيوتهم.', 'show', 'h31'), ('@بيوتهم.', 'show', 'h32'), ('@بيوتهم.', 'show', 'h33'), ('@أول', 'show', 'ms'), ('@أول', 'show', 'lm')]},
    "khitta": {'center': (31.25, 30.03), 'zoom': 13, 'vcenter': (31.25, 30.03), 'vzoom': 13, 'title': 'مدينة جوهر', 'year': '٣٥٨هـ', 'legend': [('a', 'المدينة الجديدة'), ('n', 'الفسطاط')], 'els': {'rv': ('zone', [(31.17962, 30.16367), (31.17866, 30.15031), (31.17725, 30.13695), (31.17565, 30.12359), (31.17415, 30.11022), (31.17301, 30.09686), (31.17245, 30.08349), (31.17256, 30.07012), (31.17333, 30.05675), (31.17462, 30.04337), (31.17619, 30.03), (31.17776, 30.01662), (31.17904, 30.00325), (31.17981, 29.98986), (31.17992, 29.97648), (31.17936, 29.9631), (31.17822, 29.94971), (31.17672, 29.93633), (31.17512, 29.92294), (31.17371, 29.90955), (31.17275, 29.89615), (31.18339, 29.89615), (31.18435, 29.90955), (31.18576, 29.92294), (31.18736, 29.93633), (31.18887, 29.94971), (31.19, 29.9631), (31.19057, 29.97648), (31.19045, 29.98986), (31.18968, 30.00325), (31.1884, 30.01662), (31.18683, 30.03), (31.18526, 30.04337), (31.18397, 30.05675), (31.1832, 30.07012), (31.18309, 30.08349), (31.18365, 30.09686), (31.18479, 30.11022), (31.1863, 30.12359), (31.1879, 30.13695), (31.18931, 30.15031), (31.19027, 30.16367)], 'b'), 'lr': ('label', 31.18134, 30.02703, 'النيل', 'plain'), 'fu': ('zone', [(31.20708, 30.01068), (31.24313, 30.01068), (31.24313, 29.9854), (31.20708, 29.9854)], 'n'), 'lf': ('label', 31.22511, 30.01514, 'الفسطاط', 'plain'), 'qa': ('zone', [(31.25687, 30.07309), (31.3015, 30.07309), (31.3015, 30.03892), (31.25687, 30.03892)], 'a'), 'wl': ('walls', [(31.25687, 30.07309), (31.3015, 30.07309), (31.3015, 30.03892), (31.25687, 30.03892)], 'a'), 'lq': ('label', 31.27918, 30.07755, 'المدينة الجديدة', 'plain')}, 'acts': [(0.0, 'show', 'rv'), (0.0, 'show', 'lr'), (0.0, 'show', 'fu'), (0.0, 'show', 'lf'), ('@مدينةً', 'show', 'qa'), ('@مدينةً', 'show', 'wl'), ('@مدينةً', 'show', 'lq')]},
    "halqa": {'center': (31.25, 30.03), 'zoom': 13, 'vcenter': (31.25, 30.03), 'vzoom': 13, 'title': 'أول حلقةٍ براتب', 'year': '٣٧٨هـ', 'legend': [('a', 'الجامع الأزهر'), ('c', 'الفقهاء ودارهم')], 'els': {'hl': ('zone', [(31.20708, 30.02703), (31.29292, 30.02703), (31.29292, 29.99284), (31.20708, 29.99284)], 'a'), 'ct': ('zone', [(31.20708, 30.06418), (31.29292, 30.06418), (31.29292, 30.02851), (31.20708, 30.02851)], 'n'), 'lh': ('label', 31.25, 29.99804, 'بيت الصلاة', 'plain'), 'lc': ('label', 31.25, 30.05749, 'الصحن', 'plain'), 'hs': ('zone', [(31.29978, 30.02108), (31.31695, 30.02108), (31.31695, 30.00473), (31.29978, 30.00473)], 'c'), 'ld': ('label', 31.30836, 29.9973, 'دار الفقهاء', 'plain'), 'd0': ('zone', [(31.26064, 30.03788), (31.26339, 30.03788), (31.26339, 30.0355), (31.26064, 30.0355)], 'c'), 'd1': ('zone', [(31.25945, 30.03399), (31.2622, 30.03399), (31.2622, 30.03162), (31.25945, 30.03162)], 'c'), 'd2': ('zone', [(31.25612, 30.03088), (31.25887, 30.03088), (31.25887, 30.0285), (31.25612, 30.0285)], 'c'), 'd3': ('zone', [(31.2513, 30.02915), (31.25405, 30.02915), (31.25405, 30.02678), (31.2513, 30.02678)], 'c'), 'd4': ('zone', [(31.24595, 30.02915), (31.2487, 30.02915), (31.2487, 30.02678), (31.24595, 30.02678)], 'c'), 'd5': ('zone', [(31.24113, 30.03088), (31.24388, 30.03088), (31.24388, 30.0285), (31.24113, 30.0285)], 'c'), 'd6': ('zone', [(31.2378, 30.03399), (31.24055, 30.03399), (31.24055, 30.03162), (31.2378, 30.03162)], 'c'), 'd7': ('zone', [(31.23661, 30.03788), (31.23936, 30.03788), (31.23936, 30.0355), (31.23661, 30.0355)], 'c'), 'd8': ('zone', [(31.2378, 30.04176), (31.24055, 30.04176), (31.24055, 30.03938), (31.2378, 30.03938)], 'c'), 'd9': ('zone', [(31.24113, 30.04487), (31.24388, 30.04487), (31.24388, 30.04249), (31.24113, 30.04249)], 'c'), 'd10': ('zone', [(31.24595, 30.0466), (31.2487, 30.0466), (31.2487, 30.04422), (31.24595, 30.04422)], 'c'), 'd11': ('zone', [(31.2513, 30.0466), (31.25405, 30.0466), (31.25405, 30.04422), (31.2513, 30.04422)], 'c'), 'd12': ('zone', [(31.25612, 30.04487), (31.25887, 30.04487), (31.25887, 30.04249), (31.25612, 30.04249)], 'c'), 'd13': ('zone', [(31.25945, 30.04176), (31.2622, 30.04176), (31.2622, 30.03938), (31.25945, 30.03938)], 'c'), 'd14': ('zone', [(31.26785, 30.03788), (31.2706, 30.03788), (31.2706, 30.0355), (31.26785, 30.0355)], 'c'), 'd15': ('zone', [(31.267, 30.03366), (31.26975, 30.03366), (31.26975, 30.03128), (31.267, 30.03128)], 'c'), 'd16': ('zone', [(31.26451, 30.02981), (31.26726, 30.02981), (31.26726, 30.02743), (31.26451, 30.02743)], 'c'), 'd17': ('zone', [(31.26061, 30.02668), (31.26336, 30.02668), (31.26336, 30.02431), (31.26061, 30.02431)], 'c'), 'd18': ('zone', [(31.25565, 30.02455), (31.2584, 30.02455), (31.2584, 30.02217), (31.25565, 30.02217)], 'c'), 'd19': ('zone', [(31.25006, 30.0236), (31.25281, 30.0236), (31.25281, 30.02122), (31.25006, 30.02122)], 'c'), 'd20': ('zone', [(31.24435, 30.02392), (31.2471, 30.02392), (31.2471, 30.02154), (31.24435, 30.02154)], 'c'), 'd21': ('zone', [(31.23901, 30.02548), (31.24176, 30.02548), (31.24176, 30.0231), (31.23901, 30.0231)], 'c'), 'd22': ('zone', [(31.23453, 30.02814), (31.23728, 30.02814), (31.23728, 30.02576), (31.23453, 30.02576)], 'c'), 'd23': ('zone', [(31.2313, 30.03167), (31.23405, 30.03167), (31.23405, 30.02929), (31.2313, 30.02929)], 'c'), 'd24': ('zone', [(31.22962, 30.03574), (31.23236, 30.03574), (31.23236, 30.03337), (31.22962, 30.03337)], 'c'), 'd25': ('zone', [(31.22962, 30.04001), (31.23236, 30.04001), (31.23236, 30.03763), (31.22962, 30.03763)], 'c'), 'd26': ('zone', [(31.2313, 30.04409), (31.23405, 30.04409), (31.23405, 30.04171), (31.2313, 30.04171)], 'c'), 'd27': ('zone', [(31.23453, 30.04761), (31.23728, 30.04761), (31.23728, 30.04523), (31.23453, 30.04523)], 'c'), 'd28': ('zone', [(31.23901, 30.05027), (31.24176, 30.05027), (31.24176, 30.04789), (31.23901, 30.04789)], 'c'), 'd29': ('zone', [(31.24435, 30.05183), (31.2471, 30.05183), (31.2471, 30.04945), (31.24435, 30.04945)], 'c'), 'd30': ('zone', [(31.25006, 30.05215), (31.25281, 30.05215), (31.25281, 30.04977), (31.25006, 30.04977)], 'c'), 'd31': ('zone', [(31.25565, 30.0512), (31.2584, 30.0512), (31.2584, 30.04882), (31.25565, 30.04882)], 'c'), 'd32': ('zone', [(31.26061, 30.04907), (31.26336, 30.04907), (31.26336, 30.04669), (31.26061, 30.04669)], 'c'), 'd33': ('zone', [(31.26451, 30.04594), (31.26726, 30.04594), (31.26726, 30.04356), (31.26451, 30.04356)], 'c'), 'd34': ('zone', [(31.267, 30.0421), (31.26975, 30.0421), (31.26975, 30.03972), (31.267, 30.03972)], 'c')}, 'acts': [(0.0, 'show', 'hl'), (0.0, 'show', 'ct'), (0.0, 'show', 'lh'), (0.0, 'show', 'lc'), ('@دارٌ', 'show', 'hs'), ('@دارٌ', 'show', 'ld'), ('@تحلّقوا', 'show', 'd0'), ('@تحلّقوا', 'show', 'd1'), ('@تحلّقوا', 'show', 'd2'), ('@تحلّقوا', 'show', 'd3'), ('@تحلّقوا', 'show', 'd4'), ('@تحلّقوا', 'show', 'd5'), ('@تحلّقوا', 'show', 'd6'), ('@تحلّقوا', 'show', 'd7'), ('@تحلّقوا', 'show', 'd8'), ('@تحلّقوا', 'show', 'd9'), ('@تحلّقوا', 'show', 'd10'), ('@تحلّقوا', 'show', 'd11'), ('@تحلّقوا', 'show', 'd12'), ('@تحلّقوا', 'show', 'd13'), ('@خمسةً', 'show', 'd14'), ('@خمسةً', 'show', 'd15'), ('@خمسةً', 'show', 'd16'), ('@خمسةً', 'show', 'd17'), ('@خمسةً', 'show', 'd18'), ('@خمسةً', 'show', 'd19'), ('@خمسةً', 'show', 'd20'), ('@خمسةً', 'show', 'd21'), ('@خمسةً', 'show', 'd22'), ('@خمسةً', 'show', 'd23'), ('@خمسةً', 'show', 'd24'), ('@خمسةً', 'show', 'd25'), ('@خمسةً', 'show', 'd26'), ('@خمسةً', 'show', 'd27'), ('@خمسةً', 'show', 'd28'), ('@خمسةً', 'show', 'd29'), ('@خمسةً', 'show', 'd30'), ('@خمسةً', 'show', 'd31'), ('@خمسةً', 'show', 'd32'), ('@خمسةً', 'show', 'd33'), ('@خمسةً', 'show', 'd34')]},
    "hariq": {'center': (31.25, 30.03), 'zoom': 13, 'vcenter': (31.25, 30.03), 'vzoom': 13, 'title': 'حريق الفسطاط', 'year': '٥٦٤هـ', 'legend': [('a', 'القاهرة'), ('n', 'الفسطاط وأهلها')], 'els': {'rv': ('zone', [(31.17962, 30.16367), (31.17866, 30.15031), (31.17725, 30.13695), (31.17565, 30.12359), (31.17415, 30.11022), (31.17301, 30.09686), (31.17245, 30.08349), (31.17256, 30.07012), (31.17333, 30.05675), (31.17462, 30.04337), (31.17619, 30.03), (31.17776, 30.01662), (31.17904, 30.00325), (31.17981, 29.98986), (31.17992, 29.97648), (31.17936, 29.9631), (31.17822, 29.94971), (31.17672, 29.93633), (31.17512, 29.92294), (31.17371, 29.90955), (31.17275, 29.89615), (31.18339, 29.89615), (31.18435, 29.90955), (31.18576, 29.92294), (31.18736, 29.93633), (31.18887, 29.94971), (31.19, 29.9631), (31.19057, 29.97648), (31.19045, 29.98986), (31.18968, 30.00325), (31.1884, 30.01662), (31.18683, 30.03), (31.18526, 30.04337), (31.18397, 30.05675), (31.1832, 30.07012), (31.18309, 30.08349), (31.18365, 30.09686), (31.18479, 30.11022), (31.1863, 30.12359), (31.1879, 30.13695), (31.18931, 30.15031), (31.19027, 30.16367)], 'b'), 'lr': ('label', 31.18134, 30.02703, 'النيل', 'plain'), 'fu': ('zone', [(31.20708, 30.01068), (31.24313, 30.01068), (31.24313, 29.9854), (31.20708, 29.9854)], 'n'), 'lf': ('label', 31.22511, 30.01514, 'الفسطاط', 'plain'), 'qa': ('zone', [(31.25687, 30.07309), (31.3015, 30.07309), (31.3015, 30.03892), (31.25687, 30.03892)], 'a'), 'wl': ('walls', [(31.25687, 30.07309), (31.3015, 30.07309), (31.3015, 30.03892), (31.25687, 30.03892)], 'a'), 'lq': ('label', 31.27918, 30.07755, 'القاهرة', 'plain'), 'f0': ('fire', 31.21309, 30.00473), 'f1': ('fire', 31.22511, 30.00176), 'f2': ('fire', 31.23627, 30.00547), 'f3': ('fire', 31.21738, 29.9921), 'f4': ('fire', 31.23198, 29.99105), 'u0': ('unit', 31.24657, 30.00473, 'n', 'dia', 8), 'u1': ('unit', 31.25172, 29.99804, 'n', 'dia', 8), 'u2': ('unit', 31.25515, 30.01068, 'n', 'dia', 8)}, 'acts': [(0.0, 'show', 'rv'), (0.0, 'show', 'lr'), (0.0, 'show', 'fu'), (0.0, 'show', 'lf'), (0.0, 'show', 'qa'), (0.0, 'show', 'wl'), (0.0, 'show', 'lq'), (0.02, 'show', 'f0'), (0.05, 'show', 'f1'), (0.08, 'show', 'f2'), (0.11, 'show', 'f3'), (0.13999999999999999, 'show', 'f4'), ('@أربعةً', 'show', 'u0'), ('@ونزل', 'move', 'u0', 31.26888, 30.0508), ('@أربعةً', 'show', 'u1'), ('@ونزل', 'move', 'u1', 31.2809, 30.05526), ('@أربعةً', 'show', 'u2'), ('@ونزل', 'move', 'u2', 31.29292, 30.0508)]},
    "nile": {'zoom': 7.0, 'vzoom': 7.1, 'center': (31.6, 27.5), 'vcenter': (32.0, 27.9), 'title': 'مع النيل إلى الجنادل', 'year': '', 'legend': [('a', 'طريق ابن الهيثم')], 'els': {'cq': ('castle', 31.26, 30.05, 'a'), 'lq': ('label', 31.9, 30.55, 'القاهرة', 'plain'), 'ar': ('arrow', [(31.26, 30.0), (31.2, 29.2), (30.85, 28.3), (31.0, 27.4), (31.7, 26.6), (32.65, 26.1), (32.7, 25.4), (32.9, 24.6), (32.9, 24.2)], 'a'), 'rg': ('ring', 32.9, 24.09, 46, 'a'), 'la': ('label', 34.0, 24.1, 'أسوان', 'plain')}, 'acts': [(0.0, 'show', 'cq'), (0.0, 'show', 'lq'), ('@مع', 'show', 'ar'), ('@الجنادل', 'show', 'rg'), ('@أسوان.', 'show', 'la')]},
    "franks": {'center': (33.0, 31.0), 'zoom': 7.9, 'vcenter': (33.0, 30.4), 'vzoom': 7.6, 'title': 'زحف الفرنج على مصر', 'year': '٥٦٤هـ', 'legend': [('a', 'القاهرة والفسطاط'), ('b', 'جيش الفرنج')], 'els': {'cq': ('castle', 31.26, 30.05, 'a'), 'lq': ('label', 31.26, 29.6, 'الفسطاط', 'plain'), 'as': ('castle', 34.57, 31.67, 'b'), 'la': ('label', 34.75, 32.15, 'عسقلان', 'plain'), 'u1': ('unit', 34.3, 31.4, 'b', 'ci', 12), 'ar': ('arrow', [(34.3, 31.35), (33.4, 31.0), (32.4, 30.75), (31.6, 30.3)], 'b')}, 'acts': [(0.0, 'show', 'cq'), (0.0, 'show', 'lq'), (0.0, 'show', 'as'), (0.0, 'show', 'la'), (0.0, 'show', 'u1'), ('@زحف', 'show', 'ar'), ('@زحف', 'move', 'u1', 32.3, 30.72)]},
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
    <div id="cr" data-layout-ignore>{"" if name in ('khayma', 'khitta', 'halqa', 'hariq') else "Imagery: Esri, Maxar, Earthstar Geographics"}</div>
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
