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
    "qutb": {'center': (-3.0, 16.77), 'zoom': 13, 'vcenter': (-3.0, 16.77), 'vzoom': 12.564, 'title': 'ارتفاع نجم القطب', 'year': 'يُقاس بعرض الأصابع', 'legend': [('a', 'نجم القطب'), ('c', 'إصبع')], 'els': {'hz': ('zone', [(-3.07502, 16.75189), (-2.92498, 16.75189), (-2.92498, 16.75094), (-3.07502, 16.75094)], 'n'), 'lh': ('label', -2.93485, 16.74281, 'الأفق', 'plain'), 's0': ('zone', [(-2.95163, 16.80481), (-2.95168, 16.80432), (-2.95181, 16.80384), (-2.95203, 16.80339), (-2.95233, 16.80299), (-2.95269, 16.80264), (-2.95311, 16.80235), (-2.95358, 16.80214), (-2.95408, 16.80202), (-2.9546, 16.80197), (-2.95511, 16.80202), (-2.95561, 16.80214), (-2.95608, 16.80235), (-2.9565, 16.80264), (-2.95686, 16.80299), (-2.95716, 16.80339), (-2.95738, 16.80384), (-2.95751, 16.80432), (-2.95756, 16.80481), (-2.95751, 16.8053), (-2.95738, 16.80578), (-2.95716, 16.80623), (-2.95686, 16.80663), (-2.9565, 16.80698), (-2.95608, 16.80726), (-2.95561, 16.80747), (-2.95511, 16.8076), (-2.9546, 16.80764), (-2.95408, 16.8076), (-2.95358, 16.80747), (-2.95311, 16.80726), (-2.95269, 16.80698), (-2.95233, 16.80663), (-2.95203, 16.80623), (-2.95181, 16.80578), (-2.95168, 16.8053)], 'a'), 'l0': ('label', -2.9546, 16.73676, 'شمالًا', 'plain'), 'f00': ('zone', [(-2.96368, 16.76398), (-2.94551, 16.76398), (-2.94551, 16.7534), (-2.96368, 16.7534)], 'c'), 'f01': ('zone', [(-2.96368, 16.7757), (-2.94551, 16.7757), (-2.94551, 16.76512), (-2.96368, 16.76512)], 'c'), 'f02': ('zone', [(-2.96368, 16.78742), (-2.94551, 16.78742), (-2.94551, 16.77684), (-2.96368, 16.77684)], 'c'), 'f03': ('zone', [(-2.96368, 16.79914), (-2.94551, 16.79914), (-2.94551, 16.78856), (-2.96368, 16.78856)], 'c'), 's1': ('zone', [(-2.99704, 16.79309), (-2.99708, 16.7926), (-2.99722, 16.79212), (-2.99744, 16.79167), (-2.99773, 16.79127), (-2.9981, 16.79092), (-2.99852, 16.79064), (-2.99899, 16.79043), (-2.99949, 16.7903), (-3.0, 16.79026), (-3.00051, 16.7903), (-3.00101, 16.79043), (-3.00148, 16.79064), (-3.0019, 16.79092), (-3.00227, 16.79127), (-3.00256, 16.79167), (-3.00278, 16.79212), (-3.00292, 16.7926), (-3.00296, 16.79309), (-3.00292, 16.79358), (-3.00278, 16.79406), (-3.00256, 16.79451), (-3.00227, 16.79491), (-3.0019, 16.79526), (-3.00148, 16.79555), (-3.00101, 16.79576), (-3.00051, 16.79588), (-3.0, 16.79593), (-2.99949, 16.79588), (-2.99899, 16.79576), (-2.99852, 16.79555), (-2.9981, 16.79526), (-2.99773, 16.79491), (-2.99744, 16.79451), (-2.99722, 16.79406), (-2.99708, 16.79358)], 'a'), 'l1': ('label', -3.0, 16.73676, 'أبعد جنوبًا', 'plain'), 'f10': ('zone', [(-3.00908, 16.76398), (-2.99092, 16.76398), (-2.99092, 16.7534), (-3.00908, 16.7534)], 'c'), 'f11': ('zone', [(-3.00908, 16.7757), (-2.99092, 16.7757), (-2.99092, 16.76512), (-3.00908, 16.76512)], 'c'), 'f12': ('zone', [(-3.00908, 16.78742), (-2.99092, 16.78742), (-2.99092, 16.77684), (-3.00908, 16.77684)], 'c'), 's2': ('zone', [(-3.04244, 16.78137), (-3.04249, 16.78088), (-3.04262, 16.7804), (-3.04284, 16.77996), (-3.04314, 16.77955), (-3.0435, 16.7792), (-3.04392, 16.77892), (-3.04439, 16.77871), (-3.04489, 16.77858), (-3.0454, 16.77854), (-3.04592, 16.77858), (-3.04642, 16.77871), (-3.04689, 16.77892), (-3.04731, 16.7792), (-3.04767, 16.77955), (-3.04797, 16.77996), (-3.04819, 16.7804), (-3.04832, 16.78088), (-3.04837, 16.78137), (-3.04832, 16.78187), (-3.04819, 16.78234), (-3.04797, 16.78279), (-3.04767, 16.7832), (-3.04731, 16.78355), (-3.04689, 16.78383), (-3.04642, 16.78404), (-3.04592, 16.78417), (-3.0454, 16.78421), (-3.04489, 16.78417), (-3.04439, 16.78404), (-3.04392, 16.78383), (-3.0435, 16.78355), (-3.04314, 16.7832), (-3.04284, 16.78279), (-3.04262, 16.78234), (-3.04249, 16.78187)], 'a'), 'l2': ('label', -3.0454, 16.73676, 'أبعد وأبعد', 'plain'), 'f20': ('zone', [(-3.05449, 16.76398), (-3.03632, 16.76398), (-3.03632, 16.7534), (-3.05449, 16.7534)], 'c'), 'f21': ('zone', [(-3.05449, 16.7757), (-3.03632, 16.7757), (-3.03632, 16.76512), (-3.05449, 16.76512)], 'c')}, 'acts': [(0.0, 'show', 'hz'), (0.0, 'show', 'lh'), ('@القطب', 'show', 's0'), ('@القطب+.6', 'show', 'l0'), ('@القطب+0.35', 'show', 'f00'), ('@القطب+0.51', 'show', 'f01'), ('@القطب+0.67', 'show', 'f02'), ('@القطب+0.83', 'show', 'f03'), ('@جنوبًا', 'show', 's1'), ('@جنوبًا+.6', 'show', 'l1'), ('@جنوبًا+0.35', 'show', 'f10'), ('@جنوبًا+0.51', 'show', 'f11'), ('@جنوبًا+0.67', 'show', 'f12'), ('@بعد', 'show', 's2'), ('@بعد+.6', 'show', 'l2'), ('@بعد+0.35', 'show', 'f20'), ('@بعد+0.51', 'show', 'f21')]},
    "akhnan": {'center': (-3.0, 16.77), 'zoom': 13, 'vcenter': (-3.0, 16.77), 'vzoom': 12.564, 'title': 'الأخنان', 'year': 'اثنتان وثلاثون جهةً بأسماء النجوم', 'legend': [('a', 'جهة نجم'), ('n', 'خنّ')], 'els': {'o': ('zone', [(-2.96387, 16.77797), (-2.96442, 16.77197), (-2.96605, 16.76614), (-2.96871, 16.76068), (-2.97233, 16.75574), (-2.97678, 16.75147), (-2.98194, 16.74801), (-2.98764, 16.74547), (-2.99373, 16.74391), (-3.0, 16.74338), (-3.00627, 16.74391), (-3.01236, 16.74547), (-3.01806, 16.74801), (-3.02322, 16.75147), (-3.02767, 16.75574), (-3.03129, 16.76068), (-3.03395, 16.76614), (-3.03558, 16.77197), (-3.03613, 16.77797), (-3.03558, 16.78398), (-3.03395, 16.7898), (-3.03129, 16.79526), (-3.02767, 16.8002), (-3.02322, 16.80447), (-3.01806, 16.80792), (-3.01236, 16.81047), (-3.00627, 16.81203), (-3.0, 16.81256), (-2.99373, 16.81203), (-2.98764, 16.81047), (-2.98194, 16.80792), (-2.97678, 16.80447), (-2.97233, 16.8002), (-2.96871, 16.79526), (-2.96605, 16.7898), (-2.96442, 16.78398)], 'n'), 'i': ('zone', [(-2.96664, 16.77797), (-2.96714, 16.77242), (-2.96865, 16.76705), (-2.97111, 16.762), (-2.97444, 16.75744), (-2.97856, 16.7535), (-2.98332, 16.75031), (-2.98859, 16.74795), (-2.99421, 16.74651), (-3.0, 16.74603), (-3.00579, 16.74651), (-3.01141, 16.74795), (-3.01668, 16.75031), (-3.02144, 16.7535), (-3.02556, 16.75744), (-3.02889, 16.762), (-3.03135, 16.76705), (-3.03286, 16.77242), (-3.03336, 16.77797), (-3.03286, 16.78352), (-3.03135, 16.7889), (-3.02889, 16.79394), (-3.02556, 16.7985), (-3.02144, 16.80244), (-3.01668, 16.80563), (-3.01141, 16.80798), (-3.00579, 16.80943), (-3.0, 16.80991), (-2.99421, 16.80943), (-2.98859, 16.80798), (-2.98332, 16.80563), (-2.97856, 16.80244), (-2.97444, 16.7985), (-2.97111, 16.79394), (-2.96865, 16.7889), (-2.96714, 16.78352)], 'c'), 'k0': ('zone', [(-2.99951, 16.79782), (-2.99951, 16.80349), (-2.99951, 16.80915), (-3.00049, 16.80915), (-3.00049, 16.80349), (-3.00049, 16.79782)], 'n'), 'k1': ('zone', [(-2.99393, 16.80476), (-2.99355, 16.80661), (-2.99316, 16.80846), (-2.99413, 16.80865), (-2.99451, 16.80679), (-2.9949, 16.80494)], 'n'), 'k2': ('zone', [(-2.98859, 16.80311), (-2.98783, 16.80485), (-2.98708, 16.8066), (-2.98799, 16.80696), (-2.98875, 16.80522), (-2.9895, 16.80347)], 'n'), 'k3': ('zone', [(-2.98369, 16.80049), (-2.98259, 16.80207), (-2.98149, 16.80364), (-2.98231, 16.80416), (-2.98341, 16.80259), (-2.98451, 16.80102)], 'n'), 'k4': ('zone', [(-2.98192, 16.79461), (-2.97927, 16.79715), (-2.97662, 16.79969), (-2.97732, 16.80036), (-2.97997, 16.79782), (-2.98262, 16.79528)], 'n'), 'k5': ('zone', [(-2.97593, 16.7928), (-2.97428, 16.79385), (-2.97264, 16.7949), (-2.97319, 16.79569), (-2.97483, 16.79464), (-2.97647, 16.79359)], 'n'), 'k6': ('zone', [(-2.97337, 16.78802), (-2.97154, 16.78875), (-2.96972, 16.78947), (-2.9701, 16.79034), (-2.97192, 16.78962), (-2.97374, 16.7889)], 'n'), 'k7': ('zone', [(-2.97183, 16.78285), (-2.96989, 16.78322), (-2.96796, 16.78359), (-2.96815, 16.78452), (-2.97009, 16.78415), (-2.97202, 16.78378)], 'n'), 'k8': ('zone', [(-2.97927, 16.7775), (-2.97335, 16.7775), (-2.96743, 16.7775), (-2.96743, 16.77844), (-2.97335, 16.77844), (-2.97927, 16.77844)], 'n'), 'k9': ('zone', [(-2.97202, 16.77216), (-2.97009, 16.77179), (-2.96815, 16.77142), (-2.96796, 16.77235), (-2.96989, 16.77272), (-2.97183, 16.77309)], 'n'), 'k10': ('zone', [(-2.97374, 16.76705), (-2.97192, 16.76632), (-2.9701, 16.7656), (-2.96972, 16.76647), (-2.97154, 16.7672), (-2.97337, 16.76792)], 'n'), 'k11': ('zone', [(-2.97647, 16.76235), (-2.97483, 16.7613), (-2.97319, 16.76025), (-2.97264, 16.76104), (-2.97428, 16.76209), (-2.97593, 16.76314)], 'n'), 'k12': ('zone', [(-2.98262, 16.76066), (-2.97997, 16.75812), (-2.97732, 16.75558), (-2.97662, 16.75625), (-2.97927, 16.75879), (-2.98192, 16.76133)], 'n'), 'k13': ('zone', [(-2.98451, 16.75492), (-2.98341, 16.75335), (-2.98231, 16.75178), (-2.98149, 16.7523), (-2.98259, 16.75387), (-2.98369, 16.75545)], 'n'), 'k14': ('zone', [(-2.9895, 16.75247), (-2.98875, 16.75072), (-2.98799, 16.74898), (-2.98708, 16.74934), (-2.98783, 16.75108), (-2.98859, 16.75283)], 'n'), 'k15': ('zone', [(-2.9949, 16.751), (-2.99451, 16.74914), (-2.99413, 16.74729), (-2.99316, 16.74747), (-2.99355, 16.74933), (-2.99393, 16.75118)], 'n'), 'k16': ('zone', [(-3.00049, 16.75812), (-3.00049, 16.75245), (-3.00049, 16.74678), (-2.99951, 16.74678), (-2.99951, 16.75245), (-2.99951, 16.75812)], 'n'), 'k17': ('zone', [(-3.00607, 16.75118), (-3.00645, 16.74933), (-3.00684, 16.74747), (-3.00587, 16.74729), (-3.00549, 16.74914), (-3.0051, 16.751)], 'n'), 'k18': ('zone', [(-3.01141, 16.75283), (-3.01217, 16.75108), (-3.01292, 16.74934), (-3.01201, 16.74898), (-3.01125, 16.75072), (-3.0105, 16.75247)], 'n'), 'k19': ('zone', [(-3.01631, 16.75545), (-3.01741, 16.75387), (-3.01851, 16.7523), (-3.01769, 16.75178), (-3.01659, 16.75335), (-3.01549, 16.75492)], 'n'), 'k20': ('zone', [(-3.01808, 16.76133), (-3.02073, 16.75879), (-3.02338, 16.75625), (-3.02268, 16.75558), (-3.02003, 16.75812), (-3.01738, 16.76066)], 'n'), 'k21': ('zone', [(-3.02407, 16.76314), (-3.02572, 16.76209), (-3.02736, 16.76104), (-3.02681, 16.76025), (-3.02517, 16.7613), (-3.02353, 16.76235)], 'n'), 'k22': ('zone', [(-3.02663, 16.76792), (-3.02846, 16.7672), (-3.03028, 16.76647), (-3.0299, 16.7656), (-3.02808, 16.76632), (-3.02626, 16.76705)], 'n'), 'k23': ('zone', [(-3.02817, 16.77309), (-3.03011, 16.77272), (-3.03204, 16.77235), (-3.03185, 16.77142), (-3.02991, 16.77179), (-3.02798, 16.77216)], 'n'), 'k24': ('zone', [(-3.02073, 16.77844), (-3.02665, 16.77844), (-3.03257, 16.77844), (-3.03257, 16.7775), (-3.02665, 16.7775), (-3.02073, 16.7775)], 'n'), 'k25': ('zone', [(-3.02798, 16.78378), (-3.02991, 16.78415), (-3.03185, 16.78452), (-3.03204, 16.78359), (-3.03011, 16.78322), (-3.02817, 16.78285)], 'n'), 'k26': ('zone', [(-3.02626, 16.7889), (-3.02808, 16.78962), (-3.0299, 16.79034), (-3.03028, 16.78947), (-3.02846, 16.78875), (-3.02663, 16.78802)], 'n'), 'k27': ('zone', [(-3.02353, 16.79359), (-3.02517, 16.79464), (-3.02681, 16.79569), (-3.02736, 16.7949), (-3.02572, 16.79385), (-3.02407, 16.7928)], 'n'), 'k28': ('zone', [(-3.01738, 16.79528), (-3.02003, 16.79782), (-3.02268, 16.80036), (-3.02338, 16.79969), (-3.02073, 16.79715), (-3.01808, 16.79461)], 'n'), 'k29': ('zone', [(-3.01549, 16.80102), (-3.01659, 16.80259), (-3.01769, 16.80416), (-3.01851, 16.80364), (-3.01741, 16.80207), (-3.01631, 16.80049)], 'n'), 'k30': ('zone', [(-3.0105, 16.80347), (-3.01125, 16.80522), (-3.01201, 16.80696), (-3.01292, 16.8066), (-3.01217, 16.80485), (-3.01141, 16.80311)], 'n'), 'k31': ('zone', [(-3.0051, 16.80494), (-3.00549, 16.80679), (-3.00587, 16.80865), (-3.00684, 16.80846), (-3.00645, 16.80661), (-3.00607, 16.80476)], 'n'), 'n0': ('label', -3.0, 16.81993, 'الشمال', 'plain'), 'n1': ('label', -3.0, 16.73487, 'الجنوب', 'plain'), 'p0': ('zone', [(-2.99966, 16.77719), (-2.98461, 16.78315), (-2.96957, 16.78912), (-2.97025, 16.79069), (-2.98529, 16.78472), (-3.00034, 16.77876)], 'a'), 'q0': ('zone', [(-2.95912, 16.79309), (-2.95916, 16.79263), (-2.95928, 16.79218), (-2.95949, 16.79176), (-2.95976, 16.79139), (-2.96011, 16.79106), (-2.9605, 16.7908), (-2.96094, 16.7906), (-2.9614, 16.79048), (-2.96188, 16.79044), (-2.96236, 16.79048), (-2.96283, 16.7906), (-2.96326, 16.7908), (-2.96366, 16.79106), (-2.964, 16.79139), (-2.96428, 16.79176), (-2.96448, 16.79218), (-2.9646, 16.79263), (-2.96465, 16.79309), (-2.9646, 16.79355), (-2.96448, 16.79399), (-2.96428, 16.79441), (-2.964, 16.79479), (-2.96366, 16.79511), (-2.96326, 16.79538), (-2.96283, 16.79557), (-2.96236, 16.79569), (-2.96188, 16.79573), (-2.9614, 16.79569), (-2.96094, 16.79557), (-2.9605, 16.79538), (-2.96011, 16.79511), (-2.95976, 16.79479), (-2.95949, 16.79441), (-2.95928, 16.79399), (-2.95916, 16.79355)], 'a'), 't0': ('label', -2.94437, 16.79497, 'مطلع الثريّا', 'plain'), 'p1': ('zone', [(-3.00082, 16.7783), (-3.00705, 16.76389), (-3.01329, 16.74948), (-3.01164, 16.74883), (-3.00541, 16.76324), (-2.99918, 16.77765)], 'a'), 'q1': ('zone', [(-3.01303, 16.74147), (-3.01307, 16.74101), (-3.01319, 16.74057), (-3.0134, 16.74015), (-3.01367, 16.73977), (-3.01401, 16.73944), (-3.01441, 16.73918), (-3.01484, 16.73899), (-3.01531, 16.73887), (-3.01579, 16.73883), (-3.01627, 16.73887), (-3.01673, 16.73899), (-3.01717, 16.73918), (-3.01757, 16.73944), (-3.01791, 16.73977), (-3.01818, 16.74015), (-3.01839, 16.74057), (-3.01851, 16.74101), (-3.01855, 16.74147), (-3.01851, 16.74193), (-3.01839, 16.74238), (-3.01818, 16.7428), (-3.01791, 16.74317), (-3.01757, 16.7435), (-3.01717, 16.74376), (-3.01673, 16.74396), (-3.01627, 16.74408), (-3.01579, 16.74412), (-3.01531, 16.74408), (-3.01484, 16.74396), (-3.01441, 16.74376), (-3.01401, 16.7435), (-3.01367, 16.74317), (-3.0134, 16.7428), (-3.01319, 16.74238), (-3.01307, 16.74193)], 'a'), 't1': ('label', -3.02304, 16.74287, 'مغيب سُهيل', 'plain')}, 'acts': [(0.0, 'show', 'o'), (0.0, 'show', 'i'), ('@فقسموها+0.00', 'show', 'k0'), ('@فقسموها+0.06', 'show', 'k1'), ('@فقسموها+0.12', 'show', 'k2'), ('@فقسموها+0.18', 'show', 'k3'), ('@فقسموها+0.24', 'show', 'k4'), ('@فقسموها+0.30', 'show', 'k5'), ('@فقسموها+0.36', 'show', 'k6'), ('@فقسموها+0.42', 'show', 'k7'), ('@فقسموها+0.48', 'show', 'k8'), ('@فقسموها+0.54', 'show', 'k9'), ('@فقسموها+0.60', 'show', 'k10'), ('@فقسموها+0.66', 'show', 'k11'), ('@فقسموها+0.72', 'show', 'k12'), ('@فقسموها+0.78', 'show', 'k13'), ('@فقسموها+0.84', 'show', 'k14'), ('@فقسموها+0.90', 'show', 'k15'), ('@فقسموها+0.96', 'show', 'k16'), ('@فقسموها+1.02', 'show', 'k17'), ('@فقسموها+1.08', 'show', 'k18'), ('@فقسموها+1.14', 'show', 'k19'), ('@فقسموها+1.20', 'show', 'k20'), ('@فقسموها+1.26', 'show', 'k21'), ('@فقسموها+1.32', 'show', 'k22'), ('@فقسموها+1.38', 'show', 'k23'), ('@فقسموها+1.44', 'show', 'k24'), ('@فقسموها+1.50', 'show', 'k25'), ('@فقسموها+1.56', 'show', 'k26'), ('@فقسموها+1.62', 'show', 'k27'), ('@فقسموها+1.68', 'show', 'k28'), ('@فقسموها+1.74', 'show', 'k29'), ('@فقسموها+1.80', 'show', 'k30'), ('@فقسموها+1.86', 'show', 'k31'), ('@فقسموها', 'show', 'n0'), ('@فقسموها', 'show', 'n1'), ('@الثريّا', 'show', 'p0'), ('@الثريّا', 'show', 'q0'), ('@الثريّا', 'show', 't0'), ('@سُهيل', 'show', 'p1'), ('@سُهيل', 'show', 'q1'), ('@سُهيل', 'show', 't1')]},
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
    <div id="cr" data-layout-ignore>{"" if name in ('qutb', 'akhnan') else "Imagery: Esri, Maxar, Earthstar Geographics"}</div>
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
