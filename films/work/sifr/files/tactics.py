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
    "rumi": {'center': (-3.0, 16.77), 'zoom': 13, 'vcenter': (-3.0, 16.77), 'vzoom': 12.564, 'title': '١٢٤٧ × ٨٢٩', 'year': 'بالأرقام الرومانية', 'legend': [('n', 'العدد الأوّل'), ('b', 'العدد الثاني')], 'els': {'r00z': ('zone', [(-3.06712, 16.8101), (-3.05133, 16.8101), (-3.05133, 16.79498), (-3.06712, 16.79498)], 'n'), 'r00t': ('label', -3.05922, 16.80254, 'M', 'big'), 'r01z': ('zone', [(-3.04975, 16.8101), (-3.03395, 16.8101), (-3.03395, 16.79498), (-3.04975, 16.79498)], 'n'), 'r01t': ('label', -3.04185, 16.80254, 'C', 'big'), 'r02z': ('zone', [(-3.03238, 16.8101), (-3.01658, 16.8101), (-3.01658, 16.79498), (-3.03238, 16.79498)], 'n'), 'r02t': ('label', -3.02448, 16.80254, 'C', 'big'), 'r03z': ('zone', [(-3.015, 16.8101), (-2.99921, 16.8101), (-2.99921, 16.79498), (-3.015, 16.79498)], 'n'), 'r03t': ('label', -3.00711, 16.80254, 'X', 'big'), 'r04z': ('zone', [(-2.99763, 16.8101), (-2.98184, 16.8101), (-2.98184, 16.79498), (-2.99763, 16.79498)], 'n'), 'r04t': ('label', -2.98973, 16.80254, 'L', 'big'), 'r05z': ('zone', [(-2.98026, 16.8101), (-2.96447, 16.8101), (-2.96447, 16.79498), (-2.98026, 16.79498)], 'n'), 'r05t': ('label', -2.97236, 16.80254, 'V', 'big'), 'r06z': ('zone', [(-2.96289, 16.8101), (-2.94709, 16.8101), (-2.94709, 16.79498), (-2.96289, 16.79498)], 'n'), 'r06t': ('label', -2.95499, 16.80254, 'I', 'big'), 'r07z': ('zone', [(-2.94551, 16.8101), (-2.92972, 16.8101), (-2.92972, 16.79498), (-2.94551, 16.79498)], 'n'), 'r07t': ('label', -2.93762, 16.80254, 'I', 'big'), 'r10z': ('zone', [(-3.06712, 16.77986), (-3.05133, 16.77986), (-3.05133, 16.76474), (-3.06712, 16.76474)], 'b'), 'r10t': ('label', -3.05922, 16.7723, 'D', 'big'), 'r11z': ('zone', [(-3.04975, 16.77986), (-3.03395, 16.77986), (-3.03395, 16.76474), (-3.04975, 16.76474)], 'b'), 'r11t': ('label', -3.04185, 16.7723, 'C', 'big'), 'r12z': ('zone', [(-3.03238, 16.77986), (-3.01658, 16.77986), (-3.01658, 16.76474), (-3.03238, 16.76474)], 'b'), 'r12t': ('label', -3.02448, 16.7723, 'C', 'big'), 'r13z': ('zone', [(-3.015, 16.77986), (-2.99921, 16.77986), (-2.99921, 16.76474), (-3.015, 16.76474)], 'b'), 'r13t': ('label', -3.00711, 16.7723, 'C', 'big'), 'r14z': ('zone', [(-2.99763, 16.77986), (-2.98184, 16.77986), (-2.98184, 16.76474), (-2.99763, 16.76474)], 'b'), 'r14t': ('label', -2.98973, 16.7723, 'X', 'big'), 'r15z': ('zone', [(-2.98026, 16.77986), (-2.96447, 16.77986), (-2.96447, 16.76474), (-2.98026, 16.76474)], 'b'), 'r15t': ('label', -2.97236, 16.7723, 'X', 'big'), 'r16z': ('zone', [(-2.96289, 16.77986), (-2.94709, 16.77986), (-2.94709, 16.76474), (-2.96289, 16.76474)], 'b'), 'r16t': ('label', -2.95499, 16.7723, 'I', 'big'), 'r17z': ('zone', [(-2.94551, 16.77986), (-2.92972, 16.77986), (-2.92972, 16.76474), (-2.94551, 16.76474)], 'b'), 'r17t': ('label', -2.93762, 16.7723, 'X', 'big'), 'x': ('label', -2.92104, 16.78742, '×', 'big'), 'l': ('label', -3.0, 16.74773, 'لا آحاد، ولا عشرات، ولا مئات', 'plain')}, 'acts': [(0.0, 'show', 'r00z'), (0.0, 'show', 'r00t'), (0.02, 'show', 'r01z'), (0.02, 'show', 'r01t'), (0.04, 'show', 'r02z'), (0.04, 'show', 'r02t'), (0.06, 'show', 'r03z'), (0.06, 'show', 'r03t'), (0.08, 'show', 'r04z'), (0.08, 'show', 'r04t'), (0.1, 'show', 'r05z'), (0.1, 'show', 'r05t'), (0.12, 'show', 'r06z'), (0.12, 'show', 'r06t'), (0.14, 'show', 'r07z'), (0.14, 'show', 'r07t'), (0.12, 'show', 'r10z'), (0.12, 'show', 'r10t'), (0.14, 'show', 'r11z'), (0.14, 'show', 'r11t'), (0.16, 'show', 'r12z'), (0.16, 'show', 'r12t'), (0.18, 'show', 'r13z'), (0.18, 'show', 'r13t'), (0.2, 'show', 'r14z'), (0.2, 'show', 'r14t'), (0.22, 'show', 'r15z'), (0.22, 'show', 'r15t'), (0.24, 'show', 'r16z'), (0.24, 'show', 'r16t'), (0.26, 'show', 'r17z'), (0.26, 'show', 'r17t'), (0.2, 'show', 'x'), ('@خانات', 'show', 'l')]},
    "alf": {'center': (-3.0, 16.77), 'zoom': 13, 'vcenter': (-3.0, 16.77), 'vzoom': 12.564, 'title': 'ماذا يفعل الصفر؟', 'year': 'يحفظ المكان', 'legend': [('a', 'واحد'), ('b', 'صفر')], 'els': {'oz': ('zone', [(-3.06455, 16.80103), (-3.03613, 16.80103), (-3.03613, 16.77381), (-3.06455, 16.77381)], 'a'), 'ot': ('label', -3.05034, 16.78742, '1', 'big'), 'z0': ('zone', [(-3.00296, 16.78742), (-3.00317, 16.78512), (-3.00379, 16.7829), (-3.00481, 16.78081), (-3.00619, 16.77892), (-3.0079, 16.77729), (-3.00987, 16.77596), (-3.01205, 16.77499), (-3.01438, 16.77439), (-3.01678, 16.77419), (-3.01918, 16.77439), (-3.02151, 16.77499), (-3.02369, 16.77596), (-3.02566, 16.77729), (-3.02737, 16.77892), (-3.02875, 16.78081), (-3.02977, 16.7829), (-3.03039, 16.78512), (-3.0306, 16.78742), (-3.03039, 16.78972), (-3.02977, 16.79195), (-3.02875, 16.79404), (-3.02737, 16.79593), (-3.02566, 16.79756), (-3.02369, 16.79888), (-3.02151, 16.79985), (-3.01918, 16.80045), (-3.01678, 16.80065), (-3.01438, 16.80045), (-3.01205, 16.79985), (-3.00987, 16.79888), (-3.0079, 16.79756), (-3.00619, 16.79593), (-3.00481, 16.79404), (-3.00379, 16.79195), (-3.00317, 16.78972)], 'b'), 'i0': ('zone', [(-3.00888, 16.78742), (-3.009, 16.78611), (-3.00936, 16.78484), (-3.00994, 16.78364), (-3.01073, 16.78256), (-3.0117, 16.78163), (-3.01283, 16.78087), (-3.01408, 16.78032), (-3.01541, 16.77998), (-3.01678, 16.77986), (-3.01815, 16.77998), (-3.01948, 16.78032), (-3.02073, 16.78087), (-3.02186, 16.78163), (-3.02283, 16.78256), (-3.02362, 16.78364), (-3.0242, 16.78484), (-3.02456, 16.78611), (-3.02468, 16.78742), (-3.02456, 16.78873), (-3.0242, 16.79001), (-3.02362, 16.7912), (-3.02283, 16.79228), (-3.02186, 16.79321), (-3.02073, 16.79397), (-3.01948, 16.79453), (-3.01815, 16.79487), (-3.01678, 16.79498), (-3.01541, 16.79487), (-3.01408, 16.79453), (-3.01283, 16.79397), (-3.0117, 16.79321), (-3.01073, 16.79228), (-3.00994, 16.7912), (-3.00936, 16.79001), (-3.009, 16.78873)], 'n'), 'l0': ('label', -3.01678, 16.76285, 'عشرة', 'plain'), 'z1': ('zone', [(-2.9694, 16.78742), (-2.96961, 16.78512), (-2.97023, 16.7829), (-2.97125, 16.78081), (-2.97263, 16.77892), (-2.97434, 16.77729), (-2.97631, 16.77596), (-2.97849, 16.77499), (-2.98082, 16.77439), (-2.98322, 16.77419), (-2.98562, 16.77439), (-2.98795, 16.77499), (-2.99013, 16.77596), (-2.9921, 16.77729), (-2.99381, 16.77892), (-2.99519, 16.78081), (-2.99621, 16.7829), (-2.99683, 16.78512), (-2.99704, 16.78742), (-2.99683, 16.78972), (-2.99621, 16.79195), (-2.99519, 16.79404), (-2.99381, 16.79593), (-2.9921, 16.79756), (-2.99013, 16.79888), (-2.98795, 16.79985), (-2.98562, 16.80045), (-2.98322, 16.80065), (-2.98082, 16.80045), (-2.97849, 16.79985), (-2.97631, 16.79888), (-2.97434, 16.79756), (-2.97263, 16.79593), (-2.97125, 16.79404), (-2.97023, 16.79195), (-2.96961, 16.78972)], 'b'), 'i1': ('zone', [(-2.97532, 16.78742), (-2.97544, 16.78611), (-2.9758, 16.78484), (-2.97638, 16.78364), (-2.97717, 16.78256), (-2.97814, 16.78163), (-2.97927, 16.78087), (-2.98052, 16.78032), (-2.98185, 16.77998), (-2.98322, 16.77986), (-2.98459, 16.77998), (-2.98592, 16.78032), (-2.98717, 16.78087), (-2.9883, 16.78163), (-2.98927, 16.78256), (-2.99006, 16.78364), (-2.99064, 16.78484), (-2.991, 16.78611), (-2.99112, 16.78742), (-2.991, 16.78873), (-2.99064, 16.79001), (-2.99006, 16.7912), (-2.98927, 16.79228), (-2.9883, 16.79321), (-2.98717, 16.79397), (-2.98592, 16.79453), (-2.98459, 16.79487), (-2.98322, 16.79498), (-2.98185, 16.79487), (-2.98052, 16.79453), (-2.97927, 16.79397), (-2.97814, 16.79321), (-2.97717, 16.79228), (-2.97638, 16.7912), (-2.9758, 16.79001), (-2.97544, 16.78873)], 'n'), 'l1': ('label', -2.98322, 16.76285, 'مئة', 'plain'), 'z2': ('zone', [(-2.93584, 16.78742), (-2.93605, 16.78512), (-2.93667, 16.7829), (-2.93769, 16.78081), (-2.93907, 16.77892), (-2.94078, 16.77729), (-2.94275, 16.77596), (-2.94493, 16.77499), (-2.94726, 16.77439), (-2.94966, 16.77419), (-2.95206, 16.77439), (-2.95439, 16.77499), (-2.95657, 16.77596), (-2.95854, 16.77729), (-2.96025, 16.77892), (-2.96163, 16.78081), (-2.96265, 16.7829), (-2.96327, 16.78512), (-2.96348, 16.78742), (-2.96327, 16.78972), (-2.96265, 16.79195), (-2.96163, 16.79404), (-2.96025, 16.79593), (-2.95854, 16.79756), (-2.95657, 16.79888), (-2.95439, 16.79985), (-2.95206, 16.80045), (-2.94966, 16.80065), (-2.94726, 16.80045), (-2.94493, 16.79985), (-2.94275, 16.79888), (-2.94078, 16.79756), (-2.93907, 16.79593), (-2.93769, 16.79404), (-2.93667, 16.79195), (-2.93605, 16.78972)], 'b'), 'i2': ('zone', [(-2.94176, 16.78742), (-2.94188, 16.78611), (-2.94224, 16.78484), (-2.94282, 16.78364), (-2.94361, 16.78256), (-2.94458, 16.78163), (-2.94571, 16.78087), (-2.94696, 16.78032), (-2.94829, 16.77998), (-2.94966, 16.77986), (-2.95103, 16.77998), (-2.95236, 16.78032), (-2.95361, 16.78087), (-2.95474, 16.78163), (-2.95571, 16.78256), (-2.9565, 16.78364), (-2.95708, 16.78484), (-2.95744, 16.78611), (-2.95756, 16.78742), (-2.95744, 16.78873), (-2.95708, 16.79001), (-2.9565, 16.7912), (-2.95571, 16.79228), (-2.95474, 16.79321), (-2.95361, 16.79397), (-2.95236, 16.79453), (-2.95103, 16.79487), (-2.94966, 16.79498), (-2.94829, 16.79487), (-2.94696, 16.79453), (-2.94571, 16.79397), (-2.94458, 16.79321), (-2.94361, 16.79228), (-2.94282, 16.7912), (-2.94224, 16.79001), (-2.94188, 16.78873)], 'n'), 'l2': ('label', -2.94966, 16.76285, 'ألف', 'plain')}, 'acts': [(0.0, 'show', 'oz'), (0.0, 'show', 'ot'), ('@ضعها', 'show', 'z0'), ('@ضعها', 'show', 'i0'), ('@ضعها+0.3', 'show', 'l0'), ('@ثانيةً', 'show', 'z1'), ('@ثانيةً', 'show', 'i1'), ('@ثانيةً+0.3', 'show', 'l1'), ('@ثالثةً', 'show', 'z2'), ('@ثالثةً', 'show', 'i2'), ('@ثالثةً+0.3', 'show', 'l2')]},
    "khana": {'center': (-3.0, 16.77), 'zoom': 13, 'vcenter': (-3.0, 16.77), 'vzoom': 12.564, 'title': 'المكان يصنع القيمة', 'year': '١٥ أم ١٠٥؟', 'legend': [('b', 'الصفر يحفظ الخانة')], 'els': {'h0': ('label', -3.02961, 16.82427, 'مئات', 'plain'), 'h1': ('label', -3.0, 16.82427, 'عشرات', 'plain'), 'h2': ('label', -2.97039, 16.82427, 'آحاد', 'plain'), 'a1z': ('zone', [(-3.01145, 16.81728), (-2.98855, 16.81728), (-2.98855, 16.79536), (-3.01145, 16.79536)], 'a'), 'a1t': ('label', -3.0, 16.80632, '1', 'big'), 'a2z': ('zone', [(-2.98184, 16.81728), (-2.95894, 16.81728), (-2.95894, 16.79536), (-2.98184, 16.79536)], 'a'), 'a2t': ('label', -2.97039, 16.80632, '5', 'big'), 'b0z': ('zone', [(-3.04106, 16.78515), (-3.01816, 16.78515), (-3.01816, 16.76323), (-3.04106, 16.76323)], 'a'), 'b0t': ('label', -3.02961, 16.77419, '1', 'big'), 'b1z': ('zone', [(-3.01145, 16.78515), (-2.98855, 16.78515), (-2.98855, 16.76323), (-3.01145, 16.76323)], 'b'), 'b1t': ('label', -3.0, 16.77419, '0', 'big'), 'b2z': ('zone', [(-2.98184, 16.78515), (-2.95894, 16.78515), (-2.95894, 16.76323), (-2.98184, 16.76323)], 'a'), 'b2t': ('label', -2.97039, 16.77419, '5', 'big'), 'l1': ('label', -2.93485, 16.80632, 'خمسة عشر', 'plain'), 'l2': ('label', -2.93485, 16.77419, 'مئةٌ وخمسة', 'plain')}, 'acts': [(0.0, 'show', 'h0'), (0.01, 'show', 'h1'), (0.02, 'show', 'h2'), (0.03, 'show', 'a1z'), (0.03, 'show', 'a1t'), (0.03, 'show', 'a2z'), (0.03, 'show', 'a2t'), ('@يقف', 'show', 'b0z'), ('@يقف', 'show', 'b0t'), ('@يقف', 'show', 'b1z'), ('@يقف', 'show', 'b1t'), ('@يقف', 'show', 'b2z'), ('@يقف', 'show', 'b2t'), ('@خمسة', 'show', 'l1'), ('@مئةٌ', 'show', 'l2')]},
    "wajhan": {'center': (-3.0, 16.77), 'zoom': 13, 'vcenter': (-3.0, 16.77), 'vzoom': 12.564, 'title': 'أختان من أمٍّ واحدة', 'year': 'أشكالها كما نكتبها اليوم', 'legend': [('a', 'أرقام المشرق'), ('b', 'أرقام المغرب')], 'els': {'m0z': ('zone', [(-3.07837, 16.81142), (-3.06376, 16.81142), (-3.06376, 16.79744), (-3.07837, 16.79744)], 'a'), 'm0t': ('label', -3.07107, 16.80443, '٠', 'big'), 'g0z': ('zone', [(-3.07837, 16.77551), (-3.06376, 16.77551), (-3.06376, 16.76153), (-3.07837, 16.76153)], 'b'), 'g0t': ('label', -3.07107, 16.76852, '0', 'big'), 'm1z': ('zone', [(-3.06258, 16.81142), (-3.04797, 16.81142), (-3.04797, 16.79744), (-3.06258, 16.79744)], 'a'), 'm1t': ('label', -3.05527, 16.80443, '١', 'big'), 'g1z': ('zone', [(-3.06258, 16.77551), (-3.04797, 16.77551), (-3.04797, 16.76153), (-3.06258, 16.76153)], 'b'), 'g1t': ('label', -3.05527, 16.76852, '1', 'big'), 'm2z': ('zone', [(-3.04679, 16.81142), (-3.03218, 16.81142), (-3.03218, 16.79744), (-3.04679, 16.79744)], 'a'), 'm2t': ('label', -3.03948, 16.80443, '٢', 'big'), 'g2z': ('zone', [(-3.04679, 16.77551), (-3.03218, 16.77551), (-3.03218, 16.76153), (-3.04679, 16.76153)], 'b'), 'g2t': ('label', -3.03948, 16.76852, '2', 'big'), 'm3z': ('zone', [(-3.03099, 16.81142), (-3.01639, 16.81142), (-3.01639, 16.79744), (-3.03099, 16.79744)], 'a'), 'm3t': ('label', -3.02369, 16.80443, '٣', 'big'), 'g3z': ('zone', [(-3.03099, 16.77551), (-3.01639, 16.77551), (-3.01639, 16.76153), (-3.03099, 16.76153)], 'b'), 'g3t': ('label', -3.02369, 16.76852, '3', 'big'), 'm4z': ('zone', [(-3.0152, 16.81142), (-3.00059, 16.81142), (-3.00059, 16.79744), (-3.0152, 16.79744)], 'a'), 'm4t': ('label', -3.0079, 16.80443, '٤', 'big'), 'g4z': ('zone', [(-3.0152, 16.77551), (-3.00059, 16.77551), (-3.00059, 16.76153), (-3.0152, 16.76153)], 'b'), 'g4t': ('label', -3.0079, 16.76852, '4', 'big'), 'm5z': ('zone', [(-2.99941, 16.81142), (-2.9848, 16.81142), (-2.9848, 16.79744), (-2.99941, 16.79744)], 'a'), 'm5t': ('label', -2.9921, 16.80443, '٥', 'big'), 'g5z': ('zone', [(-2.99941, 16.77551), (-2.9848, 16.77551), (-2.9848, 16.76153), (-2.99941, 16.76153)], 'b'), 'g5t': ('label', -2.9921, 16.76852, '5', 'big'), 'm6z': ('zone', [(-2.98361, 16.81142), (-2.96901, 16.81142), (-2.96901, 16.79744), (-2.98361, 16.79744)], 'a'), 'm6t': ('label', -2.97631, 16.80443, '٦', 'big'), 'g6z': ('zone', [(-2.98361, 16.77551), (-2.96901, 16.77551), (-2.96901, 16.76153), (-2.98361, 16.76153)], 'b'), 'g6t': ('label', -2.97631, 16.76852, '6', 'big'), 'm7z': ('zone', [(-2.96782, 16.81142), (-2.95321, 16.81142), (-2.95321, 16.79744), (-2.96782, 16.79744)], 'a'), 'm7t': ('label', -2.96052, 16.80443, '٧', 'big'), 'g7z': ('zone', [(-2.96782, 16.77551), (-2.95321, 16.77551), (-2.95321, 16.76153), (-2.96782, 16.76153)], 'b'), 'g7t': ('label', -2.96052, 16.76852, '7', 'big'), 'm8z': ('zone', [(-2.95203, 16.81142), (-2.93742, 16.81142), (-2.93742, 16.79744), (-2.95203, 16.79744)], 'a'), 'm8t': ('label', -2.94473, 16.80443, '٨', 'big'), 'g8z': ('zone', [(-2.95203, 16.77551), (-2.93742, 16.77551), (-2.93742, 16.76153), (-2.95203, 16.76153)], 'b'), 'g8t': ('label', -2.94473, 16.76852, '8', 'big'), 'm9z': ('zone', [(-2.93624, 16.81142), (-2.92163, 16.81142), (-2.92163, 16.79744), (-2.93624, 16.79744)], 'a'), 'm9t': ('label', -2.92893, 16.80443, '٩', 'big'), 'g9z': ('zone', [(-2.93624, 16.77551), (-2.92163, 16.77551), (-2.92163, 16.76153), (-2.93624, 16.76153)], 'b'), 'g9t': ('label', -2.92893, 16.76852, '9', 'big'), 'l1': ('label', -3.0, 16.8186, 'المشرق', 'plain'), 'l2': ('label', -3.0, 16.75245, 'المغرب والأندلس', 'plain')}, 'acts': [(0.0, 'show', 'm0z'), (0.0, 'show', 'm0t'), ('@وكتبها+0.0', 'show', 'g0z'), ('@وكتبها+0.0', 'show', 'g0t'), (0.02, 'show', 'm1z'), (0.02, 'show', 'm1t'), ('@وكتبها+0.1', 'show', 'g1z'), ('@وكتبها+0.1', 'show', 'g1t'), (0.04, 'show', 'm2z'), (0.04, 'show', 'm2t'), ('@وكتبها+0.2', 'show', 'g2z'), ('@وكتبها+0.2', 'show', 'g2t'), (0.06, 'show', 'm3z'), (0.06, 'show', 'm3t'), ('@وكتبها+0.3', 'show', 'g3z'), ('@وكتبها+0.3', 'show', 'g3t'), (0.08, 'show', 'm4z'), (0.08, 'show', 'm4t'), ('@وكتبها+0.4', 'show', 'g4z'), ('@وكتبها+0.4', 'show', 'g4t'), (0.1, 'show', 'm5z'), (0.1, 'show', 'm5t'), ('@وكتبها+0.5', 'show', 'g5z'), ('@وكتبها+0.5', 'show', 'g5t'), (0.12, 'show', 'm6z'), (0.12, 'show', 'm6t'), ('@وكتبها+0.6', 'show', 'g6z'), ('@وكتبها+0.6', 'show', 'g6t'), (0.14, 'show', 'm7z'), (0.14, 'show', 'm7t'), ('@وكتبها+0.7', 'show', 'g7z'), ('@وكتبها+0.7', 'show', 'g7t'), (0.16, 'show', 'm8z'), (0.16, 'show', 'm8t'), ('@وكتبها+0.8', 'show', 'g8z'), ('@وكتبها+0.8', 'show', 'g8t'), (0.18, 'show', 'm9z'), (0.18, 'show', 'm9t'), ('@وكتبها+0.9', 'show', 'g9z'), ('@وكتبها+0.9', 'show', 'g9t'), (0.0, 'show', 'l1'), ('@وكتبها', 'show', 'l2')]},
    "kalima": {'center': (-3.0, 16.77), 'zoom': 13, 'vcenter': (-3.0, 16.77), 'vzoom': 12.564, 'title': 'كلمةٌ عربية في لغات العالم', 'year': 'من صفر إلى زيرو', 'legend': [('a', 'العربية'), ('n', 'لاتينية ليوناردو')], 'els': {'sz': ('zone', [(-3.02172, 16.81917), (-2.97828, 16.81917), (-2.97828, 16.80481), (-3.02172, 16.80481)], 'a'), 'st': ('label', -3.0, 16.81199, 'صِفر', 'plain'), 'fz': ('zone', [(-3.0612, 16.79082), (-3.01777, 16.79082), (-3.01777, 16.77646), (-3.0612, 16.77646)], 'n'), 'ft': ('label', -3.03948, 16.78364, 'zephirum', 'plain'), 'zz': ('zone', [(-3.0612, 16.76058), (-3.01777, 16.76058), (-3.01777, 16.74622), (-3.0612, 16.74622)], 'b'), 'zt': ('label', -3.03948, 16.7534, 'zero', 'plain'), 'cz': ('zone', [(-2.98223, 16.76058), (-2.9388, 16.76058), (-2.9388, 16.74622), (-2.98223, 16.74622)], 'c'), 'ct': ('label', -2.96052, 16.7534, 'cipher', 'plain'), 'r1': ('zone', [(-3.00924, 16.80416), (-3.02108, 16.79849), (-3.03293, 16.79282), (-3.03222, 16.79147), (-3.02037, 16.79714), (-3.00853, 16.80281)], 'n'), 'r2': ('zone', [(-3.04027, 16.77514), (-3.04027, 16.76852), (-3.04027, 16.76191), (-3.03869, 16.76191), (-3.03869, 16.76852), (-3.03869, 16.77514)], 'b'), 'r3': ('zone', [(-2.9918, 16.8031), (-2.97896, 16.78231), (-2.96613, 16.76152), (-2.96477, 16.76229), (-2.97761, 16.78308), (-2.99044, 16.80387)], 'c')}, 'acts': [(0.0, 'show', 'sz'), (0.0, 'show', 'st'), ('@زفيروم', 'show', 'fz'), ('@زفيروم', 'show', 'ft'), ('@زيرو', 'show', 'zz'), ('@زيرو', 'show', 'zt'), ('@سايفر', 'show', 'cz'), ('@سايفر', 'show', 'ct'), ('@زفيروم', 'show', 'r1'), ('@زيرو', 'show', 'r2'), ('@سايفر', 'show', 'r3')]},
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
                           "left": (34, 10, "start"), "plain": (0, 10, "middle"), "big": (0, 30, "middle")}[pos]
            svg.append(f'<g id="{eid}" class="el" transform="translate({x},{y})"><text class="tl"{' style="font-size:88px"' if pos=="big" else ""} x="{dx}" y="{dy}" text-anchor="{anc}">{esc(e[3])}</text></g>')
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
