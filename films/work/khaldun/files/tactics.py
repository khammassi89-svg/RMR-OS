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
    "asabiyya": {'center': (-3.0, 16.77), 'zoom': 13, 'vcenter': (-3.0, 16.77), 'vzoom': 12.564, 'title': 'العصبيّة', 'year': 'ما يقيم الدولة عند ابن خلدون', 'legend': [('b', 'الناس'), ('a', 'ما يشدّ بعضهم إلى بعض')], 'els': {'lk0': ('zone', [(-2.95977, 16.77295), (-2.96608, 16.76353), (-2.9724, 16.75411), (-2.97091, 16.75319), (-2.96459, 16.76261), (-2.95827, 16.77203)], 'a'), 'lm0': ('zone', [(-2.95899, 16.77287), (-3.0009, 16.77594), (-3.04282, 16.77901), (-3.04288, 16.77826), (-3.00096, 16.77519), (-2.95905, 16.77211)], 'n'), 'lk1': ('zone', [(-2.97161, 16.7545), (-2.98847, 16.75523), (-3.00533, 16.75596), (-3.00541, 16.75426), (-2.98855, 16.75353), (-2.97169, 16.7528)], 'a'), 'lm1': ('zone', [(-2.97143, 16.75396), (-3.00644, 16.77649), (-3.04146, 16.79902), (-3.0419, 16.7984), (-3.00688, 16.77587), (-2.97187, 16.75334)], 'n'), 'lk2': ('zone', [(-3.00527, 16.75595), (-3.02177, 16.75773), (-3.03828, 16.75951), (-3.03848, 16.75782), (-3.02197, 16.75604), (-3.00547, 16.75426)], 'a'), 'lm2': ('zone', [(-3.00497, 16.75514), (-3.00705, 16.77968), (-3.00912, 16.80422), (-3.00991, 16.80416), (-3.00783, 16.77962), (-3.00576, 16.75508)], 'n'), 'lk3': ('zone', [(-3.03751, 16.75884), (-3.03974, 16.76883), (-3.04198, 16.77882), (-3.04371, 16.77846), (-3.04148, 16.76847), (-3.03925, 16.75849)], 'a'), 'lm3': ('zone', [(-3.03813, 16.75837), (-3.00699, 16.78284), (-2.97585, 16.80731), (-2.97635, 16.80789), (-3.00749, 16.78343), (-3.03863, 16.75896)], 'n'), 'lk4': ('zone', [(-3.04196, 16.77859), (-3.04137, 16.78863), (-3.04079, 16.79866), (-3.04256, 16.79876), (-3.04315, 16.78872), (-3.04373, 16.77869)], 'a'), 'lm4': ('zone', [(-3.04279, 16.77826), (-3.0016, 16.78371), (-2.9604, 16.78916), (-2.96051, 16.78991), (-3.00171, 16.78446), (-3.0429, 16.77901)], 'n'), 'lk5': ('zone', [(-3.04152, 16.79787), (-3.02544, 16.80061), (-3.00936, 16.80335), (-3.00967, 16.80502), (-3.02575, 16.80229), (-3.04183, 16.79955)], 'a'), 'lm5': ('zone', [(-3.0418, 16.79835), (-3.00047, 16.78524), (-2.95914, 16.77213), (-2.95889, 16.77285), (-3.00022, 16.78596), (-3.04155, 16.79907)], 'n'), 'lk6': ('zone', [(-3.00942, 16.80334), (-2.99271, 16.80505), (-2.976, 16.80675), (-2.97619, 16.80844), (-2.9929, 16.80674), (-3.00961, 16.80503)], 'a'), 'lm6': ('zone', [(-3.00983, 16.80397), (-2.9909, 16.7787), (-2.97197, 16.75343), (-2.97133, 16.75387), (-2.99026, 16.77914), (-3.00919, 16.80441)], 'n'), 'lk7': ('zone', [(-2.97678, 16.80706), (-2.96896, 16.79802), (-2.96114, 16.78899), (-2.95977, 16.79008), (-2.96759, 16.79911), (-2.97541, 16.80814)], 'a'), 'lm7': ('zone', [(-2.97644, 16.80778), (-2.99108, 16.78153), (-3.00572, 16.75529), (-3.00502, 16.75493), (-2.99038, 16.78118), (-2.97575, 16.80742)], 'n'), 'lk8': ('zone', [(-2.96134, 16.78947), (-2.96062, 16.78094), (-2.9599, 16.77242), (-2.95813, 16.77256), (-2.95885, 16.78108), (-2.95957, 16.7896)], 'a'), 'lm8': ('zone', [(-2.96061, 16.78988), (-2.99957, 16.77445), (-3.03853, 16.75902), (-3.03823, 16.75832), (-2.99927, 16.77375), (-2.96031, 16.78918)], 'n'), 'pr0': ('zone', [(-2.9531, 16.77249), (-2.95319, 16.7715), (-2.95345, 16.77055), (-2.95389, 16.76965), (-2.95448, 16.76884), (-2.95521, 16.76814), (-2.95606, 16.76758), (-2.95699, 16.76716), (-2.95799, 16.7669), (-2.95902, 16.76682), (-2.96005, 16.7669), (-2.96104, 16.76716), (-2.96198, 16.76758), (-2.96283, 16.76814), (-2.96356, 16.76884), (-2.96415, 16.76965), (-2.96458, 16.77055), (-2.96485, 16.7715), (-2.96494, 16.77249), (-2.96485, 16.77347), (-2.96458, 16.77443), (-2.96415, 16.77532), (-2.96356, 16.77613), (-2.96283, 16.77683), (-2.96198, 16.7774), (-2.96104, 16.77782), (-2.96005, 16.77807), (-2.95902, 16.77816), (-2.95799, 16.77807), (-2.95699, 16.77782), (-2.95606, 16.7774), (-2.95521, 16.77683), (-2.95448, 16.77613), (-2.95389, 16.77532), (-2.95345, 16.77443), (-2.95319, 16.77347)], 'b'), 'pr1': ('zone', [(-2.96573, 16.75365), (-2.96582, 16.75266), (-2.96609, 16.75171), (-2.96652, 16.75081), (-2.96712, 16.75), (-2.96785, 16.7493), (-2.96869, 16.74874), (-2.96963, 16.74832), (-2.97062, 16.74806), (-2.97165, 16.74798), (-2.97268, 16.74806), (-2.97368, 16.74832), (-2.97461, 16.74874), (-2.97546, 16.7493), (-2.97619, 16.75), (-2.97678, 16.75081), (-2.97722, 16.75171), (-2.97748, 16.75266), (-2.97757, 16.75365), (-2.97748, 16.75463), (-2.97722, 16.75559), (-2.97678, 16.75648), (-2.97619, 16.75729), (-2.97546, 16.75799), (-2.97461, 16.75856), (-2.97368, 16.75898), (-2.97268, 16.75923), (-2.97165, 16.75932), (-2.97062, 16.75923), (-2.96963, 16.75898), (-2.96869, 16.75856), (-2.96785, 16.75799), (-2.96712, 16.75729), (-2.96652, 16.75648), (-2.96609, 16.75559), (-2.96582, 16.75463)], 'b'), 'pr2': ('zone', [(-2.99945, 16.75511), (-2.99954, 16.75412), (-2.9998, 16.75317), (-3.00024, 16.75227), (-3.00083, 16.75146), (-3.00156, 16.75076), (-3.00241, 16.7502), (-3.00334, 16.74978), (-3.00434, 16.74952), (-3.00537, 16.74944), (-3.0064, 16.74952), (-3.00739, 16.74978), (-3.00833, 16.7502), (-3.00917, 16.75076), (-3.0099, 16.75146), (-3.0105, 16.75227), (-3.01093, 16.75317), (-3.0112, 16.75412), (-3.01129, 16.75511), (-3.0112, 16.75609), (-3.01093, 16.75705), (-3.0105, 16.75794), (-3.0099, 16.75875), (-3.00917, 16.75945), (-3.00833, 16.76002), (-3.00739, 16.76044), (-3.0064, 16.76069), (-3.00537, 16.76078), (-3.00434, 16.76069), (-3.00334, 16.76044), (-3.00241, 16.76002), (-3.00156, 16.75945), (-3.00083, 16.75875), (-3.00024, 16.75794), (-2.9998, 16.75705), (-2.99954, 16.75609)], 'b'), 'pr3': ('zone', [(-3.03245, 16.75867), (-3.03254, 16.75768), (-3.03281, 16.75673), (-3.03325, 16.75583), (-3.03384, 16.75502), (-3.03457, 16.75432), (-3.03542, 16.75376), (-3.03635, 16.75334), (-3.03735, 16.75308), (-3.03838, 16.753), (-3.03941, 16.75308), (-3.0404, 16.75334), (-3.04134, 16.75376), (-3.04218, 16.75432), (-3.04291, 16.75502), (-3.04351, 16.75583), (-3.04394, 16.75673), (-3.04421, 16.75768), (-3.0443, 16.75867), (-3.04421, 16.75965), (-3.04394, 16.76061), (-3.04351, 16.7615), (-3.04291, 16.76231), (-3.04218, 16.76301), (-3.04134, 16.76358), (-3.0404, 16.764), (-3.03941, 16.76425), (-3.03838, 16.76434), (-3.03735, 16.76425), (-3.03635, 16.764), (-3.03542, 16.76358), (-3.03457, 16.76301), (-3.03384, 16.76231), (-3.03325, 16.7615), (-3.03281, 16.76061), (-3.03254, 16.75965)], 'b'), 'pr4': ('zone', [(-3.03692, 16.77864), (-3.03701, 16.77765), (-3.03728, 16.7767), (-3.03772, 16.7758), (-3.03831, 16.77499), (-3.03904, 16.77429), (-3.03988, 16.77373), (-3.04082, 16.77331), (-3.04182, 16.77305), (-3.04285, 16.77297), (-3.04387, 16.77305), (-3.04487, 16.77331), (-3.04581, 16.77373), (-3.04665, 16.77429), (-3.04738, 16.77499), (-3.04797, 16.7758), (-3.04841, 16.7767), (-3.04868, 16.77765), (-3.04877, 16.77864), (-3.04868, 16.77962), (-3.04841, 16.78058), (-3.04797, 16.78147), (-3.04738, 16.78228), (-3.04665, 16.78298), (-3.04581, 16.78355), (-3.04487, 16.78397), (-3.04387, 16.78422), (-3.04285, 16.78431), (-3.04182, 16.78422), (-3.04082, 16.78397), (-3.03988, 16.78355), (-3.03904, 16.78298), (-3.03831, 16.78228), (-3.03772, 16.78147), (-3.03728, 16.78058), (-3.03701, 16.77962)], 'b'), 'pr5': ('zone', [(-3.03575, 16.79871), (-3.03584, 16.79773), (-3.03611, 16.79677), (-3.03655, 16.79588), (-3.03714, 16.79507), (-3.03787, 16.79437), (-3.03871, 16.7938), (-3.03965, 16.79338), (-3.04065, 16.79313), (-3.04168, 16.79304), (-3.0427, 16.79313), (-3.0437, 16.79338), (-3.04464, 16.7938), (-3.04548, 16.79437), (-3.04621, 16.79507), (-3.0468, 16.79588), (-3.04724, 16.79677), (-3.04751, 16.79773), (-3.0476, 16.79871), (-3.04751, 16.7997), (-3.04724, 16.80065), (-3.0468, 16.80155), (-3.04621, 16.80235), (-3.04548, 16.80305), (-3.04464, 16.80362), (-3.0437, 16.80404), (-3.0427, 16.80429), (-3.04168, 16.80438), (-3.04065, 16.80429), (-3.03965, 16.80404), (-3.03871, 16.80362), (-3.03787, 16.80305), (-3.03714, 16.80235), (-3.03655, 16.80155), (-3.03611, 16.80065), (-3.03584, 16.7997)], 'b'), 'pr6': ('zone', [(-3.00359, 16.80419), (-3.00368, 16.8032), (-3.00395, 16.80225), (-3.00438, 16.80135), (-3.00498, 16.80054), (-3.00571, 16.79984), (-3.00655, 16.79928), (-3.00749, 16.79886), (-3.00848, 16.7986), (-3.00951, 16.79852), (-3.01054, 16.7986), (-3.01154, 16.79886), (-3.01247, 16.79928), (-3.01332, 16.79984), (-3.01405, 16.80054), (-3.01464, 16.80135), (-3.01508, 16.80225), (-3.01534, 16.8032), (-3.01543, 16.80419), (-3.01534, 16.80517), (-3.01508, 16.80613), (-3.01464, 16.80702), (-3.01405, 16.80783), (-3.01332, 16.80853), (-3.01247, 16.8091), (-3.01154, 16.80951), (-3.01054, 16.80977), (-3.00951, 16.80986), (-3.00848, 16.80977), (-3.00749, 16.80951), (-3.00655, 16.8091), (-3.00571, 16.80853), (-3.00498, 16.80783), (-3.00438, 16.80702), (-3.00395, 16.80613), (-3.00368, 16.80517)], 'b'), 'pr7': ('zone', [(-2.97017, 16.8076), (-2.97026, 16.80661), (-2.97053, 16.80566), (-2.97097, 16.80476), (-2.97156, 16.80396), (-2.97229, 16.80326), (-2.97314, 16.80269), (-2.97407, 16.80227), (-2.97507, 16.80202), (-2.9761, 16.80193), (-2.97713, 16.80202), (-2.97812, 16.80227), (-2.97906, 16.80269), (-2.9799, 16.80326), (-2.98063, 16.80396), (-2.98123, 16.80476), (-2.98166, 16.80566), (-2.98193, 16.80661), (-2.98202, 16.8076), (-2.98193, 16.80858), (-2.98166, 16.80954), (-2.98123, 16.81043), (-2.98063, 16.81124), (-2.9799, 16.81194), (-2.97906, 16.81251), (-2.97812, 16.81293), (-2.97713, 16.81318), (-2.9761, 16.81327), (-2.97507, 16.81318), (-2.97407, 16.81293), (-2.97314, 16.81251), (-2.97229, 16.81194), (-2.97156, 16.81124), (-2.97097, 16.81043), (-2.97053, 16.80954), (-2.97026, 16.80858)], 'b'), 'pr8': ('zone', [(-2.95454, 16.78953), (-2.95463, 16.78855), (-2.95489, 16.78759), (-2.95533, 16.7867), (-2.95592, 16.78589), (-2.95665, 16.78519), (-2.9575, 16.78462), (-2.95843, 16.78421), (-2.95943, 16.78395), (-2.96046, 16.78386), (-2.96149, 16.78395), (-2.96248, 16.78421), (-2.96342, 16.78462), (-2.96426, 16.78519), (-2.96499, 16.78589), (-2.96559, 16.7867), (-2.96602, 16.78759), (-2.96629, 16.78855), (-2.96638, 16.78953), (-2.96629, 16.79052), (-2.96602, 16.79147), (-2.96559, 16.79237), (-2.96499, 16.79318), (-2.96426, 16.79388), (-2.96342, 16.79444), (-2.96248, 16.79486), (-2.96149, 16.79512), (-2.96046, 16.7952), (-2.95943, 16.79512), (-2.95843, 16.79486), (-2.9575, 16.79444), (-2.95665, 16.79388), (-2.95592, 16.79318), (-2.95533, 16.79237), (-2.95489, 16.79147), (-2.95463, 16.79052)], 'b')}, 'acts': [(0.0, 'show', 'pr0'), ('@يشدّ+0.0', 'show', 'lk0'), ('@بعضهم+0.20', 'show', 'lm0'), (0.08, 'show', 'pr1'), ('@يشدّ+0.1', 'show', 'lk1'), ('@بعضهم+0.25', 'show', 'lm1'), (0.16, 'show', 'pr2'), ('@يشدّ+0.2', 'show', 'lk2'), ('@بعضهم+0.30', 'show', 'lm2'), (0.24, 'show', 'pr3'), ('@يشدّ+0.3', 'show', 'lk3'), ('@بعضهم+0.35', 'show', 'lm3'), (0.32, 'show', 'pr4'), ('@يشدّ+0.4', 'show', 'lk4'), ('@بعضهم+0.40', 'show', 'lm4'), (0.4, 'show', 'pr5'), ('@يشدّ+0.5', 'show', 'lk5'), ('@بعضهم+0.45', 'show', 'lm5'), (0.48, 'show', 'pr6'), ('@يشدّ+0.6', 'show', 'lk6'), ('@بعضهم+0.50', 'show', 'lm6'), (0.56, 'show', 'pr7'), ('@يشدّ+0.7', 'show', 'lk7'), ('@بعضهم+0.55', 'show', 'lm7'), (0.64, 'show', 'pr8'), ('@يشدّ+0.8', 'show', 'lk8'), ('@بعضهم+0.60', 'show', 'lm8')]},
    "ajyal": {'center': (-3.0, 16.77), 'zoom': 13, 'vcenter': (-3.0, 16.77), 'vzoom': 12.564, 'title': 'ثلاثة أجيال', 'year': 'عمر الدولة في الغالب', 'legend': [('a', 'جيلٌ عرف التعب'), ('b', 'جيلٌ عرف الراحة'), ('c', 'جيلٌ نسي')], 'els': {'gb0x0': ('zone', [(-2.95953, 16.75642), (-2.92202, 16.75642), (-2.92202, 16.74659), (-2.95953, 16.74659)], 'a'), 'gb0x1': ('zone', [(-2.95953, 16.76814), (-2.92202, 16.76814), (-2.92202, 16.75831), (-2.95953, 16.75831)], 'a'), 'gb0x2': ('zone', [(-2.95953, 16.77986), (-2.92202, 16.77986), (-2.92202, 16.77003), (-2.95953, 16.77003)], 'a'), 'gb0x3': ('zone', [(-2.95953, 16.79158), (-2.92202, 16.79158), (-2.92202, 16.78175), (-2.95953, 16.78175)], 'a'), 'gb0x4': ('zone', [(-2.95953, 16.8033), (-2.92202, 16.8033), (-2.92202, 16.79347), (-2.95953, 16.79347)], 'a'), 'gl0': ('label', -2.94078, 16.7379, 'يبني · ٤٠ سنة', 'plain'), 'gb1x0': ('zone', [(-3.01875, 16.75642), (-2.98125, 16.75642), (-2.98125, 16.74659), (-3.01875, 16.74659)], 'b'), 'gb1x1': ('zone', [(-3.01875, 16.76814), (-2.98125, 16.76814), (-2.98125, 16.75831), (-3.01875, 16.75831)], 'b'), 'gb1x2': ('zone', [(-3.01875, 16.77986), (-2.98125, 16.77986), (-2.98125, 16.77003), (-3.01875, 16.77003)], 'b'), 'gb1x3': ('zone', [(-3.01875, 16.79158), (-2.98125, 16.79158), (-2.98125, 16.78175), (-3.01875, 16.78175)], 'b'), 'gb1x4': ('zone', [(-3.01875, 16.8033), (-2.98125, 16.8033), (-2.98125, 16.79347), (-3.01875, 16.79347)], 'b'), 'gl1': ('label', -3.0, 16.7379, 'يرث · ٤٠ سنة', 'plain'), 'gb2x0': ('zone', [(-3.07798, 16.75642), (-3.04047, 16.75642), (-3.04047, 16.74659), (-3.07798, 16.74659)], 'c'), 'gb2x1': ('zone', [(-3.07798, 16.76814), (-3.04047, 16.76814), (-3.04047, 16.75831), (-3.07798, 16.75831)], 'c'), 'gb2x2': ('zone', [(-3.08933, 16.76361), (-3.06366, 16.76512), (-3.0613, 16.75718), (-3.08696, 16.75567)], 'c'), 'gb2x3': ('zone', [(-3.0687, 16.76209), (-3.04304, 16.76625), (-3.04067, 16.75831), (-3.06633, 16.75415)], 'c'), 'gb2x4': ('zone', [(-3.05676, 16.76058), (-3.03109, 16.76739), (-3.02872, 16.75945), (-3.05439, 16.75264)], 'c'), 'gl2': ('label', -3.05922, 16.7379, 'ينسى · ٤٠ سنة', 'plain')}, 'acts': [('@جيلٌ+0.00', 'show', 'gb0x0'), ('@جيلٌ+0.18', 'show', 'gb0x1'), ('@جيلٌ+0.36', 'show', 'gb0x2'), ('@جيلٌ+0.54', 'show', 'gb0x3'), ('@جيلٌ+0.72', 'show', 'gb0x4'), ('@جيلٌ+0.3', 'show', 'gl0'), ('@وجيلٌ+0.00', 'show', 'gb1x0'), ('@وجيلٌ+0.18', 'show', 'gb1x1'), ('@وجيلٌ+0.36', 'show', 'gb1x2'), ('@وجيلٌ+0.54', 'show', 'gb1x3'), ('@وجيلٌ+0.72', 'show', 'gb1x4'), ('@وجيلٌ+0.3', 'show', 'gl1'), ('@وجيلٌ#1+0.00', 'show', 'gb2x0'), ('@وجيلٌ#1+0.18', 'show', 'gb2x1'), ('@وجيلٌ#1+0.36', 'show', 'gb2x2'), ('@وجيلٌ#1+0.54', 'show', 'gb2x3'), ('@وجيلٌ#1+0.72', 'show', 'gb2x4'), ('@وجيلٌ#1+0.3', 'show', 'gl2')]},
    "karras": {'center': (-3.0, 16.77), 'zoom': 13, 'vcenter': (-3.0, 16.77), 'vzoom': 12.564, 'title': 'اثنتا عشرة كرّاسة', 'year': 'بلاد المغرب مكتوبةً لتيمورلنك', 'legend': [('a', 'كراريس صغيرة في وصف المغرب')], 'els': {'kr0': ('zone', [(-2.94433, 16.80575), (-2.92538, 16.80575), (-2.92538, 16.78232), (-2.94433, 16.78232)], 'a'), 'kr1': ('zone', [(-2.97039, 16.80575), (-2.95144, 16.80575), (-2.95144, 16.78232), (-2.97039, 16.78232)], 'b'), 'kr2': ('zone', [(-2.99645, 16.80575), (-2.9775, 16.80575), (-2.9775, 16.78232), (-2.99645, 16.78232)], 'a'), 'kr3': ('zone', [(-3.0225, 16.80575), (-3.00355, 16.80575), (-3.00355, 16.78232), (-3.0225, 16.78232)], 'b'), 'kr4': ('zone', [(-3.04856, 16.80575), (-3.02961, 16.80575), (-3.02961, 16.78232), (-3.04856, 16.78232)], 'a'), 'kr5': ('zone', [(-3.07462, 16.80575), (-3.05567, 16.80575), (-3.05567, 16.78232), (-3.07462, 16.78232)], 'b'), 'kr6': ('zone', [(-2.94433, 16.77362), (-2.92538, 16.77362), (-2.92538, 16.75019), (-2.94433, 16.75019)], 'a'), 'kr7': ('zone', [(-2.97039, 16.77362), (-2.95144, 16.77362), (-2.95144, 16.75019), (-2.97039, 16.75019)], 'b'), 'kr8': ('zone', [(-2.99645, 16.77362), (-2.9775, 16.77362), (-2.9775, 16.75019), (-2.99645, 16.75019)], 'a'), 'kr9': ('zone', [(-3.0225, 16.77362), (-3.00355, 16.77362), (-3.00355, 16.75019), (-3.0225, 16.75019)], 'b'), 'kr10': ('zone', [(-3.04856, 16.77362), (-3.02961, 16.77362), (-3.02961, 16.75019), (-3.04856, 16.75019)], 'a'), 'kr11': ('zone', [(-3.07462, 16.77362), (-3.05567, 16.77362), (-3.05567, 16.75019), (-3.07462, 16.75019)], 'b')}, 'acts': [('@اثنتي+0.00', 'show', 'kr0'), ('@اثنتي+0.09', 'show', 'kr1'), ('@اثنتي+0.18', 'show', 'kr2'), ('@اثنتي+0.27', 'show', 'kr3'), ('@اثنتي+0.36', 'show', 'kr4'), ('@اثنتي+0.45', 'show', 'kr5'), ('@اثنتي+0.54', 'show', 'kr6'), ('@اثنتي+0.63', 'show', 'kr7'), ('@اثنتي+0.72', 'show', 'kr8'), ('@اثنتي+0.81', 'show', 'kr9'), ('@اثنتي+0.90', 'show', 'kr10'), ('@اثنتي+0.99', 'show', 'kr11')]},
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
    <div id="cr" data-layout-ignore>{"" if name in ('asabiyya', 'ajyal', 'karras') else "Imagery: Esri, Maxar, Earthstar Geographics"}</div>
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
