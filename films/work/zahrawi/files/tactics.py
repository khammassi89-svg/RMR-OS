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
    "kutub": {'center': (-3.0, 16.77), 'zoom': 13, 'vcenter': (-3.0, 16.77), 'vzoom': 12.564, 'title': 'ثلاثون مقالة', 'year': 'التصريف لمن عجز عن التأليف', 'legend': [('n', 'مقالات الطب والدواء'), ('a', 'المقالة الأخيرة')], 'els': {'bk0': ('zone', [(-3.0764, 16.80594), (-3.06574, 16.80594), (-3.06574, 16.79347), (-3.0764, 16.79347)], 'n'), 'bk1': ('zone', [(-3.06061, 16.80594), (-3.04994, 16.80594), (-3.04994, 16.79347), (-3.06061, 16.79347)], 'n'), 'bk2': ('zone', [(-3.04481, 16.80594), (-3.03415, 16.80594), (-3.03415, 16.79347), (-3.04481, 16.79347)], 'n'), 'bk3': ('zone', [(-3.02902, 16.80594), (-3.01836, 16.80594), (-3.01836, 16.79347), (-3.02902, 16.79347)], 'n'), 'bk4': ('zone', [(-3.01323, 16.80594), (-3.00257, 16.80594), (-3.00257, 16.79347), (-3.01323, 16.79347)], 'n'), 'bk5': ('zone', [(-2.99743, 16.80594), (-2.98677, 16.80594), (-2.98677, 16.79347), (-2.99743, 16.79347)], 'n'), 'bk6': ('zone', [(-2.98164, 16.80594), (-2.97098, 16.80594), (-2.97098, 16.79347), (-2.98164, 16.79347)], 'n'), 'bk7': ('zone', [(-2.96585, 16.80594), (-2.95519, 16.80594), (-2.95519, 16.79347), (-2.96585, 16.79347)], 'n'), 'bk8': ('zone', [(-2.95006, 16.80594), (-2.93939, 16.80594), (-2.93939, 16.79347), (-2.95006, 16.79347)], 'n'), 'bk9': ('zone', [(-2.93426, 16.80594), (-2.9236, 16.80594), (-2.9236, 16.79347), (-2.93426, 16.79347)], 'n'), 'bk10': ('zone', [(-3.0764, 16.78988), (-3.06574, 16.78988), (-3.06574, 16.7774), (-3.0764, 16.7774)], 'n'), 'bk11': ('zone', [(-3.06061, 16.78988), (-3.04994, 16.78988), (-3.04994, 16.7774), (-3.06061, 16.7774)], 'n'), 'bk12': ('zone', [(-3.04481, 16.78988), (-3.03415, 16.78988), (-3.03415, 16.7774), (-3.04481, 16.7774)], 'n'), 'bk13': ('zone', [(-3.02902, 16.78988), (-3.01836, 16.78988), (-3.01836, 16.7774), (-3.02902, 16.7774)], 'n'), 'bk14': ('zone', [(-3.01323, 16.78988), (-3.00257, 16.78988), (-3.00257, 16.7774), (-3.01323, 16.7774)], 'n'), 'bk15': ('zone', [(-2.99743, 16.78988), (-2.98677, 16.78988), (-2.98677, 16.7774), (-2.99743, 16.7774)], 'n'), 'bk16': ('zone', [(-2.98164, 16.78988), (-2.97098, 16.78988), (-2.97098, 16.7774), (-2.98164, 16.7774)], 'n'), 'bk17': ('zone', [(-2.96585, 16.78988), (-2.95519, 16.78988), (-2.95519, 16.7774), (-2.96585, 16.7774)], 'n'), 'bk18': ('zone', [(-2.95006, 16.78988), (-2.93939, 16.78988), (-2.93939, 16.7774), (-2.95006, 16.7774)], 'n'), 'bk19': ('zone', [(-2.93426, 16.78988), (-2.9236, 16.78988), (-2.9236, 16.7774), (-2.93426, 16.7774)], 'n'), 'bk20': ('zone', [(-3.0764, 16.77381), (-3.06574, 16.77381), (-3.06574, 16.76134), (-3.0764, 16.76134)], 'n'), 'bk21': ('zone', [(-3.06061, 16.77381), (-3.04994, 16.77381), (-3.04994, 16.76134), (-3.06061, 16.76134)], 'n'), 'bk22': ('zone', [(-3.04481, 16.77381), (-3.03415, 16.77381), (-3.03415, 16.76134), (-3.04481, 16.76134)], 'n'), 'bk23': ('zone', [(-3.02902, 16.77381), (-3.01836, 16.77381), (-3.01836, 16.76134), (-3.02902, 16.76134)], 'n'), 'bk24': ('zone', [(-3.01323, 16.77381), (-3.00257, 16.77381), (-3.00257, 16.76134), (-3.01323, 16.76134)], 'n'), 'bk25': ('zone', [(-2.99743, 16.77381), (-2.98677, 16.77381), (-2.98677, 16.76134), (-2.99743, 16.76134)], 'n'), 'bk26': ('zone', [(-2.98164, 16.77381), (-2.97098, 16.77381), (-2.97098, 16.76134), (-2.98164, 16.76134)], 'n'), 'bk27': ('zone', [(-2.96585, 16.77381), (-2.95519, 16.77381), (-2.95519, 16.76134), (-2.96585, 16.76134)], 'n'), 'bk28': ('zone', [(-2.95006, 16.77381), (-2.93939, 16.77381), (-2.93939, 16.76134), (-2.95006, 16.76134)], 'n'), 'bk29': ('zone', [(-2.93426, 16.77381), (-2.9236, 16.77381), (-2.9236, 16.76134), (-2.93426, 16.76134)], 'n'), 'hl': ('zone', [(-2.93604, 16.7757), (-2.92183, 16.7757), (-2.92183, 16.75945), (-2.93604, 16.75945)], 'a'), 'lh': ('label', -2.94078, 16.75151, 'العمل باليد', 'plain')}, 'acts': [(0.01, 'show', 'bk0'), (0.022, 'show', 'bk1'), (0.034, 'show', 'bk2'), (0.046, 'show', 'bk3'), (0.058, 'show', 'bk4'), (0.07, 'show', 'bk5'), (0.082, 'show', 'bk6'), (0.094, 'show', 'bk7'), (0.106, 'show', 'bk8'), (0.118, 'show', 'bk9'), (0.13, 'show', 'bk10'), (0.142, 'show', 'bk11'), (0.154, 'show', 'bk12'), (0.166, 'show', 'bk13'), (0.178, 'show', 'bk14'), (0.19, 'show', 'bk15'), (0.202, 'show', 'bk16'), (0.214, 'show', 'bk17'), (0.226, 'show', 'bk18'), (0.238, 'show', 'bk19'), (0.25, 'show', 'bk20'), (0.262, 'show', 'bk21'), (0.274, 'show', 'bk22'), (0.286, 'show', 'bk23'), (0.298, 'show', 'bk24'), (0.31, 'show', 'bk25'), (0.322, 'show', 'bk26'), (0.334, 'show', 'bk27'), (0.346, 'show', 'bk28'), (0.358, 'show', 'bk29'), ('@المقالة', 'show', 'hl'), ('@العمل', 'show', 'lh')]},
    "qisman": {'center': (-3.0, 16.77), 'zoom': 13, 'vcenter': (-3.0, 16.77), 'vzoom': 12.564, 'title': 'العمل باليد قسمان', 'year': 'مقدّمة المقالة الثلاثين', 'legend': [('a', 'تصحبه السلامة'), ('b', 'يكون معه العطب')], 'els': {'st': ('zone', [(-2.90919, 16.77797), (-2.90931, 16.77666), (-2.90967, 16.77539), (-2.91025, 16.77419), (-2.91104, 16.77311), (-2.91201, 16.77218), (-2.91314, 16.77142), (-2.91439, 16.77087), (-2.91572, 16.77053), (-2.91709, 16.77041), (-2.91846, 16.77053), (-2.91979, 16.77087), (-2.92104, 16.77142), (-2.92216, 16.77218), (-2.92314, 16.77311), (-2.92393, 16.77419), (-2.92451, 16.77539), (-2.92486, 16.77666), (-2.92498, 16.77797), (-2.92486, 16.77928), (-2.92451, 16.78056), (-2.92393, 16.78175), (-2.92314, 16.78283), (-2.92216, 16.78376), (-2.92104, 16.78452), (-2.91979, 16.78508), (-2.91846, 16.78542), (-2.91709, 16.78553), (-2.91572, 16.78542), (-2.91439, 16.78508), (-2.91314, 16.78452), (-2.91201, 16.78376), (-2.91104, 16.78283), (-2.91025, 16.78175), (-2.90967, 16.78056), (-2.90931, 16.77928)], 'n'), 'ls': ('label', -2.91709, 16.78931, 'الجرّاح', 'plain'), 'gd0': ('zone', [(-2.9277, 16.78251), (-2.93416, 16.78357), (-2.94063, 16.78463), (-2.94083, 16.78351), (-2.93436, 16.78245), (-2.92789, 16.78139)], 'a'), 'gd1': ('zone', [(-2.94309, 16.78503), (-2.94956, 16.78609), (-2.95603, 16.78715), (-2.95623, 16.78603), (-2.94976, 16.78497), (-2.94329, 16.78391)], 'a'), 'gd2': ('zone', [(-2.95849, 16.78755), (-2.96496, 16.78861), (-2.97143, 16.78967), (-2.97163, 16.78855), (-2.96516, 16.78749), (-2.95869, 16.78643)], 'a'), 'gd3': ('zone', [(-2.97389, 16.79007), (-2.98036, 16.79113), (-2.98682, 16.79219), (-2.98702, 16.79107), (-2.98056, 16.79001), (-2.97409, 16.78895)], 'a'), 'gd4': ('zone', [(-2.98929, 16.79259), (-2.99575, 16.79365), (-3.00222, 16.79471), (-3.00242, 16.79359), (-2.99595, 16.79253), (-2.98949, 16.79147)], 'a'), 'gd5': ('zone', [(-3.00469, 16.79511), (-3.01115, 16.79617), (-3.01762, 16.79723), (-3.01782, 16.79611), (-3.01135, 16.79505), (-3.00489, 16.79399)], 'a'), 'gd6': ('zone', [(-3.02008, 16.79763), (-3.02655, 16.79869), (-3.03302, 16.79975), (-3.03322, 16.79863), (-3.02675, 16.79757), (-3.02028, 16.79651)], 'a'), 'gd7': ('zone', [(-3.03548, 16.80015), (-3.04195, 16.80121), (-3.04842, 16.80227), (-3.04862, 16.80115), (-3.04215, 16.80009), (-3.03568, 16.79903)], 'a'), 'gd8': ('zone', [(-3.05088, 16.80267), (-3.05735, 16.80373), (-3.06381, 16.80479), (-3.06401, 16.80367), (-3.05755, 16.80261), (-3.05108, 16.80155)], 'a'), 'ge': ('zone', [(-3.06791, 16.80632), (-3.06805, 16.80481), (-3.06846, 16.80335), (-3.06913, 16.80197), (-3.07003, 16.80073), (-3.07115, 16.79966), (-3.07245, 16.79879), (-3.07388, 16.79815), (-3.07541, 16.79776), (-3.07699, 16.79763), (-3.07857, 16.79776), (-3.0801, 16.79815), (-3.08153, 16.79879), (-3.08283, 16.79966), (-3.08395, 16.80073), (-3.08485, 16.80197), (-3.08552, 16.80335), (-3.08593, 16.80481), (-3.08607, 16.80632), (-3.08593, 16.80783), (-3.08552, 16.80929), (-3.08485, 16.81067), (-3.08395, 16.81191), (-3.08283, 16.81298), (-3.08153, 16.81385), (-3.0801, 16.81449), (-3.07857, 16.81488), (-3.07699, 16.81501), (-3.07541, 16.81488), (-3.07388, 16.81449), (-3.07245, 16.81385), (-3.07115, 16.81298), (-3.07003, 16.81191), (-3.06913, 16.81067), (-3.06846, 16.80929), (-3.06805, 16.80783)], 'a'), 'gl': ('label', -3.07699, 16.8186, 'السلامة', 'plain'), 'bd0': ('zone', [(-2.93, 16.77286), (-2.9399, 16.76712), (-2.9498, 16.76137), (-2.94919, 16.7604), (-2.93929, 16.76615), (-2.92938, 16.77189)], 'b'), 'bd1': ('zone', [(-2.95524, 16.76073), (-2.96424, 16.76432), (-2.97324, 16.76791), (-2.9737, 16.76686), (-2.96469, 16.76327), (-2.95569, 16.75968)], 'b'), 'bd2': ('zone', [(-2.97973, 16.76695), (-2.98948, 16.76048), (-2.99923, 16.75402), (-2.99856, 16.75308), (-2.98881, 16.75955), (-2.97905, 16.76601)], 'b'), 'bd3': ('zone', [(-3.00482, 16.75328), (-3.01458, 16.75723), (-3.02433, 16.76118), (-3.02479, 16.76014), (-3.01504, 16.75618), (-3.00528, 16.75223)], 'b'), 'bd4': ('zone', [(-3.03233, 16.76097), (-3.04658, 16.7563), (-3.06084, 16.75163), (-3.06045, 16.75056), (-3.0462, 16.75523), (-3.03195, 16.75989)], 'b'), 'be': ('zone', [(-3.06791, 16.74867), (-3.06805, 16.74716), (-3.06846, 16.7457), (-3.06913, 16.74433), (-3.07003, 16.74308), (-3.07115, 16.74201), (-3.07245, 16.74114), (-3.07388, 16.7405), (-3.07541, 16.74011), (-3.07699, 16.73998), (-3.07857, 16.74011), (-3.0801, 16.7405), (-3.08153, 16.74114), (-3.08283, 16.74201), (-3.08395, 16.74308), (-3.08485, 16.74433), (-3.08552, 16.7457), (-3.08593, 16.74716), (-3.08607, 16.74867), (-3.08593, 16.75018), (-3.08552, 16.75165), (-3.08485, 16.75302), (-3.08395, 16.75426), (-3.08283, 16.75533), (-3.08153, 16.7562), (-3.0801, 16.75684), (-3.07857, 16.75724), (-3.07699, 16.75737), (-3.07541, 16.75724), (-3.07388, 16.75684), (-3.07245, 16.7562), (-3.07115, 16.75533), (-3.07003, 16.75426), (-3.06913, 16.75302), (-3.06846, 16.75165), (-3.06805, 16.75018)], 'b'), 'bl': ('label', -3.05725, 16.74111, 'العطب', 'plain')}, 'acts': [(0.0, 'show', 'st'), (0.0, 'show', 'ls'), ('@تصحبه+0.0', 'show', 'gd0'), ('@تصحبه+0.13', 'show', 'gd1'), ('@تصحبه+0.26', 'show', 'gd2'), ('@تصحبه+0.39', 'show', 'gd3'), ('@تصحبه+0.52', 'show', 'gd4'), ('@تصحبه+0.65', 'show', 'gd5'), ('@تصحبه+0.78', 'show', 'gd6'), ('@تصحبه+0.91', 'show', 'gd7'), ('@تصحبه+1.04', 'show', 'gd8'), ('@السلامة', 'show', 'ge'), ('@السلامة', 'show', 'gl'), ('@يكون+0.0', 'show', 'bd0'), ('@يكون+0.2', 'show', 'bd1'), ('@يكون+0.4', 'show', 'bd2'), ('@يكون+0.6', 'show', 'bd3'), ('@يكون+0.8', 'show', 'bd4'), ('@العطب', 'show', 'be'), ('@العطب', 'show', 'bl')]},
    "alat": {'center': (-3.0, 16.77), 'zoom': 13, 'vcenter': (-3.0, 16.77), 'vzoom': 12.564, 'title': 'من نحو مئتي آلةٍ مرسومة', 'year': 'المقالة الثلاثون', 'legend': [('n', 'المقبض'), ('a', 'موضع العمل')], 'els': {'ka0': ('zone', [(-2.94078, 16.80519), (-2.91314, 16.80519), (-2.91314, 16.80178), (-2.94078, 16.80178)], 'n'), 'ka1': ('zone', [(-2.95163, 16.80443), (-2.94078, 16.80443), (-2.94078, 16.80254), (-2.95163, 16.80254)], 'a'), 'ka2': ('zone', [(-2.95065, 16.80349), (-2.95071, 16.80283), (-2.95089, 16.80219), (-2.95118, 16.8016), (-2.95157, 16.80106), (-2.95206, 16.80059), (-2.95262, 16.80021), (-2.95325, 16.79993), (-2.95391, 16.79976), (-2.9546, 16.79971), (-2.95528, 16.79976), (-2.95595, 16.79993), (-2.95657, 16.80021), (-2.95713, 16.80059), (-2.95762, 16.80106), (-2.95801, 16.8016), (-2.95831, 16.80219), (-2.95848, 16.80283), (-2.95854, 16.80349), (-2.95848, 16.80414), (-2.95831, 16.80478), (-2.95801, 16.80538), (-2.95762, 16.80592), (-2.95713, 16.80638), (-2.95657, 16.80676), (-2.95595, 16.80704), (-2.95528, 16.80721), (-2.9546, 16.80727), (-2.95391, 16.80721), (-2.95325, 16.80704), (-2.95262, 16.80676), (-2.95206, 16.80638), (-2.95157, 16.80592), (-2.95118, 16.80538), (-2.95089, 16.80478), (-2.95071, 16.80414)], 'a'), 'lka': ('label', -2.93485, 16.78685, 'مكواة', 'plain'), 'mb0': ('zone', [(-3.00197, 16.80519), (-2.97828, 16.80519), (-2.97828, 16.80178), (-3.00197, 16.80178)], 'n'), 'mb1': ('zone', [(-3.00197, 16.80594), (-3.00197, 16.80103), (-3.01184, 16.80065), (-3.0227, 16.80538), (-3.01184, 16.80632)], 'a'), 'lmb': ('label', -3.0, 16.78685, 'مشرط', 'plain'), 'mn0': ('zone', [(-3.05527, 16.80538), (-3.04244, 16.80538), (-3.04244, 16.8016), (-3.05527, 16.8016)], 'n'), 'mn1': ('zone', [(-3.05527, 16.80651), (-3.08686, 16.80651), (-3.08686, 16.80273), (-3.08587, 16.80008), (-3.08291, 16.80273), (-3.08193, 16.80008), (-3.07896, 16.80273), (-3.07798, 16.80008), (-3.07502, 16.80273), (-3.07403, 16.80008), (-3.07107, 16.80273), (-3.07008, 16.80008), (-3.06712, 16.80273), (-3.06613, 16.80008), (-3.06317, 16.80273), (-3.06218, 16.80008), (-3.05922, 16.80273), (-3.05824, 16.80008), (-3.05527, 16.80273)], 'a'), 'lmn': ('label', -3.06515, 16.78685, 'منشار', 'plain'), 'sn0': ('zone', [(-2.93683, 16.76342), (-2.91314, 16.76342), (-2.91314, 16.76039), (-2.93683, 16.76039)], 'n'), 'sn1': ('zone', [(-2.93683, 16.76276), (-2.94673, 16.76276), (-2.94832, 16.76239), (-2.94944, 16.76244), (-2.95052, 16.76278), (-2.95147, 16.76339), (-2.95222, 16.76421), (-2.95271, 16.76519), (-2.95291, 16.76626), (-2.95281, 16.76735), (-2.95241, 16.76837), (-2.95174, 16.76925), (-2.95085, 16.76993), (-2.9498, 16.77036), (-2.94855, 16.77051), (-2.94879, 16.7722), (-2.95027, 16.772), (-2.95176, 16.77139), (-2.95302, 16.77043), (-2.95397, 16.76918), (-2.95454, 16.76773), (-2.95469, 16.76619), (-2.9544, 16.76467), (-2.9537, 16.76327), (-2.95264, 16.76211), (-2.9513, 16.76125), (-2.94976, 16.76077), (-2.94813, 16.7607), (-2.94667, 16.76105), (-2.93683, 16.76105)], 'a'), 'lsn': ('label', -2.93485, 16.74527, 'صنّارة', 'plain'), 'jf0': ('zone', [(-2.99822, 16.76191), (-2.99825, 16.76161), (-2.99833, 16.76132), (-2.99846, 16.76105), (-2.99864, 16.76081), (-2.99886, 16.7606), (-2.99911, 16.76043), (-2.99939, 16.76031), (-2.99969, 16.76023), (-3.0, 16.7602), (-3.00031, 16.76023), (-3.00061, 16.76031), (-3.00089, 16.76043), (-3.00114, 16.7606), (-3.00136, 16.76081), (-3.00154, 16.76105), (-3.00167, 16.76132), (-3.00175, 16.76161), (-3.00178, 16.76191), (-3.00175, 16.7622), (-3.00167, 16.76249), (-3.00154, 16.76276), (-3.00136, 16.763), (-3.00114, 16.76321), (-3.00089, 16.76338), (-3.00061, 16.7635), (-3.00031, 16.76358), (-3.0, 16.76361), (-2.99969, 16.76358), (-2.99939, 16.7635), (-2.99911, 16.76338), (-2.99886, 16.76321), (-2.99864, 16.763), (-2.99846, 16.76276), (-2.99833, 16.76249), (-2.99825, 16.7622)], 'n'), 'jf1': ('zone', [(-2.97853, 16.76897), (-2.99241, 16.76593), (-3.0004, 16.76287), (-3.00995, 16.75916), (-3.0215, 16.76141), (-3.02193, 16.75937), (-3.00979, 16.75709), (-2.9996, 16.76094), (-2.9918, 16.76393), (-2.97804, 16.76694)], 'a'), 'jf2': ('zone', [(-2.97804, 16.75687), (-2.9918, 16.75988), (-2.9996, 16.76287), (-3.00979, 16.76672), (-3.02193, 16.76444), (-3.0215, 16.7624), (-3.00995, 16.76465), (-3.0004, 16.76094), (-2.99241, 16.75788), (-2.97853, 16.75484)], 'a'), 'ljf': ('label', -3.0, 16.74527, 'جفت', 'plain'), 'as0': ('zone', [(-3.06929, 16.76191), (-3.06932, 16.76161), (-3.0694, 16.76132), (-3.06953, 16.76105), (-3.06971, 16.76081), (-3.06993, 16.7606), (-3.07018, 16.76043), (-3.07046, 16.76031), (-3.07076, 16.76023), (-3.07107, 16.7602), (-3.07138, 16.76023), (-3.07168, 16.76031), (-3.07196, 16.76043), (-3.07221, 16.7606), (-3.07243, 16.76081), (-3.07261, 16.76105), (-3.07274, 16.76132), (-3.07282, 16.76161), (-3.07284, 16.76191), (-3.07282, 16.7622), (-3.07274, 16.76249), (-3.07261, 16.76276), (-3.07243, 16.763), (-3.07221, 16.76321), (-3.07196, 16.76338), (-3.07168, 16.7635), (-3.07138, 16.76358), (-3.07107, 16.76361), (-3.07076, 16.76358), (-3.07046, 16.7635), (-3.07018, 16.76338), (-3.06993, 16.76321), (-3.06971, 16.763), (-3.06953, 16.76276), (-3.0694, 16.76249), (-3.06932, 16.7622)], 'n'), 'as1': ('zone', [(-3.04361, 16.76794), (-3.05944, 16.76567), (-3.07152, 16.76295), (-3.0778, 16.75843), (-3.0845, 16.75806), (-3.08538, 16.76085), (-3.08755, 16.75993), (-3.08528, 16.75592), (-3.07697, 16.75631), (-3.07062, 16.76086), (-3.05901, 16.76344), (-3.04325, 16.7657)], 'a'), 'as2': ('zone', [(-3.04325, 16.75811), (-3.05901, 16.76037), (-3.07062, 16.76295), (-3.07697, 16.7675), (-3.08528, 16.76789), (-3.08755, 16.76388), (-3.08538, 16.76296), (-3.0845, 16.76575), (-3.0778, 16.76538), (-3.07152, 16.76086), (-3.05944, 16.75814), (-3.04361, 16.75587)], 'a'), 'las': ('label', -3.06515, 16.74527, 'كلّاب الأسنان', 'plain')}, 'acts': [('@المكاوي', 'show', 'ka0'), ('@المكاوي', 'show', 'ka1'), ('@المكاوي', 'show', 'ka2'), ('@المكاوي', 'show', 'lka'), ('@والمشارط', 'show', 'mb0'), ('@والمشارط', 'show', 'mb1'), ('@والمشارط', 'show', 'lmb'), ('@والمناشير', 'show', 'mn0'), ('@والمناشير', 'show', 'mn1'), ('@والمناشير', 'show', 'lmn'), ('@والصنانير', 'show', 'sn0'), ('@والصنانير', 'show', 'sn1'), ('@والصنانير', 'show', 'lsn'), ('@والجفوت', 'show', 'jf0'), ('@والجفوت', 'show', 'jf1'), ('@والجفوت', 'show', 'jf2'), ('@والجفوت', 'show', 'ljf'), ('@الأسنان', 'show', 'as0'), ('@الأسنان', 'show', 'as1'), ('@الأسنان', 'show', 'as2'), ('@الأسنان', 'show', 'las')]},
    "khayt": {'center': (-3.0, 16.77), 'zoom': 13, 'vcenter': (-3.0, 16.77), 'vzoom': 12.564, 'title': 'خيطٌ من مصران الحيوان', 'year': 'وصفه الزهراوي للجراح الباطنة', 'legend': [('a', 'الخيط'), ('n', 'البدن')], 'els': {'tu': ('zone', [(-3.08686, 16.80821), (-2.91314, 16.80821), (-2.91314, 16.78251), (-3.08686, 16.78251)], 'n'), 'td': ('zone', [(-3.08686, 16.7757), (-2.91314, 16.7757), (-2.91314, 16.75), (-3.08686, 16.75)], 'n'), 'lj': ('label', -3.0, 16.81293, 'الجرح', 'plain'), 'th0': ('zone', [(-2.92357, 16.7899), (-2.92673, 16.77931), (-2.92989, 16.76873), (-2.92837, 16.76831), (-2.92521, 16.7789), (-2.92205, 16.78948)], 'a'), 'th1': ('zone', [(-2.93838, 16.7899), (-2.94154, 16.77931), (-2.94469, 16.76873), (-2.94318, 16.76831), (-2.94002, 16.7789), (-2.93686, 16.78948)], 'a'), 'th2': ('zone', [(-2.95318, 16.7899), (-2.95634, 16.77931), (-2.9595, 16.76873), (-2.95798, 16.76831), (-2.95482, 16.7789), (-2.95166, 16.78948)], 'a'), 'th3': ('zone', [(-2.96799, 16.7899), (-2.97115, 16.77931), (-2.97431, 16.76873), (-2.97279, 16.76831), (-2.96963, 16.7789), (-2.96647, 16.78948)], 'a'), 'th4': ('zone', [(-2.98279, 16.7899), (-2.98595, 16.77931), (-2.98911, 16.76873), (-2.98759, 16.76831), (-2.98443, 16.7789), (-2.98128, 16.78948)], 'a'), 'th5': ('zone', [(-2.9976, 16.7899), (-3.00076, 16.77931), (-3.00392, 16.76873), (-3.0024, 16.76831), (-2.99924, 16.7789), (-2.99608, 16.78948)], 'a'), 'th6': ('zone', [(-3.01241, 16.7899), (-3.01557, 16.77931), (-3.01872, 16.76873), (-3.01721, 16.76831), (-3.01405, 16.7789), (-3.01089, 16.78948)], 'a'), 'th7': ('zone', [(-3.02721, 16.7899), (-3.03037, 16.77931), (-3.03353, 16.76873), (-3.03201, 16.76831), (-3.02885, 16.7789), (-3.02569, 16.78948)], 'a'), 'th8': ('zone', [(-3.04202, 16.7899), (-3.04518, 16.77931), (-3.04834, 16.76873), (-3.04682, 16.76831), (-3.04366, 16.7789), (-3.0405, 16.78948)], 'a'), 'th9': ('zone', [(-3.05682, 16.7899), (-3.05998, 16.77931), (-3.06314, 16.76873), (-3.06162, 16.76831), (-3.05846, 16.7789), (-3.05531, 16.78948)], 'a'), 'th10': ('zone', [(-3.07163, 16.7899), (-3.07479, 16.77931), (-3.07795, 16.76873), (-3.07643, 16.76831), (-3.07327, 16.7789), (-3.07011, 16.78948)], 'a'), 'cl': ('zone', [(-3.08686, 16.78326), (-2.91314, 16.78326), (-2.91314, 16.77495), (-3.08686, 16.77495)], 'n')}, 'acts': [(0.0, 'show', 'tu'), (0.0, 'show', 'td'), (0.0, 'show', 'lj'), (0.02, 'show', 'th0'), ('@ويذوب+0.0', 'fade', 'th0', 0), (0.05, 'show', 'th1'), ('@ويذوب+0.15', 'fade', 'th1', 0), (0.08, 'show', 'th2'), ('@ويذوب+0.3', 'fade', 'th2', 0), (0.11, 'show', 'th3'), ('@ويذوب+0.45', 'fade', 'th3', 0), (0.14, 'show', 'th4'), ('@ويذوب+0.6', 'fade', 'th4', 0), (0.17, 'show', 'th5'), ('@ويذوب+0.75', 'fade', 'th5', 0), (0.2, 'show', 'th6'), ('@ويذوب+0.9', 'fade', 'th6', 0), (0.23, 'show', 'th7'), ('@ويذوب+1.05', 'fade', 'th7', 0), (0.26, 'show', 'th8'), ('@ويذوب+1.2', 'fade', 'th8', 0), (0.29, 'show', 'th9'), ('@ويذوب+1.35', 'fade', 'th9', 0), (0.32, 'show', 'th10'), ('@ويذوب+1.5', 'fade', 'th10', 0), ('@مع+0.4', 'show', 'cl')]},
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
    <div id="cr" data-layout-ignore>{"" if name in ('kutub', 'qisman', 'alat', 'khayt') else "Imagery: Esri, Maxar, Earthstar Geographics"}</div>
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
