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
    "irtifa": {'center': (-3.0, 16.77), 'zoom': 13, 'vcenter': (-3.0, 16.77), 'vzoom': 12.564, 'title': 'قراءة ارتفاع النجم', 'year': 'بالمسطرة على ظهر الأسطرلاب', 'legend': [('a', 'خطّ النظر'), ('c', 'ظهر الأسطرلاب')], 'els': {'hz': ('zone', [(-3.06712, 16.7689), (-2.93288, 16.7689), (-2.93288, 16.76814), (-3.06712, 16.76814)], 'n'), 'ds': ('zone', [(-3.00592, 16.76852), (-3.00628, 16.76458), (-3.00735, 16.76076), (-3.0091, 16.75718), (-3.01146, 16.75394), (-3.01438, 16.75114), (-3.01777, 16.74888), (-3.02151, 16.74721), (-3.0255, 16.74618), (-3.02961, 16.74584), (-3.03373, 16.74618), (-3.03771, 16.74721), (-3.04146, 16.74888), (-3.04484, 16.75114), (-3.04776, 16.75394), (-3.05013, 16.75718), (-3.05187, 16.76076), (-3.05294, 16.76458), (-3.0533, 16.76852), (-3.05294, 16.77246), (-3.05187, 16.77628), (-3.05013, 16.77986), (-3.04776, 16.7831), (-3.04484, 16.7859), (-3.04146, 16.78816), (-3.03771, 16.78983), (-3.03373, 16.79086), (-3.02961, 16.7912), (-3.0255, 16.79086), (-3.02151, 16.78983), (-3.01777, 16.78816), (-3.01438, 16.7859), (-3.01146, 16.7831), (-3.0091, 16.77986), (-3.00735, 16.77628), (-3.00628, 16.77246)], 'n'), 'in': ('zone', [(-3.00908, 16.76852), (-3.00939, 16.76511), (-3.01032, 16.7618), (-3.01183, 16.75869), (-3.01388, 16.75588), (-3.01641, 16.75346), (-3.01935, 16.7515), (-3.02259, 16.75005), (-3.02605, 16.74916), (-3.02961, 16.74886), (-3.03318, 16.74916), (-3.03663, 16.75005), (-3.03988, 16.7515), (-3.04281, 16.75346), (-3.04534, 16.75588), (-3.04739, 16.75869), (-3.0489, 16.7618), (-3.04983, 16.76511), (-3.05014, 16.76852), (-3.04983, 16.77193), (-3.0489, 16.77524), (-3.04739, 16.77835), (-3.04534, 16.78116), (-3.04281, 16.78358), (-3.03988, 16.78554), (-3.03663, 16.78699), (-3.03318, 16.78788), (-3.02961, 16.78818), (-3.02605, 16.78788), (-3.02259, 16.78699), (-3.01935, 16.78554), (-3.01641, 16.78358), (-3.01388, 16.78116), (-3.01183, 16.77835), (-3.01032, 16.77524), (-3.00939, 16.77193)], 'c'), 'ru': ('zone', [(-3.05044, 16.7542), (-3.02912, 16.76781), (-3.0078, 16.78142), (-3.00878, 16.78284), (-3.0301, 16.76923), (-3.05142, 16.75562)], 'a'), 'st': ('zone', [(-2.94946, 16.81766), (-2.94951, 16.81713), (-2.94965, 16.81662), (-2.94989, 16.81615), (-2.9502, 16.81572), (-2.95059, 16.81534), (-2.95104, 16.81504), (-2.95154, 16.81482), (-2.95207, 16.81468), (-2.95262, 16.81464), (-2.95317, 16.81468), (-2.9537, 16.81482), (-2.9542, 16.81504), (-2.95465, 16.81534), (-2.95504, 16.81572), (-2.95536, 16.81615), (-2.95559, 16.81662), (-2.95573, 16.81713), (-2.95578, 16.81766), (-2.95573, 16.81818), (-2.95559, 16.81869), (-2.95536, 16.81917), (-2.95504, 16.8196), (-2.95465, 16.81997), (-2.9542, 16.82028), (-2.9537, 16.8205), (-2.95317, 16.82064), (-2.95262, 16.82068), (-2.95207, 16.82064), (-2.95154, 16.8205), (-2.95104, 16.82028), (-2.95059, 16.81997), (-2.9502, 16.8196), (-2.94989, 16.81917), (-2.94965, 16.81869), (-2.94951, 16.81818)], 'a'), 'ls': ('label', -2.95262, 16.82446, 'النجم', 'plain'), 'lh': ('label', -2.95065, 16.76172, 'الأفق', 'plain'), 'la': ('label', -2.97828, 16.77797, 'الارتفاع', 'plain'), 'v0': ('zone', [(-3.00749, 16.78196), (-3.00502, 16.78354), (-3.00255, 16.78512), (-3.00321, 16.78606), (-3.00568, 16.78448), (-3.00815, 16.7829)], 'a'), 'v1': ('zone', [(-3.00161, 16.78572), (-2.99914, 16.7873), (-2.99668, 16.78888), (-2.99733, 16.78982), (-2.9998, 16.78824), (-3.00227, 16.78666)], 'a'), 'v2': ('zone', [(-2.99574, 16.78948), (-2.99327, 16.79106), (-2.9908, 16.79263), (-2.99146, 16.79358), (-2.99392, 16.792), (-2.99639, 16.79042)], 'a'), 'v3': ('zone', [(-2.98986, 16.79324), (-2.98739, 16.79481), (-2.98492, 16.79639), (-2.98558, 16.79734), (-2.98805, 16.79576), (-2.99051, 16.79418)], 'a'), 'v4': ('zone', [(-2.98398, 16.79699), (-2.98151, 16.79857), (-2.97904, 16.80015), (-2.9797, 16.80109), (-2.98217, 16.79952), (-2.98464, 16.79794)], 'a'), 'v5': ('zone', [(-2.9781, 16.80075), (-2.97563, 16.80233), (-2.97316, 16.80391), (-2.97382, 16.80485), (-2.97629, 16.80327), (-2.97876, 16.8017)], 'a'), 'v6': ('zone', [(-2.97222, 16.80451), (-2.96975, 16.80609), (-2.96728, 16.80767), (-2.96794, 16.80861), (-2.97041, 16.80703), (-2.97288, 16.80545)], 'a'), 'v7': ('zone', [(-2.96634, 16.80827), (-2.96387, 16.80985), (-2.9614, 16.81143), (-2.96206, 16.81237), (-2.96453, 16.81079), (-2.967, 16.80921)], 'a'), 'v8': ('zone', [(-2.96046, 16.81203), (-2.958, 16.81361), (-2.95553, 16.81519), (-2.95618, 16.81613), (-2.95865, 16.81455), (-2.96112, 16.81297)], 'a'), 'k0': ('zone', [(-3.00437, 16.76974), (-3.0024, 16.76987), (-3.00043, 16.77), (-3.0005, 16.77094), (-3.00247, 16.77081), (-3.00444, 16.77068)], 'a'), 'k1': ('zone', [(-3.00453, 16.7715), (-3.00258, 16.77177), (-3.00062, 16.77204), (-3.00076, 16.77298), (-3.00272, 16.77271), (-3.00467, 16.77244)], 'a'), 'k2': ('zone', [(-3.00483, 16.77325), (-3.0029, 16.77366), (-3.00097, 16.77407), (-3.00118, 16.77499), (-3.00311, 16.77458), (-3.00504, 16.77418)], 'a'), 'k3': ('zone', [(-3.00526, 16.77498), (-3.00336, 16.77552), (-3.00147, 16.77606), (-3.00175, 16.77697), (-3.00365, 16.77643), (-3.00554, 16.77589)], 'a'), 'k4': ('zone', [(-3.00581, 16.77667), (-3.00397, 16.77734), (-3.00212, 16.77801), (-3.00247, 16.7789), (-3.00432, 16.77822), (-3.00617, 16.77755)], 'a'), 'k5': ('zone', [(-3.0065, 16.77832), (-3.00471, 16.77912), (-3.00292, 16.77991), (-3.00334, 16.78077), (-3.00513, 16.77997), (-3.00692, 16.77917)], 'a'), 'k6': ('zone', [(-3.00731, 16.77991), (-3.00559, 16.78083), (-3.00387, 16.78176), (-3.00435, 16.78258), (-3.00607, 16.78166), (-3.00779, 16.78074)], 'a'), 'k7': ('zone', [(-3.00824, 16.78144), (-3.0066, 16.78248), (-3.00495, 16.78353), (-3.00549, 16.78431), (-3.00714, 16.78327), (-3.00879, 16.78223)], 'a')}, 'acts': [(0.0, 'show', 'hz'), (0.0, 'show', 'ds'), (0.0, 'show', 'in'), (0.0, 'show', 'lh'), ('@تنظر', 'show', 'ru'), ('@النجم', 'show', 'st'), ('@النجم', 'show', 'ls'), ('@النجم+0.2', 'show', 'v0'), ('@النجم+0.28', 'show', 'v1'), ('@النجم+0.36', 'show', 'v2'), ('@النجم+0.44', 'show', 'v3'), ('@النجم+0.52', 'show', 'v4'), ('@النجم+0.6', 'show', 'v5'), ('@النجم+0.68', 'show', 'v6'), ('@النجم+0.76', 'show', 'v7'), ('@النجم+0.84', 'show', 'v8'), ('@فتقرأ+0.00', 'show', 'k0'), ('@فتقرأ+0.09', 'show', 'k1'), ('@فتقرأ+0.18', 'show', 'k2'), ('@فتقرأ+0.27', 'show', 'k3'), ('@فتقرأ+0.36', 'show', 'k4'), ('@فتقرأ+0.45', 'show', 'k5'), ('@فتقرأ+0.54', 'show', 'k6'), ('@فتقرأ+0.63', 'show', 'k7'), ('@فتقرأ', 'show', 'la')]},
    "silsila": {'center': (-3.0, 16.77), 'zoom': 13, 'vcenter': (-3.0, 16.77), 'vzoom': 12.564, 'title': 'سلسلة الأيدي', 'year': 'كما يذكرها ابن النديم', 'legend': [('a', 'صانع'), ('b', 'العجلية')], 'els': {'c0': ('zone', [(-2.94591, 16.80443), (-2.94598, 16.80364), (-2.9462, 16.80288), (-2.94654, 16.80216), (-2.94702, 16.80152), (-2.9476, 16.80096), (-2.94828, 16.8005), (-2.94903, 16.80017), (-2.94982, 16.79996), (-2.95065, 16.79989), (-2.95147, 16.79996), (-2.95227, 16.80017), (-2.95302, 16.8005), (-2.95369, 16.80096), (-2.95428, 16.80152), (-2.95475, 16.80216), (-2.9551, 16.80288), (-2.95531, 16.80364), (-2.95539, 16.80443), (-2.95531, 16.80522), (-2.9551, 16.80598), (-2.95475, 16.8067), (-2.95428, 16.80735), (-2.95369, 16.8079), (-2.95302, 16.80836), (-2.95227, 16.80869), (-2.95147, 16.8089), (-2.95065, 16.80897), (-2.94982, 16.8089), (-2.94903, 16.80869), (-2.94828, 16.80836), (-2.9476, 16.8079), (-2.94702, 16.80735), (-2.94654, 16.8067), (-2.9462, 16.80598), (-2.94598, 16.80522)], 'a'), 't0': ('label', -2.95065, 16.8135, 'المروروذيّ', 'plain'), 'c1': ('zone', [(-2.97059, 16.78931), (-2.97066, 16.78852), (-2.97087, 16.78776), (-2.97122, 16.78704), (-2.97169, 16.7864), (-2.97228, 16.78584), (-2.97295, 16.78538), (-2.9737, 16.78505), (-2.9745, 16.78484), (-2.97532, 16.78478), (-2.97615, 16.78484), (-2.97694, 16.78505), (-2.97769, 16.78538), (-2.97837, 16.78584), (-2.97895, 16.7864), (-2.97943, 16.78704), (-2.97978, 16.78776), (-2.97999, 16.78852), (-2.98006, 16.78931), (-2.97999, 16.7901), (-2.97978, 16.79086), (-2.97943, 16.79158), (-2.97895, 16.79223), (-2.97837, 16.79279), (-2.97769, 16.79324), (-2.97694, 16.79357), (-2.97615, 16.79378), (-2.97532, 16.79385), (-2.9745, 16.79378), (-2.9737, 16.79357), (-2.97295, 16.79324), (-2.97228, 16.79279), (-2.97169, 16.79223), (-2.97122, 16.79158), (-2.97087, 16.79086), (-2.97066, 16.7901)], 'a'), 't1': ('label', -2.97532, 16.79838, 'عليّ بن عيسى', 'plain'), 'r1': ('zone', [(-2.9559, 16.80177), (-2.96325, 16.79727), (-2.9706, 16.79277), (-2.97007, 16.79197), (-2.96272, 16.79647), (-2.95537, 16.80098)], 'n'), 'c2': ('zone', [(-2.99526, 16.77419), (-2.99533, 16.7734), (-2.99555, 16.77264), (-2.9959, 16.77192), (-2.99637, 16.77128), (-2.99695, 16.77072), (-2.99763, 16.77026), (-2.99838, 16.76993), (-2.99918, 16.76972), (-3.0, 16.76965), (-3.00082, 16.76972), (-3.00162, 16.76993), (-3.00237, 16.77026), (-3.00305, 16.77072), (-3.00363, 16.77128), (-3.0041, 16.77192), (-3.00445, 16.77264), (-3.00467, 16.7734), (-3.00474, 16.77419), (-3.00467, 16.77498), (-3.00445, 16.77574), (-3.0041, 16.77646), (-3.00363, 16.77711), (-3.00305, 16.77767), (-3.00237, 16.77812), (-3.00162, 16.77845), (-3.00082, 16.77866), (-3.0, 16.77873), (-2.99918, 16.77866), (-2.99838, 16.77845), (-2.99763, 16.77812), (-2.99695, 16.77767), (-2.99637, 16.77711), (-2.9959, 16.77646), (-2.99555, 16.77574), (-2.99533, 16.77498)], 'a'), 't2': ('label', -3.0, 16.78326, 'خفيف', 'plain'), 'r2': ('zone', [(-2.98058, 16.78665), (-2.98793, 16.78215), (-2.99528, 16.77765), (-2.99475, 16.77685), (-2.9874, 16.78135), (-2.98005, 16.78586)], 'n'), 'c3': ('zone', [(-3.01994, 16.75907), (-3.02001, 16.75828), (-3.02022, 16.75752), (-3.02057, 16.7568), (-3.02105, 16.75615), (-3.02163, 16.75559), (-3.02231, 16.75514), (-3.02306, 16.75481), (-3.02385, 16.7546), (-3.02468, 16.75453), (-3.0255, 16.7546), (-3.0263, 16.75481), (-3.02705, 16.75514), (-3.02772, 16.75559), (-3.02831, 16.75615), (-3.02878, 16.7568), (-3.02913, 16.75752), (-3.02934, 16.75828), (-3.02941, 16.75907), (-3.02934, 16.75986), (-3.02913, 16.76062), (-3.02878, 16.76134), (-3.02831, 16.76199), (-3.02772, 16.76254), (-3.02705, 16.763), (-3.0263, 16.76333), (-3.0255, 16.76354), (-3.02468, 16.76361), (-3.02385, 16.76354), (-3.02306, 16.76333), (-3.02231, 16.763), (-3.02163, 16.76254), (-3.02105, 16.76199), (-3.02057, 16.76134), (-3.02022, 16.76062), (-3.02001, 16.75986)], 'a'), 't3': ('label', -3.02468, 16.76814, 'بطولس', 'plain'), 'r3': ('zone', [(-3.00525, 16.77153), (-3.0126, 16.76703), (-3.01995, 16.76252), (-3.01942, 16.76173), (-3.01207, 16.76623), (-3.00472, 16.77074)], 'n'), 'c4': ('zone', [(-3.05251, 16.75529), (-3.05258, 16.7545), (-3.0528, 16.75374), (-3.05315, 16.75302), (-3.05362, 16.75237), (-3.0542, 16.75181), (-3.05488, 16.75136), (-3.05563, 16.75103), (-3.05643, 16.75082), (-3.05725, 16.75075), (-3.05807, 16.75082), (-3.05887, 16.75103), (-3.05962, 16.75136), (-3.06029, 16.75181), (-3.06088, 16.75237), (-3.06135, 16.75302), (-3.0617, 16.75374), (-3.06191, 16.7545), (-3.06199, 16.75529), (-3.06191, 16.75608), (-3.0617, 16.75684), (-3.06135, 16.75756), (-3.06088, 16.75821), (-3.06029, 16.75876), (-3.05962, 16.75922), (-3.05887, 16.75955), (-3.05807, 16.75976), (-3.05725, 16.75983), (-3.05643, 16.75976), (-3.05563, 16.75955), (-3.05488, 16.75922), (-3.0542, 16.75876), (-3.05362, 16.75821), (-3.05315, 16.75756), (-3.0528, 16.75684), (-3.05258, 16.75608)], 'a'), 't4': ('label', -3.05725, 16.76436, 'العجليّ', 'plain'), 'r4': ('zone', [(-3.03061, 16.75886), (-3.04102, 16.75765), (-3.05143, 16.75644), (-3.05131, 16.7555), (-3.0409, 16.75671), (-3.0305, 16.75792)], 'n'), 'c5': ('zone', [(-3.04461, 16.73922), (-3.04469, 16.73843), (-3.0449, 16.73767), (-3.04525, 16.73695), (-3.04572, 16.7363), (-3.04631, 16.73575), (-3.04698, 16.73529), (-3.04773, 16.73496), (-3.04853, 16.73475), (-3.04935, 16.73468), (-3.05018, 16.73475), (-3.05097, 16.73496), (-3.05172, 16.73529), (-3.0524, 16.73575), (-3.05298, 16.7363), (-3.05346, 16.73695), (-3.0538, 16.73767), (-3.05402, 16.73843), (-3.05409, 16.73922), (-3.05402, 16.74001), (-3.0538, 16.74077), (-3.05346, 16.74149), (-3.05298, 16.74214), (-3.0524, 16.7427), (-3.05172, 16.74315), (-3.05097, 16.74348), (-3.05018, 16.74369), (-3.04935, 16.74376), (-3.04853, 16.74369), (-3.04773, 16.74348), (-3.04698, 16.74315), (-3.04631, 16.7427), (-3.04572, 16.74214), (-3.04525, 16.74149), (-3.0449, 16.74077), (-3.04469, 16.74001)], 'b'), 't5': ('label', -3.04935, 16.72863, 'العجلية', 'plain'), 'r5': ('zone', [(-3.02953, 16.75578), (-3.03733, 16.74951), (-3.04514, 16.74323), (-3.0445, 16.74251), (-3.0367, 16.74878), (-3.02889, 16.75506)], 'n')}, 'acts': [('@فعلّم', 'show', 'c0'), ('@فعلّم', 'show', 't0'), ('@عليَّ', 'show', 'c1'), ('@عليَّ', 'show', 't1'), ('@عليَّ', 'show', 'r1'), ('@خفيفًا', 'show', 'c2'), ('@خفيفًا', 'show', 't2'), ('@خفيفًا', 'show', 'r2'), ('@بطولس', 'show', 'c3'), ('@بطولس', 'show', 't3'), ('@بطولس', 'show', 'r3'), ('@العجليَّ', 'show', 'c4'), ('@العجليَّ', 'show', 't4'), ('@العجليَّ', 'show', 'r4'), ('@وابنته', 'show', 'c5'), ('@وابنته', 'show', 't5'), ('@وابنته', 'show', 'r5')]},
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
    <div id="cr" data-layout-ignore>{"" if name in ('irtifa', 'silsila') else "Imagery: Esri, Maxar, Earthstar Geographics"}</div>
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
