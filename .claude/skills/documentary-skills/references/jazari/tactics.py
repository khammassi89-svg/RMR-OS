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
    "tarj": {'center': (-3.0, 16.77), 'zoom': 13, 'vcenter': (-3.0, 16.77), 'vzoom': 12.564, 'title': 'الوعاء المثقوب', 'year': 'كيف يقيس الماء الزمن', 'legend': [('a', 'وعاءٌ في قاعه ثقب'), ('b', 'حوض الماء')], 'els': {'tk0': ('zone', [(-2.9615, 16.7912), (-2.9161, 16.7912), (-2.9161, 16.74773), (-2.9615, 16.74773)], 'b'), 'wl0': ('zone', [(-2.96348, 16.79045), (-2.9388, 16.79045), (-2.91413, 16.79045), (-2.91413, 16.79196), (-2.9388, 16.79196), (-2.96348, 16.79196)], 'n'), 'bw0': ('zone', [(-2.95104, 16.79385), (-2.92656, 16.79385), (-2.93012, 16.78553), (-2.93604, 16.78251), (-2.94157, 16.78251), (-2.94749, 16.78553)], 'a'), 'tk1': ('zone', [(-3.0227, 16.7912), (-2.9773, 16.7912), (-2.9773, 16.74773), (-3.0227, 16.74773)], 'b'), 'wl1': ('zone', [(-3.02468, 16.79045), (-3.0, 16.79045), (-2.97532, 16.79045), (-2.97532, 16.79196), (-3.0, 16.79196), (-3.02468, 16.79196)], 'n'), 'bw1': ('zone', [(-3.01224, 16.77778), (-2.98776, 16.77778), (-2.99131, 16.76947), (-2.99724, 16.76644), (-3.00276, 16.76644), (-3.00869, 16.76947)], 'a'), 'dr1': ('zone', [(-2.99822, 16.76191), (-2.99825, 16.76161), (-2.99833, 16.76132), (-2.99846, 16.76105), (-2.99864, 16.76081), (-2.99886, 16.7606), (-2.99911, 16.76043), (-2.99939, 16.76031), (-2.99969, 16.76023), (-3.0, 16.7602), (-3.00031, 16.76023), (-3.00061, 16.76031), (-3.00089, 16.76043), (-3.00114, 16.7606), (-3.00136, 16.76081), (-3.00154, 16.76105), (-3.00167, 16.76132), (-3.00175, 16.76161), (-3.00178, 16.76191), (-3.00175, 16.7622), (-3.00167, 16.76249), (-3.00154, 16.76276), (-3.00136, 16.763), (-3.00114, 16.76321), (-3.00089, 16.76338), (-3.00061, 16.7635), (-3.00031, 16.76358), (-3.0, 16.76361), (-2.99969, 16.76358), (-2.99939, 16.7635), (-2.99911, 16.76338), (-2.99886, 16.76321), (-2.99864, 16.763), (-2.99846, 16.76276), (-2.99833, 16.76249), (-2.99825, 16.7622)], 'n'), 'tk2': ('zone', [(-3.0839, 16.7912), (-3.0385, 16.7912), (-3.0385, 16.74773), (-3.0839, 16.74773)], 'b'), 'wl2': ('zone', [(-3.08587, 16.79045), (-3.0612, 16.79045), (-3.03652, 16.79045), (-3.03652, 16.79196), (-3.0612, 16.79196), (-3.08587, 16.79196)], 'n'), 'bw2': ('zone', [(-3.07344, 16.76361), (-3.04896, 16.76361), (-3.05251, 16.75529), (-3.05843, 16.75226), (-3.06396, 16.75226), (-3.06988, 16.75529)], 'a'), 'dr2': ('zone', [(-3.05942, 16.74773), (-3.05945, 16.74743), (-3.05953, 16.74715), (-3.05966, 16.74688), (-3.05984, 16.74663), (-3.06006, 16.74642), (-3.06031, 16.74625), (-3.06059, 16.74613), (-3.06089, 16.74605), (-3.0612, 16.74603), (-3.06151, 16.74605), (-3.0618, 16.74613), (-3.06209, 16.74625), (-3.06234, 16.74642), (-3.06256, 16.74663), (-3.06274, 16.74688), (-3.06287, 16.74715), (-3.06295, 16.74743), (-3.06297, 16.74773), (-3.06295, 16.74802), (-3.06287, 16.74831), (-3.06274, 16.74858), (-3.06256, 16.74882), (-3.06234, 16.74903), (-3.06209, 16.7492), (-3.0618, 16.74933), (-3.06151, 16.7494), (-3.0612, 16.74943), (-3.06089, 16.7494), (-3.06059, 16.74933), (-3.06031, 16.7492), (-3.06006, 16.74903), (-3.05984, 16.74882), (-3.05966, 16.74858), (-3.05953, 16.74831), (-3.05945, 16.74802)], 'n')}, 'acts': [('@أخذ', 'show', 'tk0'), ('@أخذ', 'show', 'wl0'), ('@أخذ+0.4', 'show', 'bw0'), ('@يدخل', 'show', 'tk1'), ('@يدخل', 'show', 'wl1'), ('@يدخل+0.4', 'show', 'bw1'), ('@يدخل+0.7', 'show', 'dr1'), ('@فيغرق', 'show', 'tk2'), ('@فيغرق', 'show', 'wl2'), ('@فيغرق+0.4', 'show', 'bw2'), ('@فيغرق+0.7', 'show', 'dr2')]},
    "anwaa": {'center': (-3.0, 16.77), 'zoom': 13, 'vcenter': (-3.0, 16.77), 'vzoom': 12.564, 'title': 'خمسون شكلًا', 'year': 'ستّة أنواع في كتاب واحد', 'legend': [('a', 'كل مربّع آلةٌ مرسومة')], 'els': {'an0': ('label', -2.93485, 16.8101, 'ساعات', 'plain'), 'sh0x0': ('zone', [(-2.97256, 16.81407), (-2.96427, 16.81407), (-2.96427, 16.80613), (-2.97256, 16.80613)], 'b'), 'sh0x1': ('zone', [(-2.98401, 16.81407), (-2.97572, 16.81407), (-2.97572, 16.80613), (-2.98401, 16.80613)], 'b'), 'sh0x2': ('zone', [(-2.99546, 16.81407), (-2.98717, 16.81407), (-2.98717, 16.80613), (-2.99546, 16.80613)], 'b'), 'sh0x3': ('zone', [(-3.00691, 16.81407), (-2.99862, 16.81407), (-2.99862, 16.80613), (-3.00691, 16.80613)], 'b'), 'sh0x4': ('zone', [(-3.01836, 16.81407), (-3.01007, 16.81407), (-3.01007, 16.80613), (-3.01836, 16.80613)], 'b'), 'sh0x5': ('zone', [(-3.02981, 16.81407), (-3.02152, 16.81407), (-3.02152, 16.80613), (-3.02981, 16.80613)], 'b'), 'sh0x6': ('zone', [(-3.04126, 16.81407), (-3.03297, 16.81407), (-3.03297, 16.80613), (-3.04126, 16.80613)], 'b'), 'sh0x7': ('zone', [(-3.05271, 16.81407), (-3.04442, 16.81407), (-3.04442, 16.80613), (-3.05271, 16.80613)], 'b'), 'sh0x8': ('zone', [(-3.06416, 16.81407), (-3.05587, 16.81407), (-3.05587, 16.80613), (-3.06416, 16.80613)], 'b'), 'sh0x9': ('zone', [(-3.07561, 16.81407), (-3.06732, 16.81407), (-3.06732, 16.80613), (-3.07561, 16.80613)], 'b'), 'an1': ('label', -2.93485, 16.79763, 'أوانٍ', 'plain'), 'sh1x0': ('zone', [(-2.97256, 16.8016), (-2.96427, 16.8016), (-2.96427, 16.79366), (-2.97256, 16.79366)], 'a'), 'sh1x1': ('zone', [(-2.98401, 16.8016), (-2.97572, 16.8016), (-2.97572, 16.79366), (-2.98401, 16.79366)], 'a'), 'sh1x2': ('zone', [(-2.99546, 16.8016), (-2.98717, 16.8016), (-2.98717, 16.79366), (-2.99546, 16.79366)], 'a'), 'sh1x3': ('zone', [(-3.00691, 16.8016), (-2.99862, 16.8016), (-2.99862, 16.79366), (-3.00691, 16.79366)], 'a'), 'sh1x4': ('zone', [(-3.01836, 16.8016), (-3.01007, 16.8016), (-3.01007, 16.79366), (-3.01836, 16.79366)], 'a'), 'sh1x5': ('zone', [(-3.02981, 16.8016), (-3.02152, 16.8016), (-3.02152, 16.79366), (-3.02981, 16.79366)], 'a'), 'sh1x6': ('zone', [(-3.04126, 16.8016), (-3.03297, 16.8016), (-3.03297, 16.79366), (-3.04126, 16.79366)], 'a'), 'sh1x7': ('zone', [(-3.05271, 16.8016), (-3.04442, 16.8016), (-3.04442, 16.79366), (-3.05271, 16.79366)], 'a'), 'sh1x8': ('zone', [(-3.06416, 16.8016), (-3.05587, 16.8016), (-3.05587, 16.79366), (-3.06416, 16.79366)], 'a'), 'sh1x9': ('zone', [(-3.07561, 16.8016), (-3.06732, 16.8016), (-3.06732, 16.79366), (-3.07561, 16.79366)], 'a'), 'an2': ('label', -2.93485, 16.78515, 'أباريق وطِساس', 'plain'), 'sh2x0': ('zone', [(-2.97256, 16.78912), (-2.96427, 16.78912), (-2.96427, 16.78118), (-2.97256, 16.78118)], 'b'), 'sh2x1': ('zone', [(-2.98401, 16.78912), (-2.97572, 16.78912), (-2.97572, 16.78118), (-2.98401, 16.78118)], 'b'), 'sh2x2': ('zone', [(-2.99546, 16.78912), (-2.98717, 16.78912), (-2.98717, 16.78118), (-2.99546, 16.78118)], 'b'), 'sh2x3': ('zone', [(-3.00691, 16.78912), (-2.99862, 16.78912), (-2.99862, 16.78118), (-3.00691, 16.78118)], 'b'), 'sh2x4': ('zone', [(-3.01836, 16.78912), (-3.01007, 16.78912), (-3.01007, 16.78118), (-3.01836, 16.78118)], 'b'), 'sh2x5': ('zone', [(-3.02981, 16.78912), (-3.02152, 16.78912), (-3.02152, 16.78118), (-3.02981, 16.78118)], 'b'), 'sh2x6': ('zone', [(-3.04126, 16.78912), (-3.03297, 16.78912), (-3.03297, 16.78118), (-3.04126, 16.78118)], 'b'), 'sh2x7': ('zone', [(-3.05271, 16.78912), (-3.04442, 16.78912), (-3.04442, 16.78118), (-3.05271, 16.78118)], 'b'), 'sh2x8': ('zone', [(-3.06416, 16.78912), (-3.05587, 16.78912), (-3.05587, 16.78118), (-3.06416, 16.78118)], 'b'), 'sh2x9': ('zone', [(-3.07561, 16.78912), (-3.06732, 16.78912), (-3.06732, 16.78118), (-3.07561, 16.78118)], 'b'), 'an3': ('label', -2.93485, 16.77268, 'نوافير', 'plain'), 'sh3x0': ('zone', [(-2.97256, 16.77665), (-2.96427, 16.77665), (-2.96427, 16.76871), (-2.97256, 16.76871)], 'a'), 'sh3x1': ('zone', [(-2.98401, 16.77665), (-2.97572, 16.77665), (-2.97572, 16.76871), (-2.98401, 16.76871)], 'a'), 'sh3x2': ('zone', [(-2.99546, 16.77665), (-2.98717, 16.77665), (-2.98717, 16.76871), (-2.99546, 16.76871)], 'a'), 'sh3x3': ('zone', [(-3.00691, 16.77665), (-2.99862, 16.77665), (-2.99862, 16.76871), (-3.00691, 16.76871)], 'a'), 'sh3x4': ('zone', [(-3.01836, 16.77665), (-3.01007, 16.77665), (-3.01007, 16.76871), (-3.01836, 16.76871)], 'a'), 'sh3x5': ('zone', [(-3.02981, 16.77665), (-3.02152, 16.77665), (-3.02152, 16.76871), (-3.02981, 16.76871)], 'a'), 'sh3x6': ('zone', [(-3.04126, 16.77665), (-3.03297, 16.77665), (-3.03297, 16.76871), (-3.04126, 16.76871)], 'a'), 'sh3x7': ('zone', [(-3.05271, 16.77665), (-3.04442, 16.77665), (-3.04442, 16.76871), (-3.05271, 16.76871)], 'a'), 'sh3x8': ('zone', [(-3.06416, 16.77665), (-3.05587, 16.77665), (-3.05587, 16.76871), (-3.06416, 16.76871)], 'a'), 'sh3x9': ('zone', [(-3.07561, 16.77665), (-3.06732, 16.77665), (-3.06732, 16.76871), (-3.07561, 16.76871)], 'a'), 'an4': ('label', -2.93485, 16.7602, 'رفع الماء', 'plain'), 'sh4x0': ('zone', [(-2.97256, 16.76417), (-2.96427, 16.76417), (-2.96427, 16.75623), (-2.97256, 16.75623)], 'b'), 'sh4x1': ('zone', [(-2.98401, 16.76417), (-2.97572, 16.76417), (-2.97572, 16.75623), (-2.98401, 16.75623)], 'b'), 'sh4x2': ('zone', [(-2.99546, 16.76417), (-2.98717, 16.76417), (-2.98717, 16.75623), (-2.99546, 16.75623)], 'b'), 'sh4x3': ('zone', [(-3.00691, 16.76417), (-2.99862, 16.76417), (-2.99862, 16.75623), (-3.00691, 16.75623)], 'b'), 'sh4x4': ('zone', [(-3.01836, 16.76417), (-3.01007, 16.76417), (-3.01007, 16.75623), (-3.01836, 16.75623)], 'b'), 'an5': ('label', -2.93485, 16.74773, 'متفرّقات', 'plain'), 'sh5x0': ('zone', [(-2.97256, 16.7517), (-2.96427, 16.7517), (-2.96427, 16.74376), (-2.97256, 16.74376)], 'a'), 'sh5x1': ('zone', [(-2.98401, 16.7517), (-2.97572, 16.7517), (-2.97572, 16.74376), (-2.98401, 16.74376)], 'a'), 'sh5x2': ('zone', [(-2.99546, 16.7517), (-2.98717, 16.7517), (-2.98717, 16.74376), (-2.99546, 16.74376)], 'a'), 'sh5x3': ('zone', [(-3.00691, 16.7517), (-2.99862, 16.7517), (-2.99862, 16.74376), (-3.00691, 16.74376)], 'a'), 'sh5x4': ('zone', [(-3.01836, 16.7517), (-3.01007, 16.7517), (-3.01007, 16.74376), (-3.01836, 16.74376)], 'a')}, 'acts': [('@خمسين+0.00', 'show', 'an0'), ('@خمسين+0.00', 'show', 'sh0x0'), ('@خمسين+0.05', 'show', 'sh0x1'), ('@خمسين+0.10', 'show', 'sh0x2'), ('@خمسين+0.15', 'show', 'sh0x3'), ('@خمسين+0.20', 'show', 'sh0x4'), ('@خمسين+0.25', 'show', 'sh0x5'), ('@خمسين+0.30', 'show', 'sh0x6'), ('@خمسين+0.35', 'show', 'sh0x7'), ('@خمسين+0.40', 'show', 'sh0x8'), ('@خمسين+0.45', 'show', 'sh0x9'), ('@خمسين+0.35', 'show', 'an1'), ('@خمسين+0.35', 'show', 'sh1x0'), ('@خمسين+0.40', 'show', 'sh1x1'), ('@خمسين+0.45', 'show', 'sh1x2'), ('@خمسين+0.50', 'show', 'sh1x3'), ('@خمسين+0.55', 'show', 'sh1x4'), ('@خمسين+0.60', 'show', 'sh1x5'), ('@خمسين+0.65', 'show', 'sh1x6'), ('@خمسين+0.70', 'show', 'sh1x7'), ('@خمسين+0.75', 'show', 'sh1x8'), ('@خمسين+0.80', 'show', 'sh1x9'), ('@خمسين+0.70', 'show', 'an2'), ('@خمسين+0.70', 'show', 'sh2x0'), ('@خمسين+0.75', 'show', 'sh2x1'), ('@خمسين+0.80', 'show', 'sh2x2'), ('@خمسين+0.85', 'show', 'sh2x3'), ('@خمسين+0.90', 'show', 'sh2x4'), ('@خمسين+0.95', 'show', 'sh2x5'), ('@خمسين+1.00', 'show', 'sh2x6'), ('@خمسين+1.05', 'show', 'sh2x7'), ('@خمسين+1.10', 'show', 'sh2x8'), ('@خمسين+1.15', 'show', 'sh2x9'), ('@خمسين+1.05', 'show', 'an3'), ('@خمسين+1.05', 'show', 'sh3x0'), ('@خمسين+1.10', 'show', 'sh3x1'), ('@خمسين+1.15', 'show', 'sh3x2'), ('@خمسين+1.20', 'show', 'sh3x3'), ('@خمسين+1.25', 'show', 'sh3x4'), ('@خمسين+1.30', 'show', 'sh3x5'), ('@خمسين+1.35', 'show', 'sh3x6'), ('@خمسين+1.40', 'show', 'sh3x7'), ('@خمسين+1.45', 'show', 'sh3x8'), ('@خمسين+1.50', 'show', 'sh3x9'), ('@خمسين+1.40', 'show', 'an4'), ('@خمسين+1.40', 'show', 'sh4x0'), ('@خمسين+1.45', 'show', 'sh4x1'), ('@خمسين+1.50', 'show', 'sh4x2'), ('@خمسين+1.55', 'show', 'sh4x3'), ('@خمسين+1.60', 'show', 'sh4x4'), ('@خمسين+1.75', 'show', 'an5'), ('@خمسين+1.75', 'show', 'sh5x0'), ('@خمسين+1.80', 'show', 'sh5x1'), ('@خمسين+1.85', 'show', 'sh5x2'), ('@خمسين+1.90', 'show', 'sh5x3'), ('@خمسين+1.95', 'show', 'sh5x4')]},
    "madakh": {'center': (-3.0, 16.77), 'zoom': 13, 'vcenter': (-3.0, 16.77), 'vzoom': 12.564, 'title': 'مضخّة الجزري', 'year': 'مكبسان متقابلان', 'legend': [('a', 'المكبسان'), ('c', 'الأسطوانتان')], 'els': {'wh': ('zone', [(-2.98263, 16.79971), (-2.98289, 16.79682), (-2.98368, 16.79402), (-2.98496, 16.79139), (-2.98669, 16.78902), (-2.98883, 16.78697), (-2.99131, 16.7853), (-2.99406, 16.78408), (-2.99698, 16.78333), (-3.0, 16.78307), (-3.00302, 16.78333), (-3.00594, 16.78408), (-3.00869, 16.7853), (-3.01117, 16.78697), (-3.01331, 16.78902), (-3.01504, 16.79139), (-3.01632, 16.79402), (-3.01711, 16.79682), (-3.01737, 16.79971), (-3.01711, 16.80259), (-3.01632, 16.80539), (-3.01504, 16.80802), (-3.01331, 16.8104), (-3.01117, 16.81245), (-3.00869, 16.81411), (-3.00594, 16.81533), (-3.00302, 16.81608), (-3.0, 16.81634), (-2.99698, 16.81608), (-2.99406, 16.81533), (-2.99131, 16.81411), (-2.98883, 16.81245), (-2.98669, 16.8104), (-2.98496, 16.80802), (-2.98368, 16.80539), (-2.98289, 16.80259)], 'b'), 'cr': ('zone', [(-2.99724, 16.79971), (-2.99728, 16.79925), (-2.9974, 16.7988), (-2.99761, 16.79838), (-2.99788, 16.79801), (-2.99822, 16.79768), (-2.99862, 16.79741), (-2.99905, 16.79722), (-2.99952, 16.7971), (-3.0, 16.79706), (-3.00048, 16.7971), (-3.00095, 16.79722), (-3.00138, 16.79741), (-3.00178, 16.79768), (-3.00212, 16.79801), (-3.00239, 16.79838), (-3.0026, 16.7988), (-3.00272, 16.79925), (-3.00276, 16.79971), (-3.00272, 16.80017), (-3.0026, 16.80061), (-3.00239, 16.80103), (-3.00212, 16.80141), (-3.00178, 16.80173), (-3.00138, 16.802), (-3.00095, 16.80219), (-3.00048, 16.80231), (-3.0, 16.80235), (-2.99952, 16.80231), (-2.99905, 16.80219), (-2.99862, 16.802), (-2.99822, 16.80173), (-2.99788, 16.80141), (-2.99761, 16.80103), (-2.9974, 16.80061), (-2.99728, 16.80017)], 'n'), 'rd': ('zone', [(-3.00118, 16.79971), (-3.00118, 16.7827), (-3.00118, 16.76569), (-2.99882, 16.76569), (-2.99882, 16.7827), (-2.99882, 16.79971)], 'n'), 'c1': ('zone', [(-2.97631, 16.7723), (-2.92301, 16.7723), (-2.92301, 16.75718), (-2.97631, 16.75718)], 'c'), 'c2': ('zone', [(-3.07699, 16.7723), (-3.02369, 16.7723), (-3.02369, 16.75718), (-3.07699, 16.75718)], 'c'), 'p1': ('zone', [(-2.96131, 16.77079), (-2.95539, 16.77079), (-2.95539, 16.75869), (-2.96131, 16.75869)], 'a'), 'p2': ('zone', [(-3.0683, 16.77079), (-3.06238, 16.77079), (-3.06238, 16.75869), (-3.0683, 16.75869)], 'a'), 'r1': ('zone', [(-3.0, 16.76361), (-2.98065, 16.76361), (-2.96131, 16.76361), (-2.96131, 16.76587), (-2.98065, 16.76587), (-3.0, 16.76587)], 'a'), 'r2': ('zone', [(-3.06238, 16.76361), (-3.03119, 16.76361), (-3.0, 16.76361), (-3.0, 16.76587), (-3.03119, 16.76587), (-3.06238, 16.76587)], 'a'), 'lw': ('label', -3.0, 16.82182, 'دولاب يديره النهر', 'plain'), 'l1': ('label', -2.94966, 16.74962, 'يسحب', 'plain'), 'l2': ('label', -3.05034, 16.74962, 'يدفع', 'plain')}, 'acts': [('@دولابٌ', 'show', 'wh'), ('@دولابٌ', 'show', 'cr'), ('@دولابٌ', 'show', 'lw'), ('@تتحوّل', 'show', 'rd'), ('@ذهابٍ', 'show', 'r1'), ('@ذهابٍ', 'show', 'r2'), ('@مكبسين', 'show', 'c1'), ('@مكبسين', 'show', 'c2'), ('@مكبسين', 'show', 'p1'), ('@مكبسين', 'show', 'p2'), ('@يسحب', 'show', 'l1'), ('@يدفعه', 'show', 'l2')]},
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
    <div id="cr" data-layout-ignore>{"" if name in ('tarj', 'anwaa', 'madakh') else "Imagery: Esri, Maxar, Earthstar Geographics"}</div>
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
