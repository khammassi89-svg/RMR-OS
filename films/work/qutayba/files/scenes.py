s=open('../fath-makkah-doc/tactics.py').read(); i=s.index('L = dict('); j=s.index('def plates(')
new='''B = dict(center=(64.2, 38.9), zoom=7.5, vcenter=(64.0, 39.4), vzoom=7.0 + math.log2(1920 / 1080))      # the Oxus and Bukhara
S = dict(center=(67.3, 40.2), zoom=7.5, vcenter=(67.5, 39.4), vzoom=7.0 + math.log2(1920 / 1080))      # Samarkand and al-Shash
SCENES = {
    # s03: over the Oxus to Baykand
    "bukhara": dict(**B, title="", year="٨٧هـ", legend=[("a", "جيش قتيبة"), ("b", "بيكند والسغد")],
        els={
            "mr": ("castle", 62.19, 37.66, "a"), "mr_l": ("label", 61.55, 37.66, "مرو", "plain"), "jh_l": ("label", 62.95, 39.35, "نهر جيحون", "plain"),
            "bk": ("castle", 64.05, 39.40, "b"), "bk_l": ("label", 64.05, 39.72, "بيكند", "plain"), "bu": ("castle", 65.0, 39.95, "n"), "bu_l": ("label", 65.70, 39.95, "بخارى", "plain"),
            "u1": ("unit", 62.65, 38.05, "a", "sq", 9), "u2": ("unit", 63.35, 37.85, "a", "sq", 9), "ar": ("arrow", [(62.95, 38.2), (63.6, 38.55), (63.95, 39.05)], "a"),
            "b": ("unit", 66.4, 39.35, "b", "ci", 9), "sw": ("swords", 64.55, 39.15, 0.9),
        },
        acts=[(0.0, "show", "mr"), (0.0, "show", "mr_l"), (0.01, "show", "u1"), (0.02, "show", "u2"), ("@بيكند،", "show", "bk"), ("@بيكند،", "show", "bk_l"), ("@بيكند،", "show", "ar"),
              ("@بخارى", "show", "bu"), ("@بخارى", "show", "bu_l"), ("@النهر.", "show", "jh_l"), ("@بالسغد،", "show", "b"), ("@بالسغد،", "move", "b", 65.05, 39.30), ("@النهر.", "fade", "ar", 0),
              ("@النهر.", "move", "u1", 63.75, 39.02), ("@النهر.", "move", "u2", 64.35, 38.85), ("@فقاتلهم", "show", "sw"), ("@وحاصرهم", "scatter", "b"), ("@فتحها.", "side", "bk", "a")]),
    # s05: the siege of Samarkand and the relief from al-Shash
    "samarqand": dict(**S, title="حصار سمرقند", year="٩٣هـ", legend=[("a", "جيش قتيبة"), ("b", "السغد وملك الشاش")],
        els={
            "sm": ("castle", 66.96, 39.62, "b"), "sm_l": ("label", 66.96, 39.95, "سمرقند", "plain"), "sh": ("castle", 69.24, 41.31, "b"), "sh_l": ("label", 70.0, 41.31, "الشاش", "plain"),
            "u1": ("unit", 65.35, 39.85, "a", "sq", 9), "u2": ("unit", 65.35, 39.40, "a", "sq", 9), "u3": ("unit", 66.35, 38.85, "a", "sq", 9),
            "b": ("unit", 69.0, 40.95, "b", "ci", 9), "b2": ("unit", 69.6, 40.75, "b", "ci", 9), "sw": ("swords", 67.75, 39.75, 1.0),
        },
        acts=[(0.0, "show", "sm"), (0.0, "show", "sm_l"), (0.01, "show", "u1"), (0.02, "show", "u2"), (0.03, "show", "u3"), ("@سنة", "move", "u1", 66.20, 39.85), ("@سنة", "move", "u2", 66.20, 39.45), ("@سنة", "move", "u3", 66.96, 39.18),
              ("@الشاش", "show", "sh"), ("@الشاش", "show", "sh_l"), ("@فأتاه", "show", "b"), ("@فأتاه", "show", "b2"), ("@بخلقٍ", "move", "b", 68.35, 40.15), ("@بخلقٍ", "move", "b2", 68.75, 39.80),
              ("@فلقيهم", "move", "u3", 67.55, 39.25), ("@أشدّ", "show", "sw"), ("@كسرهم", "scatter", "b"), ("@كسرهم", "scatter", "b2"), ("@المدينة", "side", "sm", "a")]),
}


'''
open('tactics.py','w').write(s[:i]+new+s[j:])
