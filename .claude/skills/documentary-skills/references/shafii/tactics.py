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
    "hadaf": {'center': (-3.0, 16.77), 'zoom': 13, 'vcenter': (-3.0, 16.77), 'vzoom': 12.564, 'title': 'من كلّ عشرة أسهم', 'year': 'تسعةٌ تصيب', 'legend': [('a', 'أصاب'), ('c', 'أخطأ')], 'els': {'t1': ('zone', [(-2.96743, 16.77797), (-2.96792, 16.77256), (-2.96939, 16.7673), (-2.97179, 16.76238), (-2.97505, 16.75792), (-2.97906, 16.75408), (-2.98371, 16.75096), (-2.98886, 16.74866), (-2.99434, 16.74726), (-3.0, 16.74678), (-3.00566, 16.74726), (-3.01114, 16.74866), (-3.01629, 16.75096), (-3.02094, 16.75408), (-3.02495, 16.75792), (-3.02821, 16.76238), (-3.03061, 16.7673), (-3.03208, 16.77256), (-3.03257, 16.77797), (-3.03208, 16.78339), (-3.03061, 16.78864), (-3.02821, 16.79356), (-3.02495, 16.79802), (-3.02094, 16.80186), (-3.01629, 16.80498), (-3.01114, 16.80727), (-3.00566, 16.80868), (-3.0, 16.80915), (-2.99434, 16.80868), (-2.98886, 16.80727), (-2.98371, 16.80498), (-2.97906, 16.80186), (-2.97505, 16.79802), (-2.97179, 16.79356), (-2.96939, 16.78864), (-2.96792, 16.78339)], 'n'), 't2': ('zone', [(-2.97789, 16.77797), (-2.97823, 16.7743), (-2.97922, 16.77073), (-2.98085, 16.76739), (-2.98306, 16.76436), (-2.98579, 16.76175), (-2.98895, 16.75964), (-2.99244, 16.75808), (-2.99616, 16.75712), (-3.0, 16.7568), (-3.00384, 16.75712), (-3.00756, 16.75808), (-3.01105, 16.75964), (-3.01421, 16.76175), (-3.01694, 16.76436), (-3.01915, 16.76739), (-3.02078, 16.77073), (-3.02177, 16.7743), (-3.02211, 16.77797), (-3.02177, 16.78165), (-3.02078, 16.78521), (-3.01915, 16.78856), (-3.01694, 16.79158), (-3.01421, 16.79419), (-3.01105, 16.7963), (-3.00756, 16.79786), (-3.00384, 16.79882), (-3.0, 16.79914), (-2.99616, 16.79882), (-2.99244, 16.79786), (-2.98895, 16.7963), (-2.98579, 16.79419), (-2.98306, 16.79158), (-2.98085, 16.78856), (-2.97922, 16.78521), (-2.97823, 16.78165)], 'b'), 't3': ('zone', [(-2.98895, 16.77797), (-2.98911, 16.77613), (-2.98961, 16.77435), (-2.99043, 16.77268), (-2.99153, 16.77117), (-2.99289, 16.76986), (-2.99447, 16.7688), (-2.99622, 16.76802), (-2.99808, 16.76755), (-3.0, 16.76739), (-3.00192, 16.76755), (-3.00378, 16.76802), (-3.00553, 16.7688), (-3.00711, 16.76986), (-3.00847, 16.77117), (-3.00957, 16.77268), (-3.01039, 16.77435), (-3.01089, 16.77613), (-3.01105, 16.77797), (-3.01089, 16.77981), (-3.01039, 16.78159), (-3.00957, 16.78326), (-3.00847, 16.78477), (-3.00711, 16.78608), (-3.00553, 16.78714), (-3.00378, 16.78792), (-3.00192, 16.78839), (-3.0, 16.78856), (-2.99808, 16.78839), (-2.99622, 16.78792), (-2.99447, 16.78714), (-2.99289, 16.78608), (-2.99153, 16.78477), (-2.99043, 16.78326), (-2.98961, 16.78159), (-2.98911, 16.77981)], 'n'), 'h0': ('zone', [(-3.00138, 16.77722), (-3.00141, 16.77685), (-3.00151, 16.7765), (-3.00167, 16.77618), (-3.00189, 16.77588), (-3.00216, 16.77562), (-3.00247, 16.77541), (-3.00281, 16.77526), (-3.00318, 16.77517), (-3.00355, 16.77514), (-3.00393, 16.77517), (-3.0043, 16.77526), (-3.00464, 16.77541), (-3.00495, 16.77562), (-3.00522, 16.77588), (-3.00543, 16.77618), (-3.00559, 16.7765), (-3.00569, 16.77685), (-3.00572, 16.77722), (-3.00569, 16.77758), (-3.00559, 16.77793), (-3.00543, 16.77825), (-3.00522, 16.77855), (-3.00495, 16.77881), (-3.00464, 16.77902), (-3.0043, 16.77917), (-3.00393, 16.77926), (-3.00355, 16.77929), (-3.00318, 16.77926), (-3.00281, 16.77917), (-3.00247, 16.77902), (-3.00216, 16.77881), (-3.00189, 16.77855), (-3.00167, 16.77825), (-3.00151, 16.77793), (-3.00141, 16.77758)], 'a'), 'h1': ('zone', [(-2.9927, 16.78213), (-2.99273, 16.78177), (-2.99283, 16.78142), (-2.99299, 16.78109), (-2.9932, 16.78079), (-2.99347, 16.78054), (-2.99378, 16.78033), (-2.99412, 16.78018), (-2.99449, 16.78008), (-2.99487, 16.78005), (-2.99524, 16.78008), (-2.99561, 16.78018), (-2.99595, 16.78033), (-2.99626, 16.78054), (-2.99653, 16.78079), (-2.99675, 16.78109), (-2.99691, 16.78142), (-2.99701, 16.78177), (-2.99704, 16.78213), (-2.99701, 16.78249), (-2.99691, 16.78284), (-2.99675, 16.78317), (-2.99653, 16.78347), (-2.99626, 16.78372), (-2.99595, 16.78393), (-2.99561, 16.78408), (-2.99524, 16.78418), (-2.99487, 16.78421), (-2.99449, 16.78418), (-2.99412, 16.78408), (-2.99378, 16.78393), (-2.99347, 16.78372), (-2.9932, 16.78347), (-2.99299, 16.78317), (-2.99283, 16.78284), (-2.99273, 16.78249)], 'a'), 'h2': ('zone', [(-2.99625, 16.77079), (-2.99628, 16.77043), (-2.99638, 16.77008), (-2.99654, 16.76975), (-2.99676, 16.76945), (-2.99702, 16.7692), (-2.99733, 16.76899), (-2.99768, 16.76884), (-2.99804, 16.76874), (-2.99842, 16.76871), (-2.9988, 16.76874), (-2.99916, 16.76884), (-2.99951, 16.76899), (-2.99982, 16.7692), (-3.00008, 16.76945), (-3.0003, 16.76975), (-3.00046, 16.77008), (-3.00056, 16.77043), (-3.00059, 16.77079), (-3.00056, 16.77115), (-3.00046, 16.7715), (-3.0003, 16.77183), (-3.00008, 16.77213), (-2.99982, 16.77238), (-2.99951, 16.77259), (-2.99916, 16.77274), (-2.9988, 16.77284), (-2.99842, 16.77287), (-2.99804, 16.77284), (-2.99768, 16.77274), (-2.99733, 16.77259), (-2.99702, 16.77238), (-2.99676, 16.77213), (-2.99654, 16.77183), (-2.99638, 16.7715), (-2.99628, 16.77115)], 'a'), 'h3': ('zone', [(-3.00928, 16.78364), (-3.00931, 16.78328), (-3.00941, 16.78293), (-3.00957, 16.7826), (-3.00979, 16.78231), (-3.01005, 16.78205), (-3.01036, 16.78184), (-3.01071, 16.78169), (-3.01107, 16.78159), (-3.01145, 16.78156), (-3.01183, 16.78159), (-3.01219, 16.78169), (-3.01254, 16.78184), (-3.01285, 16.78205), (-3.01311, 16.78231), (-3.01333, 16.7826), (-3.01349, 16.78293), (-3.01359, 16.78328), (-3.01362, 16.78364), (-3.01359, 16.784), (-3.01349, 16.78435), (-3.01333, 16.78468), (-3.01311, 16.78498), (-3.01285, 16.78523), (-3.01254, 16.78544), (-3.01219, 16.7856), (-3.01183, 16.78569), (-3.01145, 16.78572), (-3.01107, 16.78569), (-3.01071, 16.7856), (-3.01036, 16.78544), (-3.01005, 16.78523), (-3.00979, 16.78498), (-3.00957, 16.78468), (-3.00941, 16.78435), (-3.00931, 16.784)], 'a'), 'h4': ('zone', [(-2.98559, 16.77192), (-2.98562, 16.77156), (-2.98572, 16.77121), (-2.98588, 16.77088), (-2.9861, 16.77059), (-2.98636, 16.77033), (-2.98667, 16.77012), (-2.98702, 16.76997), (-2.98738, 16.76988), (-2.98776, 16.76984), (-2.98814, 16.76988), (-2.9885, 16.76997), (-2.98885, 16.77012), (-2.98916, 16.77033), (-2.98942, 16.77059), (-2.98964, 16.77088), (-2.9898, 16.77121), (-2.9899, 16.77156), (-2.98993, 16.77192), (-2.9899, 16.77228), (-2.9898, 16.77263), (-2.98964, 16.77296), (-2.98942, 16.77326), (-2.98916, 16.77352), (-2.98885, 16.77372), (-2.9885, 16.77388), (-2.98814, 16.77397), (-2.98776, 16.774), (-2.98738, 16.77397), (-2.98702, 16.77388), (-2.98667, 16.77372), (-2.98636, 16.77352), (-2.9861, 16.77326), (-2.98588, 16.77296), (-2.98572, 16.77263), (-2.98562, 16.77228)], 'a'), 'h5': ('zone', [(-3.00454, 16.76436), (-3.00457, 16.764), (-3.00467, 16.76365), (-3.00483, 16.76332), (-3.00505, 16.76303), (-3.00532, 16.76277), (-3.00563, 16.76256), (-3.00597, 16.76241), (-3.00633, 16.76231), (-3.00671, 16.76228), (-3.00709, 16.76231), (-3.00745, 16.76241), (-3.0078, 16.76256), (-3.00811, 16.76277), (-3.00838, 16.76303), (-3.00859, 16.76332), (-3.00875, 16.76365), (-3.00885, 16.764), (-3.00888, 16.76436), (-3.00885, 16.76472), (-3.00875, 16.76507), (-3.00859, 16.7654), (-3.00838, 16.7657), (-3.00811, 16.76596), (-3.0078, 16.76616), (-3.00745, 16.76632), (-3.00709, 16.76641), (-3.00671, 16.76644), (-3.00633, 16.76641), (-3.00597, 16.76632), (-3.00563, 16.76616), (-3.00532, 16.76596), (-3.00505, 16.7657), (-3.00483, 16.7654), (-3.00467, 16.76507), (-3.00457, 16.76472)], 'a'), 'h6': ('zone', [(-2.98243, 16.78893), (-2.98246, 16.78857), (-2.98256, 16.78822), (-2.98272, 16.78789), (-2.98294, 16.7876), (-2.98321, 16.78734), (-2.98352, 16.78713), (-2.98386, 16.78698), (-2.98422, 16.78689), (-2.9846, 16.78685), (-2.98498, 16.78689), (-2.98534, 16.78698), (-2.98569, 16.78713), (-2.986, 16.78734), (-2.98627, 16.7876), (-2.98648, 16.78789), (-2.98664, 16.78822), (-2.98674, 16.78857), (-2.98677, 16.78893), (-2.98674, 16.78929), (-2.98664, 16.78964), (-2.98648, 16.78997), (-2.98627, 16.79027), (-2.986, 16.79053), (-2.98569, 16.79073), (-2.98534, 16.79089), (-2.98498, 16.79098), (-2.9846, 16.79101), (-2.98422, 16.79098), (-2.98386, 16.79089), (-2.98352, 16.79073), (-2.98321, 16.79053), (-2.98294, 16.79027), (-2.98272, 16.78997), (-2.98256, 16.78964), (-2.98246, 16.78929)], 'a'), 'h7': ('zone', [(-3.01678, 16.7723), (-3.01681, 16.77194), (-3.01691, 16.77159), (-3.01707, 16.77126), (-3.01729, 16.77096), (-3.01756, 16.77071), (-3.01787, 16.7705), (-3.01821, 16.77035), (-3.01857, 16.77025), (-3.01895, 16.77022), (-3.01933, 16.77025), (-3.01969, 16.77035), (-3.02004, 16.7705), (-3.02035, 16.77071), (-3.02061, 16.77096), (-3.02083, 16.77126), (-3.02099, 16.77159), (-3.02109, 16.77194), (-3.02112, 16.7723), (-3.02109, 16.77266), (-3.02099, 16.77301), (-3.02083, 16.77334), (-3.02061, 16.77364), (-3.02035, 16.77389), (-3.02004, 16.7741), (-3.01969, 16.77425), (-3.01933, 16.77435), (-3.01895, 16.77438), (-3.01857, 16.77435), (-3.01821, 16.77425), (-3.01787, 16.7741), (-3.01756, 16.77389), (-3.01729, 16.77364), (-3.01707, 16.77334), (-3.01691, 16.77301), (-3.01681, 16.77266)], 'a'), 'h8': ('zone', [(-2.99388, 16.79536), (-2.99391, 16.795), (-2.99401, 16.79465), (-2.99417, 16.79432), (-2.99439, 16.79402), (-2.99466, 16.79377), (-2.99497, 16.79356), (-2.99531, 16.79341), (-2.99567, 16.79331), (-2.99605, 16.79328), (-2.99643, 16.79331), (-2.99679, 16.79341), (-2.99714, 16.79356), (-2.99745, 16.79377), (-2.99772, 16.79402), (-2.99793, 16.79432), (-2.99809, 16.79465), (-2.99819, 16.795), (-2.99822, 16.79536), (-2.99819, 16.79572), (-2.99809, 16.79607), (-2.99793, 16.7964), (-2.99772, 16.7967), (-2.99745, 16.79695), (-2.99714, 16.79716), (-2.99679, 16.79731), (-2.99643, 16.79741), (-2.99605, 16.79744), (-2.99567, 16.79741), (-2.99531, 16.79731), (-2.99497, 16.79716), (-2.99466, 16.79695), (-2.99439, 16.7967), (-2.99417, 16.7964), (-2.99401, 16.79607), (-2.99391, 16.79572)], 'a'), 'h9': ('zone', [(-2.95736, 16.80065), (-2.95739, 16.80029), (-2.95749, 16.79994), (-2.95765, 16.79961), (-2.95787, 16.79931), (-2.95814, 16.79906), (-2.95845, 16.79885), (-2.95879, 16.7987), (-2.95915, 16.7986), (-2.95953, 16.79857), (-2.95991, 16.7986), (-2.96027, 16.7987), (-2.96062, 16.79885), (-2.96093, 16.79906), (-2.96119, 16.79931), (-2.96141, 16.79961), (-2.96157, 16.79994), (-2.96167, 16.80029), (-2.9617, 16.80065), (-2.96167, 16.80101), (-2.96157, 16.80136), (-2.96141, 16.80169), (-2.96119, 16.80199), (-2.96093, 16.80224), (-2.96062, 16.80245), (-2.96027, 16.8026), (-2.95991, 16.8027), (-2.95953, 16.80273), (-2.95915, 16.8027), (-2.95879, 16.8026), (-2.95845, 16.80245), (-2.95814, 16.80224), (-2.95787, 16.80199), (-2.95765, 16.80169), (-2.95749, 16.80136), (-2.95739, 16.80101)], 'c'), 'l1': ('label', -3.0, 16.73601, 'تسعةٌ في الهدف', 'plain')}, 'acts': [(0.0, 'show', 't1'), (0.0, 'show', 't2'), (0.0, 'show', 't3'), ('@بسهامه+0.00', 'show', 'h0'), ('@بسهامه+0.18', 'show', 'h1'), ('@بسهامه+0.36', 'show', 'h2'), ('@بسهامه+0.54', 'show', 'h3'), ('@بسهامه+0.72', 'show', 'h4'), ('@بسهامه+0.90', 'show', 'h5'), ('@بسهامه+1.08', 'show', 'h6'), ('@بسهامه+1.26', 'show', 'h7'), ('@بسهامه+1.44', 'show', 'h8'), ('@بسهامه+1.62', 'show', 'h9'), ('@عشرة', 'show', 'l1')]},
    "layl": {'center': (-3.0, 16.77), 'zoom': 13, 'vcenter': (-3.0, 16.77), 'vzoom': 12.564, 'title': 'ليلة الشافعي', 'year': 'ثلاثة أثلاث', 'legend': [('b', 'كتابة'), ('a', 'صلاة'), ('c', 'نوم')], 'els': {'o': ('zone', [(-2.96368, 16.77797), (-2.96423, 16.77193), (-2.96587, 16.76608), (-2.96854, 16.76058), (-2.97217, 16.75562), (-2.97665, 16.75133), (-2.98184, 16.74785), (-2.98758, 16.74529), (-2.99369, 16.74372), (-3.0, 16.74319), (-3.00631, 16.74372), (-3.01242, 16.74529), (-3.01816, 16.74785), (-3.02335, 16.75133), (-3.02783, 16.75562), (-3.03146, 16.76058), (-3.03413, 16.76608), (-3.03577, 16.77193), (-3.03632, 16.77797), (-3.03577, 16.78401), (-3.03413, 16.78987), (-3.03146, 16.79536), (-3.02783, 16.80032), (-3.02335, 16.80461), (-3.01816, 16.80809), (-3.01242, 16.81065), (-3.00631, 16.81222), (-3.0, 16.81275), (-2.99369, 16.81222), (-2.98758, 16.81065), (-2.98184, 16.80809), (-2.97665, 16.80461), (-2.97217, 16.80032), (-2.96854, 16.79536), (-2.96587, 16.78987), (-2.96423, 16.78401)], 'n'), 'p0z': ('zone', [(-3.0, 16.77797), (-3.00117, 16.81008), (-3.00493, 16.80975), (-3.00862, 16.80902), (-3.01221, 16.8079), (-3.01564, 16.8064), (-3.01887, 16.80454), (-3.02187, 16.80234), (-3.02459, 16.79984), (-3.027, 16.79706), (-3.02906, 16.79404), (-3.03076, 16.79081), (-3.03207, 16.78742), (-3.03298, 16.78392), (-3.03347, 16.78034), (-3.03353, 16.77673), (-3.03318, 16.77313), (-3.0324, 16.76959), (-3.03121, 16.76617), (-3.02963, 16.76289)], 'b'), 'nm0': ('label', -3.04244, 16.7912, 'يكتب', 'plain'), 'p1z': ('zone', [(-3.0, 16.77797), (-2.97037, 16.76289), (-2.96879, 16.76617), (-2.9676, 16.76959), (-2.96682, 16.77313), (-2.96647, 16.77673), (-2.96653, 16.78034), (-2.96702, 16.78392), (-2.96793, 16.78742), (-2.96924, 16.79081), (-2.97094, 16.79404), (-2.973, 16.79706), (-2.97541, 16.79984), (-2.97813, 16.80234), (-2.98113, 16.80454), (-2.98436, 16.8064), (-2.98779, 16.8079), (-2.99138, 16.80902), (-2.99507, 16.80975), (-2.99883, 16.81008)], 'a'), 'nm1': ('label', -2.95756, 16.7912, 'يصلّي', 'plain'), 'p2z': ('zone', [(-3.0, 16.77797), (-3.02846, 16.76094), (-3.02628, 16.75799), (-3.02378, 16.75529), (-3.02097, 16.75288), (-3.01789, 16.75079), (-3.01459, 16.74904), (-3.01111, 16.74765), (-3.00749, 16.74665), (-3.00377, 16.74604), (-3.0, 16.74584), (-2.99623, 16.74604), (-2.99251, 16.74665), (-2.98889, 16.74765), (-2.98541, 16.74904), (-2.98211, 16.75079), (-2.97903, 16.75288), (-2.97622, 16.75529), (-2.97372, 16.75799), (-2.97154, 16.76094)], 'c'), 'nm2': ('label', -3.0, 16.73601, 'ينام', 'plain')}, 'acts': [(0.0, 'show', 'o'), ('@يكتب', 'show', 'p0z'), ('@يكتب', 'show', 'nm0'), ('@يصلّي', 'show', 'p1z'), ('@يصلّي', 'show', 'nm1'), ('@ينام', 'show', 'p2z'), ('@ينام', 'show', 'nm2')]},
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
    <div id="cr" data-layout-ignore>{"" if name in ('hadaf', 'layl') else "Imagery: Esri, Maxar, Earthstar Geographics"}</div>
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
