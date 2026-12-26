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
    "khizana": {'center': (-3.0, 16.77), 'zoom': 13, 'vcenter': (-3.0, 16.77), 'vzoom': 12.564, 'title': 'دار كتب السلطان', 'year': 'بخارى', 'legend': [('n', 'بيوت الدار'), ('a', 'صناديق الكتب')], 'els': {'rm0': ('zone', [(-3.0839, 16.81577), (-3.03455, 16.81577), (-3.03455, 16.78364), (-3.0839, 16.78364)], 'n'), 'bx0': ('zone', [(-3.07738, 16.80481), (-3.07067, 16.80481), (-3.07067, 16.79838), (-3.07738, 16.79838)], 'a'), 'bx1': ('zone', [(-3.06751, 16.80481), (-3.0608, 16.80481), (-3.0608, 16.79838), (-3.06751, 16.79838)], 'a'), 'bx2': ('zone', [(-3.05764, 16.80481), (-3.05093, 16.80481), (-3.05093, 16.79838), (-3.05764, 16.79838)], 'a'), 'bx3': ('zone', [(-3.04777, 16.80481), (-3.04106, 16.80481), (-3.04106, 16.79838), (-3.04777, 16.79838)], 'a'), 'bx4': ('zone', [(-3.07738, 16.7963), (-3.07067, 16.7963), (-3.07067, 16.78988), (-3.07738, 16.78988)], 'a'), 'bx5': ('zone', [(-3.06751, 16.7963), (-3.0608, 16.7963), (-3.0608, 16.78988), (-3.06751, 16.78988)], 'a'), 'bx6': ('zone', [(-3.05764, 16.7963), (-3.05093, 16.7963), (-3.05093, 16.78988), (-3.05764, 16.78988)], 'a'), 'bx7': ('zone', [(-3.04777, 16.7963), (-3.04106, 16.7963), (-3.04106, 16.78988), (-3.04777, 16.78988)], 'a'), 'rm1': ('zone', [(-3.02468, 16.81577), (-2.97532, 16.81577), (-2.97532, 16.78364), (-3.02468, 16.78364)], 'n'), 'bx8': ('zone', [(-3.01816, 16.80481), (-3.01145, 16.80481), (-3.01145, 16.79838), (-3.01816, 16.79838)], 'a'), 'bx9': ('zone', [(-3.00829, 16.80481), (-3.00158, 16.80481), (-3.00158, 16.79838), (-3.00829, 16.79838)], 'a'), 'bx10': ('zone', [(-2.99842, 16.80481), (-2.99171, 16.80481), (-2.99171, 16.79838), (-2.99842, 16.79838)], 'a'), 'bx11': ('zone', [(-2.98855, 16.80481), (-2.98184, 16.80481), (-2.98184, 16.79838), (-2.98855, 16.79838)], 'a'), 'bx12': ('zone', [(-3.01816, 16.7963), (-3.01145, 16.7963), (-3.01145, 16.78988), (-3.01816, 16.78988)], 'a'), 'bx13': ('zone', [(-3.00829, 16.7963), (-3.00158, 16.7963), (-3.00158, 16.78988), (-3.00829, 16.78988)], 'a'), 'bx14': ('zone', [(-2.99842, 16.7963), (-2.99171, 16.7963), (-2.99171, 16.78988), (-2.99842, 16.78988)], 'a'), 'bx15': ('zone', [(-2.98855, 16.7963), (-2.98184, 16.7963), (-2.98184, 16.78988), (-2.98855, 16.78988)], 'a'), 'rm2': ('zone', [(-2.96545, 16.81577), (-2.9161, 16.81577), (-2.9161, 16.78364), (-2.96545, 16.78364)], 'n'), 'bx16': ('zone', [(-2.95894, 16.80481), (-2.95223, 16.80481), (-2.95223, 16.79838), (-2.95894, 16.79838)], 'a'), 'bx17': ('zone', [(-2.94907, 16.80481), (-2.94236, 16.80481), (-2.94236, 16.79838), (-2.94907, 16.79838)], 'a'), 'bx18': ('zone', [(-2.9392, 16.80481), (-2.93249, 16.80481), (-2.93249, 16.79838), (-2.9392, 16.79838)], 'a'), 'bx19': ('zone', [(-2.92933, 16.80481), (-2.92262, 16.80481), (-2.92262, 16.79838), (-2.92933, 16.79838)], 'a'), 'bx20': ('zone', [(-2.95894, 16.7963), (-2.95223, 16.7963), (-2.95223, 16.78988), (-2.95894, 16.78988)], 'a'), 'bx21': ('zone', [(-2.94907, 16.7963), (-2.94236, 16.7963), (-2.94236, 16.78988), (-2.94907, 16.78988)], 'a'), 'bx22': ('zone', [(-2.9392, 16.7963), (-2.93249, 16.7963), (-2.93249, 16.78988), (-2.9392, 16.78988)], 'a'), 'bx23': ('zone', [(-2.92933, 16.7963), (-2.92262, 16.7963), (-2.92262, 16.78988), (-2.92933, 16.78988)], 'a'), 'rm3': ('zone', [(-3.0839, 16.77419), (-3.03455, 16.77419), (-3.03455, 16.74206), (-3.0839, 16.74206)], 'n'), 'bx24': ('zone', [(-3.07738, 16.76323), (-3.07067, 16.76323), (-3.07067, 16.7568), (-3.07738, 16.7568)], 'a'), 'bx25': ('zone', [(-3.06751, 16.76323), (-3.0608, 16.76323), (-3.0608, 16.7568), (-3.06751, 16.7568)], 'a'), 'bx26': ('zone', [(-3.05764, 16.76323), (-3.05093, 16.76323), (-3.05093, 16.7568), (-3.05764, 16.7568)], 'a'), 'bx27': ('zone', [(-3.04777, 16.76323), (-3.04106, 16.76323), (-3.04106, 16.7568), (-3.04777, 16.7568)], 'a'), 'bx28': ('zone', [(-3.07738, 16.75472), (-3.07067, 16.75472), (-3.07067, 16.74829), (-3.07738, 16.74829)], 'a'), 'bx29': ('zone', [(-3.06751, 16.75472), (-3.0608, 16.75472), (-3.0608, 16.74829), (-3.06751, 16.74829)], 'a'), 'bx30': ('zone', [(-3.05764, 16.75472), (-3.05093, 16.75472), (-3.05093, 16.74829), (-3.05764, 16.74829)], 'a'), 'bx31': ('zone', [(-3.04777, 16.75472), (-3.04106, 16.75472), (-3.04106, 16.74829), (-3.04777, 16.74829)], 'a'), 'rm4': ('zone', [(-3.02468, 16.77419), (-2.97532, 16.77419), (-2.97532, 16.74206), (-3.02468, 16.74206)], 'n'), 'bx32': ('zone', [(-3.01816, 16.76323), (-3.01145, 16.76323), (-3.01145, 16.7568), (-3.01816, 16.7568)], 'a'), 'bx33': ('zone', [(-3.00829, 16.76323), (-3.00158, 16.76323), (-3.00158, 16.7568), (-3.00829, 16.7568)], 'a'), 'bx34': ('zone', [(-2.99842, 16.76323), (-2.99171, 16.76323), (-2.99171, 16.7568), (-2.99842, 16.7568)], 'a'), 'bx35': ('zone', [(-2.98855, 16.76323), (-2.98184, 16.76323), (-2.98184, 16.7568), (-2.98855, 16.7568)], 'a'), 'bx36': ('zone', [(-3.01816, 16.75472), (-3.01145, 16.75472), (-3.01145, 16.74829), (-3.01816, 16.74829)], 'a'), 'bx37': ('zone', [(-3.00829, 16.75472), (-3.00158, 16.75472), (-3.00158, 16.74829), (-3.00829, 16.74829)], 'a'), 'bx38': ('zone', [(-2.99842, 16.75472), (-2.99171, 16.75472), (-2.99171, 16.74829), (-2.99842, 16.74829)], 'a'), 'bx39': ('zone', [(-2.98855, 16.75472), (-2.98184, 16.75472), (-2.98184, 16.74829), (-2.98855, 16.74829)], 'a'), 'rm5': ('zone', [(-2.96545, 16.77419), (-2.9161, 16.77419), (-2.9161, 16.74206), (-2.96545, 16.74206)], 'n'), 'bx40': ('zone', [(-2.95894, 16.76323), (-2.95223, 16.76323), (-2.95223, 16.7568), (-2.95894, 16.7568)], 'a'), 'bx41': ('zone', [(-2.94907, 16.76323), (-2.94236, 16.76323), (-2.94236, 16.7568), (-2.94907, 16.7568)], 'a'), 'bx42': ('zone', [(-2.9392, 16.76323), (-2.93249, 16.76323), (-2.93249, 16.7568), (-2.9392, 16.7568)], 'a'), 'bx43': ('zone', [(-2.92933, 16.76323), (-2.92262, 16.76323), (-2.92262, 16.7568), (-2.92933, 16.7568)], 'a'), 'bx44': ('zone', [(-2.95894, 16.75472), (-2.95223, 16.75472), (-2.95223, 16.74829), (-2.95894, 16.74829)], 'a'), 'bx45': ('zone', [(-2.94907, 16.75472), (-2.94236, 16.75472), (-2.94236, 16.74829), (-2.94907, 16.74829)], 'a'), 'bx46': ('zone', [(-2.9392, 16.75472), (-2.93249, 16.75472), (-2.93249, 16.74829), (-2.9392, 16.74829)], 'a'), 'bx47': ('zone', [(-2.92933, 16.75472), (-2.92262, 16.75472), (-2.92262, 16.74829), (-2.92933, 16.74829)], 'a'), 'lx0': ('label', -2.94078, 16.81104, 'العربية والشعر', 'plain'), 'lx1': ('label', -3.0, 16.81104, 'الفقه', 'plain'), 'lx2': ('label', -3.05922, 16.81104, 'الطب', 'plain')}, 'acts': [(0.0, 'show', 'rm0'), (0.038, 'show', 'bx0'), (0.046, 'show', 'bx1'), (0.054, 'show', 'bx2'), (0.062, 'show', 'bx3'), (0.07, 'show', 'bx4'), (0.078, 'show', 'bx5'), (0.086, 'show', 'bx6'), (0.094, 'show', 'bx7'), (0.0, 'show', 'rm1'), (0.102, 'show', 'bx8'), (0.11, 'show', 'bx9'), (0.118, 'show', 'bx10'), (0.126, 'show', 'bx11'), (0.134, 'show', 'bx12'), (0.142, 'show', 'bx13'), (0.15, 'show', 'bx14'), (0.158, 'show', 'bx15'), (0.0, 'show', 'rm2'), (0.166, 'show', 'bx16'), (0.174, 'show', 'bx17'), (0.182, 'show', 'bx18'), (0.19, 'show', 'bx19'), (0.198, 'show', 'bx20'), (0.206, 'show', 'bx21'), (0.214, 'show', 'bx22'), (0.222, 'show', 'bx23'), (0.0, 'show', 'rm3'), (0.23, 'show', 'bx24'), (0.238, 'show', 'bx25'), (0.246, 'show', 'bx26'), (0.254, 'show', 'bx27'), (0.262, 'show', 'bx28'), (0.27, 'show', 'bx29'), (0.278, 'show', 'bx30'), (0.286, 'show', 'bx31'), (0.0, 'show', 'rm4'), (0.294, 'show', 'bx32'), (0.302, 'show', 'bx33'), (0.31, 'show', 'bx34'), (0.318, 'show', 'bx35'), (0.326, 'show', 'bx36'), (0.334, 'show', 'bx37'), (0.342, 'show', 'bx38'), (0.35, 'show', 'bx39'), (0.0, 'show', 'rm5'), (0.358, 'show', 'bx40'), (0.366, 'show', 'bx41'), (0.374, 'show', 'bx42'), (0.382, 'show', 'bx43'), (0.39, 'show', 'bx44'), (0.398, 'show', 'bx45'), (0.406, 'show', 'bx46'), (0.414, 'show', 'bx47'), ('@بيتٌ', 'show', 'lx0'), ('@وبيتٌ', 'show', 'lx1'), ('@ولكل', 'show', 'lx2')]},
    "kabs": {'center': (-3.0, 16.77), 'zoom': 13, 'vcenter': (-3.0, 16.77), 'vzoom': 12.564, 'title': 'الجند يحاصرون الدار', 'year': 'همذان', 'legend': [('a', 'دار ابن سينا'), ('b', 'الجند')], 'els': {'dr': ('walls', [(-3.02172, 16.79782), (-2.97828, 16.79782), (-2.97828, 16.76191), (-3.02172, 16.76191)], 'a'), 'ld': ('label', -3.0, 16.77986, 'دار الوزير', 'plain'), 'so0': ('unit', -2.91966, 16.76252, 'b', 'ci', 6), 'so1': ('unit', -2.96654, 16.74047, 'b', 'ci', 6), 'so2': ('unit', -3.03302, 16.74038, 'b', 'ci', 6), 'so3': ('unit', -3.08016, 16.76232, 'b', 'ci', 6), 'so4': ('unit', -3.08034, 16.79342, 'b', 'ci', 6), 'so5': ('unit', -3.03346, 16.81547, 'b', 'ci', 6), 'so6': ('unit', -2.96698, 16.81555, 'b', 'ci', 6), 'so7': ('unit', -2.91984, 16.79362, 'b', 'ci', 6)}, 'acts': [(0.0, 'show', 'dr'), (0.0, 'show', 'ld'), (0.0, 'show', 'so0'), (0.1, 'move', 'so0', -2.96257, 16.76719), (0.0, 'show', 'so1'), (0.12, 'move', 'so1', -2.98441, 16.75181), (0.0, 'show', 'so2'), (0.14, 'move', 'so2', -3.01539, 16.75175), (0.0, 'show', 'so3'), (0.16, 'move', 'so3', -3.03735, 16.76705), (0.0, 'show', 'so4'), (0.18, 'move', 'so4', -3.03743, 16.78875), (0.0, 'show', 'so5'), (0.2, 'move', 'so5', -3.01559, 16.80413), (0.0, 'show', 'so6'), (0.22, 'move', 'so6', -2.98461, 16.80419), (0.0, 'show', 'so7'), (0.24, 'move', 'so7', -2.96265, 16.78889)]},
    "shurut": {'center': (-3.0, 16.77), 'zoom': 13, 'vcenter': (-3.0, 16.77), 'vzoom': 12.564, 'title': 'سبعة شروط للتجربة', 'year': 'القانون · الكتاب الثاني', 'legend': [('n', 'شروط ابن سينا')], 'els': {'cn0': ('zone', [(-2.92656, 16.78893), (-2.90761, 16.78893), (-2.90761, 16.77079), (-2.92656, 16.77079)], 'n'), 'nm0': ('label', -2.91709, 16.79593, '١', 'plain'), 'cn1': ('zone', [(-2.9542, 16.78893), (-2.93525, 16.78893), (-2.93525, 16.77079), (-2.9542, 16.77079)], 'n'), 'nm1': ('label', -2.94473, 16.79593, '٢', 'plain'), 'cn2': ('zone', [(-2.98184, 16.78893), (-2.96289, 16.78893), (-2.96289, 16.77079), (-2.98184, 16.77079)], 'n'), 'nm2': ('label', -2.97236, 16.79593, '٣', 'plain'), 'cn3': ('zone', [(-3.00948, 16.78893), (-2.99052, 16.78893), (-2.99052, 16.77079), (-3.00948, 16.77079)], 'n'), 'nm3': ('label', -3.0, 16.79593, '٤', 'plain'), 'cn4': ('zone', [(-3.03711, 16.78893), (-3.01816, 16.78893), (-3.01816, 16.77079), (-3.03711, 16.77079)], 'n'), 'nm4': ('label', -3.02764, 16.79593, '٥', 'plain'), 'cn5': ('zone', [(-3.06475, 16.78893), (-3.0458, 16.78893), (-3.0458, 16.77079), (-3.06475, 16.77079)], 'n'), 'nm5': ('label', -3.05527, 16.79593, '٦', 'plain'), 'cn6': ('zone', [(-3.09239, 16.78893), (-3.07344, 16.78893), (-3.07344, 16.77079), (-3.09239, 16.77079)], 'n'), 'nm6': ('label', -3.08291, 16.79593, '٧', 'plain'), 'lc0': ('label', -2.94473, 16.75151, 'علّةٌ واحدة', 'plain'), 'lc1': ('label', -3.0, 16.76191, 'التدرّج', 'plain'), 'lc2': ('label', -3.02764, 16.75151, 'زمن الأثر', 'plain'), 'lc3': ('label', -3.08291, 16.76191, 'بدن الإنسان', 'plain')}, 'acts': [(0.02, 'show', 'cn0'), (0.02, 'show', 'nm0'), (0.05, 'show', 'cn1'), (0.05, 'show', 'nm1'), (0.08, 'show', 'cn2'), (0.08, 'show', 'nm2'), (0.11, 'show', 'cn3'), (0.11, 'show', 'nm3'), (0.14, 'show', 'cn4'), (0.14, 'show', 'nm4'), (0.17, 'show', 'cn5'), (0.17, 'show', 'nm5'), (0.2, 'show', 'cn6'), (0.2, 'show', 'nm6'), ('@مفردة', 'show', 'lc0'), ('@مفردة', 'side', 'cn1', 'a'), ('@يُتدرّج', 'show', 'lc1'), ('@يُتدرّج', 'side', 'cn3', 'a'), ('@الزمان', 'show', 'lc2'), ('@الزمان', 'side', 'cn4', 'a'), ('@والسابع', 'show', 'lc3'), ('@والسابع', 'side', 'cn6', 'a')]},
    "nabd": {'center': (-3.0, 16.77), 'zoom': 13, 'vcenter': (-3.0, 16.77), 'vzoom': 12.564, 'title': 'الإصبع على النبض', 'year': 'القانون · الكتاب الثالث', 'legend': [('n', 'نبضٌ هادئ'), ('b', 'نبضٌ مضطرب')], 'els': {'pl0': ('zone', [(-3.08883, 16.77164), (-3.07958, 16.77175), (-3.07697, 16.77931), (-3.07316, 16.76732), (-3.06926, 16.77168), (-3.05922, 16.77164), (-3.05922, 16.77296), (-3.06972, 16.77292), (-3.07213, 16.76821), (-3.07622, 16.78042), (-3.08033, 16.77286), (-3.08883, 16.77296)], 'n'), 'ln0': ('label', -3.07462, 16.78931, 'اسم', 'plain'), 'pl1': ('zone', [(-3.05922, 16.77164), (-3.04997, 16.77175), (-3.04736, 16.77931), (-3.04355, 16.76732), (-3.03965, 16.77168), (-3.02961, 16.77164), (-3.02961, 16.77296), (-3.04011, 16.77292), (-3.04252, 16.76821), (-3.04661, 16.78042), (-3.05071, 16.77286), (-3.05922, 16.77296)], 'n'), 'ln1': ('label', -3.04501, 16.78931, 'اسم', 'plain'), 'pl2': ('zone', [(-3.02961, 16.77164), (-3.02035, 16.77175), (-3.01775, 16.77931), (-3.01394, 16.76732), (-3.01004, 16.77168), (-3.0, 16.77164), (-3.0, 16.77296), (-3.0105, 16.77292), (-3.01291, 16.76821), (-3.017, 16.78042), (-3.0211, 16.77286), (-3.02961, 16.77296)], 'n'), 'ln2': ('label', -3.0154, 16.78931, 'اسم', 'plain'), 'pl3': ('zone', [(-3.0, 16.77164), (-2.99074, 16.77175), (-2.98814, 16.77931), (-2.98433, 16.76732), (-2.98042, 16.77168), (-2.97039, 16.77164), (-2.97039, 16.77296), (-2.98088, 16.77292), (-2.9833, 16.76821), (-2.98738, 16.78042), (-2.99149, 16.77286), (-3.0, 16.77296)], 'n'), 'ln3': ('label', -2.98579, 16.78931, 'اسم', 'plain'), 'pl4': ('zone', [(-2.97039, 16.77164), (-2.96087, 16.77205), (-2.95879, 16.8004), (-2.95487, 16.75513), (-2.95049, 16.7719), (-2.94078, 16.77164), (-2.94078, 16.77296), (-2.95159, 16.7727), (-2.95353, 16.75544), (-2.95751, 16.8009), (-2.96214, 16.77255), (-2.97039, 16.77296)], 'b'), 'ln4': ('label', -2.95617, 16.81104, 'هذا الاسم', 'plain'), 'pl5': ('zone', [(-2.94078, 16.77164), (-2.93152, 16.77175), (-2.92891, 16.77931), (-2.9251, 16.76732), (-2.9212, 16.77168), (-2.91117, 16.77164), (-2.91117, 16.77296), (-2.92166, 16.77292), (-2.92408, 16.76821), (-2.92816, 16.78042), (-2.93227, 16.77286), (-2.94078, 16.77296)], 'n')}, 'acts': [(0.06, 'show', 'pl0'), (0.04, 'show', 'ln0'), (0.16, 'show', 'pl1'), (0.14, 'show', 'ln1'), (0.26, 'show', 'pl2'), (0.24, 'show', 'ln2'), (0.36, 'show', 'pl3'), (0.34, 'show', 'ln3'), ('@اضطرب', 'show', 'pl4'), ('@اضطرب', 'show', 'ln4'), ('@اضطرب+1.2', 'show', 'pl5')]},
    "awraq": {'center': (-3.0, 16.77), 'zoom': 13, 'vcenter': (-3.0, 16.77), 'vzoom': 12.564, 'title': 'من حفظه، بلا كتاب', 'year': 'كل يوم', 'legend': [('a', 'خمسون ورقة')], 'els': {'lf0': ('zone', [(-3.08508, 16.82219), (-3.07482, 16.82219), (-3.07482, 16.80934), (-3.08508, 16.80934)], 'a'), 'lf1': ('zone', [(-3.06732, 16.82219), (-3.05705, 16.82219), (-3.05705, 16.80934), (-3.06732, 16.80934)], 'a'), 'lf2': ('zone', [(-3.04955, 16.82219), (-3.03928, 16.82219), (-3.03928, 16.80934), (-3.04955, 16.80934)], 'a'), 'lf3': ('zone', [(-3.03178, 16.82219), (-3.02152, 16.82219), (-3.02152, 16.80934), (-3.03178, 16.80934)], 'a'), 'lf4': ('zone', [(-3.01402, 16.82219), (-3.00375, 16.82219), (-3.00375, 16.80934), (-3.01402, 16.80934)], 'a'), 'lf5': ('zone', [(-2.99625, 16.82219), (-2.98598, 16.82219), (-2.98598, 16.80934), (-2.99625, 16.80934)], 'a'), 'lf6': ('zone', [(-2.97848, 16.82219), (-2.96822, 16.82219), (-2.96822, 16.80934), (-2.97848, 16.80934)], 'a'), 'lf7': ('zone', [(-2.96072, 16.82219), (-2.95045, 16.82219), (-2.95045, 16.80934), (-2.96072, 16.80934)], 'a'), 'lf8': ('zone', [(-2.94295, 16.82219), (-2.93268, 16.82219), (-2.93268, 16.80934), (-2.94295, 16.80934)], 'a'), 'lf9': ('zone', [(-2.92518, 16.82219), (-2.91492, 16.82219), (-2.91492, 16.80934), (-2.92518, 16.80934)], 'a'), 'lf10': ('zone', [(-3.08508, 16.80481), (-3.07482, 16.80481), (-3.07482, 16.79196), (-3.08508, 16.79196)], 'a'), 'lf11': ('zone', [(-3.06732, 16.80481), (-3.05705, 16.80481), (-3.05705, 16.79196), (-3.06732, 16.79196)], 'a'), 'lf12': ('zone', [(-3.04955, 16.80481), (-3.03928, 16.80481), (-3.03928, 16.79196), (-3.04955, 16.79196)], 'a'), 'lf13': ('zone', [(-3.03178, 16.80481), (-3.02152, 16.80481), (-3.02152, 16.79196), (-3.03178, 16.79196)], 'a'), 'lf14': ('zone', [(-3.01402, 16.80481), (-3.00375, 16.80481), (-3.00375, 16.79196), (-3.01402, 16.79196)], 'a'), 'lf15': ('zone', [(-2.99625, 16.80481), (-2.98598, 16.80481), (-2.98598, 16.79196), (-2.99625, 16.79196)], 'a'), 'lf16': ('zone', [(-2.97848, 16.80481), (-2.96822, 16.80481), (-2.96822, 16.79196), (-2.97848, 16.79196)], 'a'), 'lf17': ('zone', [(-2.96072, 16.80481), (-2.95045, 16.80481), (-2.95045, 16.79196), (-2.96072, 16.79196)], 'a'), 'lf18': ('zone', [(-2.94295, 16.80481), (-2.93268, 16.80481), (-2.93268, 16.79196), (-2.94295, 16.79196)], 'a'), 'lf19': ('zone', [(-2.92518, 16.80481), (-2.91492, 16.80481), (-2.91492, 16.79196), (-2.92518, 16.79196)], 'a'), 'lf20': ('zone', [(-3.08508, 16.78742), (-3.07482, 16.78742), (-3.07482, 16.77457), (-3.08508, 16.77457)], 'a'), 'lf21': ('zone', [(-3.06732, 16.78742), (-3.05705, 16.78742), (-3.05705, 16.77457), (-3.06732, 16.77457)], 'a'), 'lf22': ('zone', [(-3.04955, 16.78742), (-3.03928, 16.78742), (-3.03928, 16.77457), (-3.04955, 16.77457)], 'a'), 'lf23': ('zone', [(-3.03178, 16.78742), (-3.02152, 16.78742), (-3.02152, 16.77457), (-3.03178, 16.77457)], 'a'), 'lf24': ('zone', [(-3.01402, 16.78742), (-3.00375, 16.78742), (-3.00375, 16.77457), (-3.01402, 16.77457)], 'a'), 'lf25': ('zone', [(-2.99625, 16.78742), (-2.98598, 16.78742), (-2.98598, 16.77457), (-2.99625, 16.77457)], 'a'), 'lf26': ('zone', [(-2.97848, 16.78742), (-2.96822, 16.78742), (-2.96822, 16.77457), (-2.97848, 16.77457)], 'a'), 'lf27': ('zone', [(-2.96072, 16.78742), (-2.95045, 16.78742), (-2.95045, 16.77457), (-2.96072, 16.77457)], 'a'), 'lf28': ('zone', [(-2.94295, 16.78742), (-2.93268, 16.78742), (-2.93268, 16.77457), (-2.94295, 16.77457)], 'a'), 'lf29': ('zone', [(-2.92518, 16.78742), (-2.91492, 16.78742), (-2.91492, 16.77457), (-2.92518, 16.77457)], 'a'), 'lf30': ('zone', [(-3.08508, 16.77003), (-3.07482, 16.77003), (-3.07482, 16.75718), (-3.08508, 16.75718)], 'a'), 'lf31': ('zone', [(-3.06732, 16.77003), (-3.05705, 16.77003), (-3.05705, 16.75718), (-3.06732, 16.75718)], 'a'), 'lf32': ('zone', [(-3.04955, 16.77003), (-3.03928, 16.77003), (-3.03928, 16.75718), (-3.04955, 16.75718)], 'a'), 'lf33': ('zone', [(-3.03178, 16.77003), (-3.02152, 16.77003), (-3.02152, 16.75718), (-3.03178, 16.75718)], 'a'), 'lf34': ('zone', [(-3.01402, 16.77003), (-3.00375, 16.77003), (-3.00375, 16.75718), (-3.01402, 16.75718)], 'a'), 'lf35': ('zone', [(-2.99625, 16.77003), (-2.98598, 16.77003), (-2.98598, 16.75718), (-2.99625, 16.75718)], 'a'), 'lf36': ('zone', [(-2.97848, 16.77003), (-2.96822, 16.77003), (-2.96822, 16.75718), (-2.97848, 16.75718)], 'a'), 'lf37': ('zone', [(-2.96072, 16.77003), (-2.95045, 16.77003), (-2.95045, 16.75718), (-2.96072, 16.75718)], 'a'), 'lf38': ('zone', [(-2.94295, 16.77003), (-2.93268, 16.77003), (-2.93268, 16.75718), (-2.94295, 16.75718)], 'a'), 'lf39': ('zone', [(-2.92518, 16.77003), (-2.91492, 16.77003), (-2.91492, 16.75718), (-2.92518, 16.75718)], 'a'), 'lf40': ('zone', [(-3.08508, 16.75264), (-3.07482, 16.75264), (-3.07482, 16.73979), (-3.08508, 16.73979)], 'a'), 'lf41': ('zone', [(-3.06732, 16.75264), (-3.05705, 16.75264), (-3.05705, 16.73979), (-3.06732, 16.73979)], 'a'), 'lf42': ('zone', [(-3.04955, 16.75264), (-3.03928, 16.75264), (-3.03928, 16.73979), (-3.04955, 16.73979)], 'a'), 'lf43': ('zone', [(-3.03178, 16.75264), (-3.02152, 16.75264), (-3.02152, 16.73979), (-3.03178, 16.73979)], 'a'), 'lf44': ('zone', [(-3.01402, 16.75264), (-3.00375, 16.75264), (-3.00375, 16.73979), (-3.01402, 16.73979)], 'a'), 'lf45': ('zone', [(-2.99625, 16.75264), (-2.98598, 16.75264), (-2.98598, 16.73979), (-2.99625, 16.73979)], 'a'), 'lf46': ('zone', [(-2.97848, 16.75264), (-2.96822, 16.75264), (-2.96822, 16.73979), (-2.97848, 16.73979)], 'a'), 'lf47': ('zone', [(-2.96072, 16.75264), (-2.95045, 16.75264), (-2.95045, 16.73979), (-2.96072, 16.73979)], 'a'), 'lf48': ('zone', [(-2.94295, 16.75264), (-2.93268, 16.75264), (-2.93268, 16.73979), (-2.94295, 16.73979)], 'a'), 'lf49': ('zone', [(-2.92518, 16.75264), (-2.91492, 16.75264), (-2.91492, 16.73979), (-2.92518, 16.73979)], 'a')}, 'acts': [(0.05, 'show', 'lf0'), (0.062, 'show', 'lf1'), (0.074, 'show', 'lf2'), (0.086, 'show', 'lf3'), (0.098, 'show', 'lf4'), (0.11, 'show', 'lf5'), (0.122, 'show', 'lf6'), (0.134, 'show', 'lf7'), (0.146, 'show', 'lf8'), (0.158, 'show', 'lf9'), (0.17, 'show', 'lf10'), (0.182, 'show', 'lf11'), (0.194, 'show', 'lf12'), (0.206, 'show', 'lf13'), (0.218, 'show', 'lf14'), (0.23, 'show', 'lf15'), (0.242, 'show', 'lf16'), (0.254, 'show', 'lf17'), (0.266, 'show', 'lf18'), (0.278, 'show', 'lf19'), (0.29, 'show', 'lf20'), (0.302, 'show', 'lf21'), (0.314, 'show', 'lf22'), (0.326, 'show', 'lf23'), (0.338, 'show', 'lf24'), (0.35, 'show', 'lf25'), (0.362, 'show', 'lf26'), (0.374, 'show', 'lf27'), (0.386, 'show', 'lf28'), (0.398, 'show', 'lf29'), (0.41, 'show', 'lf30'), (0.422, 'show', 'lf31'), (0.434, 'show', 'lf32'), (0.446, 'show', 'lf33'), (0.458, 'show', 'lf34'), (0.47, 'show', 'lf35'), (0.482, 'show', 'lf36'), (0.494, 'show', 'lf37'), (0.506, 'show', 'lf38'), (0.518, 'show', 'lf39'), (0.53, 'show', 'lf40'), (0.542, 'show', 'lf41'), (0.554, 'show', 'lf42'), (0.566, 'show', 'lf43'), (0.578, 'show', 'lf44'), (0.59, 'show', 'lf45'), (0.602, 'show', 'lf46'), (0.614, 'show', 'lf47'), (0.626, 'show', 'lf48'), (0.638, 'show', 'lf49')]},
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
    <div id="cr" data-layout-ignore>{"" if name in ('khizana', 'kabs', 'shurut', 'nabd', 'awraq') else "Imagery: Esri, Maxar, Earthstar Geographics"}</div>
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
