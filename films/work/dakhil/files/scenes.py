s=open('../fath-makkah-doc/tactics.py').read(); i=s.index('L = dict('); j=s.index('def plates(')
new='''R = dict(center=(-4.9, 37.75), zoom=7.25, vzoom=7.25 + math.log2(1920 / 1080))   # al-Andalus
W = dict(center=(-4.9, 37.75), zoom=7.25, vcenter=(-5.75, 37.75), vzoom=7.25 + math.log2(1920 / 1080))
SCENES = {
    # s06: Badr goes over and comes back; Abd al-Rahman lands at al-Munakkab
    "abur": dict(**R, title="العبور إلى الأندلس", year="١٣٨هـ", legend=[("a", "عبد الرحمن وأنصاره")],
        els={
            "mg_l": ("label", -3.35, 34.75, "ساحل المغرب", "plain"), "u": ("unit", -3.35, 35.05, "a", "sq", 2), "qt": ("castle", -4.78, 37.95, "b"), "qt_l": ("label", -5.55, 37.97, "قرطبة", "plain"),
            "s1": ("ship", -3.30, 35.55, "a"), "h": ("unit", -3.45, 37.05, "a", "sq", 9), "mn_l": ("label", -2.65, 36.95, "المنكّب", "plain"), "f": ("flag", -3.75, 37.35, "a"),
        },
        acts=[(0.0, "show", "mg_l"), (0.0, "show", "u"), ("@بدرًا", "show", "s1"), ("@الأندلس،", "move", "s1", -3.55, 36.45), ("@ووالِيها", "show", "qt"), ("@ووالِيها", "show", "qt_l"),
              ("@الأنصار،", "show", "h"), ("@وعاد", "move", "s1", -3.30, 35.55), ("@فعبر", "fade", "u", 0), ("@فعبر", "move", "s1", -3.55, 36.45), ("@المنكّب.", "show", "mn_l"), ("@المنكّب.", "show", "f")]),
    # s07: the cities swear allegiance, then the field outside Cordoba
    "qurtuba": dict(**R, title="إلى قرطبة", year="١٣٨هـ", legend=[("a", "عبد الرحمن"), ("b", "يوسف الفهري")],
        els={
            "ml": ("castle", -4.42, 36.90, "n"), "ml_l": ("label", -3.75, 36.90, "مالقة", "plain"), "rn": ("castle", -5.10, 36.95, "n"), "rn_l": ("label", -5.10, 36.68, "رندة", "plain"),
            "sh": ("castle", -5.95, 36.85, "n"), "sh_l": ("label", -5.95, 36.56, "شريش", "plain"), "ib": ("castle", -5.95, 37.45, "n"), "ib_l": ("label", -6.75, 37.45, "إشبيلية", "plain"),
            "qt": ("castle", -4.78, 38.15, "b"), "qt_l": ("label", -4.05, 38.15, "قرطبة", "plain"), "u": ("unit", -5.45, 37.28, "a", "sq", 9), "u2": ("unit", -4.85, 37.28, "a", "sq", 9),
            "b": ("unit", -4.95, 38.00, "b", "ci", 9), "sw": ("swords", -4.95, 37.72, 0.9),
        },
        acts=[(0.0, "show", "qt"), (0.0, "show", "qt_l"), ("@مالقة،", "show", "ml"), ("@مالقة،", "show", "ml_l"), ("@ورندة،", "show", "rn"), ("@ورندة،", "show", "rn_l"),
              ("@وشريش،", "show", "sh"), ("@وشريش،", "show", "sh_l"), ("@وإشبيلية.", "show", "ib"), ("@وإشبيلية.", "show", "ib_l"),
              ("@وبايعته+1.5", "side", "ml", "a"), ("@ورندة،+0.6", "side", "rn", "a"), ("@وشريش،+0.6", "side", "sh", "a"), ("@وإشبيلية.+0.6", "side", "ib", "a"),
              ("@زحف", "show", "u"), ("@زحف", "show", "u2"), ("@فلقي", "show", "b"), ("@فلقي", "move", "u", -5.30, 37.50), ("@فلقي", "move", "u2", -4.65, 37.50), ("@بظاهرها،", "show", "sw"),
              ("@فانكشف", "scatter", "b"), ("@ودخلها", "side", "qt", "a")]),
    # s09: al-Ala ibn Mughith lands at Beja
    "baja": dict(**W, title="العلاء بن مغيث", year="١٤٦هـ", legend=[("a", "عبد الرحمن"), ("b", "العلاء بن مغيث")],
        els={
            "bj": ("castle", -7.60, 38.00, "n"), "bj_l": ("label", -7.60, 38.32, "باجة", "plain"), "qt": ("castle", -4.78, 38.00, "a"), "qt_l": ("label", -4.10, 38.00, "قرطبة", "plain"),
            "ib": ("castle", -5.95, 37.25, "a"), "ib_l": ("label", -5.95, 36.95, "إشبيلية", "plain"),
            "b1": ("unit", -7.60, 37.60, "b", "ci", 9), "b2": ("unit", -7.00, 37.60, "b", "ci", 9), "a1": ("unit", -4.95, 37.60, "a", "sq", 9), "sw": ("swords", -6.05, 37.72, 0.9),
        },
        acts=[(0.0, "show", "qt"), (0.0, "show", "qt_l"), ("@بباجة،", "show", "bj"), ("@بباجة،", "show", "bj_l"), ("@بباجة،", "show", "b1"), ("@خلق.", "show", "b2"), ("@بباجة،", "side", "bj", "b"),
              ("@فقاتله", "show", "a1"), ("@فقاتله", "move", "a1", -5.45, 37.65), ("@فقاتله", "move", "b1", -7.15, 37.65), ("@فقاتله", "move", "b2", -6.60, 37.65), ("@إشبيلية", "show", "ib"), ("@إشبيلية", "show", "ib_l"),
              ("@أيامًا", "show", "sw"), ("@هزمه.", "scatter", "b1"), ("@هزمه.", "scatter", "b2")]),
}


'''
open('tactics.py','w').write(s[:i]+new+s[j:])
