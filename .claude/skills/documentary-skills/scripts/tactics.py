"""Tactical battle maps: armies, battles and sieges shown with geometric symbols on a
close satellite plate (no soldiers, no figures, no crosses or crowns).

A scene is a close Esri plate plus elements placed by lon/lat and a list of timed actions.
Elements:  unit (rectangle block), arrow (attack / march), ring (siege ring), castle (geometric
           fort icon), walls (city wall outline), flag (plain banner, no emblem), well (water),
           label (place name).
Sides:     "a" = the hero's army (gold), "b" = the opponent (slate). Same shapes, colour only.
Actions:   (at, "show", id)            pop in            at = fraction 0..1 of the shot
           (at, "move", id, lon, lat)  slide to a point
           (at, "fade", id, opacity)   dim (a broken army) or hide
           (at, "side", id, side)      change hands (a city that falls)
           (at, "fall", id)            a banner falls
build.py:  PLAN shot ("tac", scene_name, weight)  ->  compositions/tac_<scene>.html
"""
import math, os, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
COL = {"a": ("#e9b949", "#2a1a06"), "b": ("#7d8fa3", "#0f151b")}

SCENES = {
    "hattin_march": dict(
        center=(35.40, 32.775), zoom=12.2, title="الطريق إلى حطين", year="٥٨٣هـ",
        legend=("جيش صلاح الدين", "الصليبيون"),
        els={
            "tib": ("castle", 35.533, 32.792, "b"), "tib_l": ("label", 35.533, 32.792, "طبرية", "below"),
            "saf": ("castle", 35.280, 32.747, "b"), "saf_l": ("label", 35.280, 32.747, "صفورية", "below"),
            "lake_l": ("label", 35.585, 32.740, "بحيرة طبرية", "plain"),
            "a1": ("unit", 35.600, 32.700, "a"), "a2": ("unit", 35.612, 32.688, "a"), "a3": ("unit", 35.588, 32.688, "a"),
            "ar_jordan": ("arrow", [(35.62, 32.69), (35.57, 32.73), (35.53, 32.775)], "a"),
            "ring_tib": ("ring", 35.533, 32.792, 70, "a"),
            "b1": ("unit", 35.290, 32.760, "b"), "b2": ("unit", 35.300, 32.748, "b"), "b3": ("unit", 35.288, 32.736, "b"),
            "fb": ("flag", 35.275, 32.765, "b"),
            "ar_march": ("arrow", [(35.31, 32.75), (35.36, 32.77), (35.42, 32.79)], "b"),
            "w1": ("well", 35.545, 32.760), "w2": ("well", 35.452, 32.818), "w3": ("well", 35.515, 32.745),
            "g1": ("unit", 35.470, 32.770, "a"), "g2": ("unit", 35.450, 32.770, "a"), "g3": ("unit", 35.430, 32.790, "a"),
            "g4": ("unit", 35.405, 32.812, "a"), "g5": ("unit", 35.395, 32.780, "a"),
            "ring_b": ("ring", 35.420, 32.792, 110, "a"),
        },
        acts=[(0.00, "show", "tib"), (0.00, "show", "tib_l"), (0.00, "show", "saf"), (0.00, "show", "saf_l"), (0.02, "show", "lake_l"),
              (0.06, "show", "a1"), (0.08, "show", "a2"), (0.10, "show", "a3"), (0.12, "show", "ar_jordan"),
              (0.20, "move", "a1", 35.548, 32.776), (0.20, "move", "a2", 35.556, 32.795), (0.20, "move", "a3", 35.530, 32.770),
              (0.26, "show", "ring_tib"),
              (0.34, "show", "b1"), (0.35, "show", "b2"), (0.36, "show", "b3"), (0.36, "show", "fb"), (0.42, "show", "ar_march"),
              (0.50, "move", "b1", 35.410, 32.800), (0.50, "move", "b2", 35.425, 32.792), (0.50, "move", "b3", 35.412, 32.783), (0.50, "move", "fb", 35.418, 32.808),
              (0.60, "show", "w1"), (0.61, "show", "w2"), (0.62, "show", "w3"),
              (0.68, "show", "g1"), (0.69, "show", "g2"), (0.70, "show", "g3"), (0.71, "show", "g4"), (0.72, "show", "g5"),
              (0.78, "show", "ring_b")]),
    "hattin_battle": dict(
        center=(35.44, 32.795), zoom=13.0, title="قرنا حطين", year="٥٨٣هـ",
        legend=("جيش صلاح الدين", "الصليبيون"),
        els={
            "horns_l": ("label", 35.445, 32.812, "قرنا حطين", "above"),
            "b1": ("unit", 35.440, 32.806, "b"), "b2": ("unit", 35.452, 32.800, "b"), "b3": ("unit", 35.436, 32.796, "b"),
            "fb": ("flag", 35.446, 32.809, "b"),
            "g1": ("unit", 35.470, 32.792, "a"), "g2": ("unit", 35.455, 32.778, "a"), "g3": ("unit", 35.425, 32.780, "a"),
            "g4": ("unit", 35.415, 32.805, "a"), "g5": ("unit", 35.430, 32.825, "a"), "g6": ("unit", 35.462, 32.820, "a"),
            "ring": ("ring", 35.444, 32.801, 190, "a"),
            "ar1": ("arrow", [(35.476, 32.786), (35.462, 32.796), (35.452, 32.801)], "a"),
            "ar2": ("arrow", [(35.418, 32.776), (35.430, 32.787), (35.437, 32.795)], "a"),
            "ar3": ("arrow", [(35.428, 32.830), (35.437, 32.818), (35.442, 32.809)], "a"),
            "fa": ("flag", 35.444, 32.812, "a"),
        },
        acts=[(0.00, "show", "horns_l"), (0.00, "show", "b1"), (0.00, "show", "b2"), (0.00, "show", "b3"), (0.00, "show", "fb"),
              (0.02, "show", "g1"), (0.02, "show", "g2"), (0.02, "show", "g3"), (0.02, "show", "g4"), (0.02, "show", "g5"), (0.02, "show", "g6"),
              (0.06, "show", "ring"), (0.16, "show", "ar1"), (0.20, "show", "ar2"), (0.24, "show", "ar3"),
              (0.36, "move", "g1", 35.458, 32.797), (0.36, "move", "g3", 35.432, 32.789), (0.36, "move", "g5", 35.438, 32.816),
              (0.46, "fade", "b1", 0.25), (0.48, "fade", "b2", 0.25), (0.50, "fade", "b3", 0.25), (0.52, "fall", "fb"),
              (0.62, "show", "fa")]),
    "quds_siege": dict(
        center=(35.229, 31.7775), zoom=14.6, title="فتح القدس", year="٥٨٣هـ",
        legend=("جيش صلاح الدين", "حامية المدينة"),
        els={
            "walls": ("walls", [(35.2252, 31.7812), (35.2300, 31.7826), (35.2360, 31.7808), (35.2368, 31.7760),
                                (35.2345, 31.7722), (35.2290, 31.7718), (35.2262, 31.7738), (35.2248, 31.7770)], "b"),
            "q_l": ("label", 35.2310, 31.7768, "القدس", "plain"),
            "a1": ("unit", 35.2185, 31.7775, "a"), "a2": ("unit", 35.2180, 31.7745, "a"), "a3": ("unit", 35.2190, 31.7805, "a"),
            "fa0": ("flag", 35.2175, 31.7790, "a"),
            "ar_n": ("arrow", [(35.2195, 31.7820), (35.2240, 31.7850), (35.2300, 31.7850)], "a"),
            "ring": ("ring", 35.2308, 31.7768, 235, "a"),
            "fa": ("flag", 35.2310, 31.7790, "a"),
        },
        acts=[(0.00, "show", "walls"), (0.00, "show", "q_l"), (0.05, "show", "a1"), (0.06, "show", "a2"), (0.07, "show", "a3"), (0.08, "show", "fa0"),
              (0.24, "show", "ar_n"), (0.32, "move", "a1", 35.2290, 31.7848), (0.32, "move", "a2", 35.2320, 31.7842), (0.32, "move", "a3", 35.2260, 31.7840),
              (0.32, "move", "fa0", 35.2300, 31.7860), (0.48, "show", "ring"), (0.70, "side", "walls", "a"), (0.74, "fade", "fa0", 0), (0.76, "show", "fa")]),
    "acre_arsuf": dict(
        center=(35.00, 32.38), zoom=9.6, title="عكا وأرسوف", year="٥٨٥–٥٨٧هـ",
        legend=("جيش صلاح الدين", "الحملة الصليبية الثالثة"),
        els={
            "acre": ("castle", 35.070, 32.925, "a"), "acre_l": ("label", 35.070, 32.925, "عكا", "right"),
            "arsuf_l": ("label", 34.810, 32.200, "أرسوف", "left"),
            "quds": ("castle", 35.235, 31.778, "a"), "quds_l": ("label", 35.235, 31.778, "القدس", "right"),
            "ring": ("ring", 35.070, 32.925, 70, "b"),
            "b1": ("unit", 35.040, 32.985, "b"), "b2": ("unit", 35.110, 32.950, "b"), "b3": ("unit", 35.100, 32.880, "b"),
            "a1": ("unit", 35.250, 32.900, "a"), "a2": ("unit", 35.230, 32.980, "a"),
            "ar_s": ("arrow", [(35.03, 32.86), (34.92, 32.55), (34.83, 32.26)], "b"),
            "ar_a": ("arrow", [(35.05, 32.25), (34.95, 32.22), (34.86, 32.205)], "a"),
            "ar_r": ("arrow", [(34.95, 32.18), (35.05, 32.05), (35.15, 31.92)], "a"),
            "c1": ("unit", 35.120, 31.930, "a"), "c2": ("unit", 35.150, 31.880, "a"),
        },
        acts=[(0.00, "show", "acre"), (0.00, "show", "acre_l"), (0.04, "show", "b1"), (0.05, "show", "b2"), (0.06, "show", "b3"), (0.08, "show", "ring"),
              (0.14, "show", "a1"), (0.15, "show", "a2"), (0.34, "side", "acre", "b"), (0.36, "fade", "ring", 0), (0.38, "fade", "a1", 0), (0.38, "fade", "a2", 0),
              (0.42, "show", "ar_s"), (0.50, "move", "b1", 34.840, 32.270), (0.50, "move", "b2", 34.860, 32.240), (0.50, "move", "b3", 34.880, 32.300),
              (0.56, "show", "arsuf_l"), (0.62, "show", "ar_a"), (0.76, "show", "ar_r"), (0.80, "show", "quds"), (0.80, "show", "quds_l"),
              (0.86, "show", "c1"), (0.87, "show", "c2")]),
}


def plates(W=1920, H=1080):
    """Render each scene's close plate (cached) and return {scene: px(lon, lat)}.
    A tall frame (W < H) gets its own 1080x1920 plate 0.3 zoom level wider, so the
    symbols keep their size and the whole battlefield stays in view."""
    sys.path.insert(0, ROOT)
    import make_map
    out = {}
    for name, sc in SCENES.items():
        v = "_v" if W < H else ""
        f = os.path.join(ROOT, f"hf/assets/map/tac_{name}{v}.jpg")
        px = make_map.plate(sc["center"][0], sc["center"][1], sc["zoom"] - (0.3 if v else 0), W, H, out=None if os.path.exists(f) else f)
        out[name] = px
    return out


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;")


def tac_html(name, dur, px, W=1920, H=1080):
    sc = SCENES[name]
    cid = f"tac_{name}"
    v = "_v" if W < H else ""
    pts = []
    svg, tw = [], []

    def P(lon, lat):
        x, y = px(lon, lat)
        pts.append((x, y))
        return x, y

    for eid, e in sc["els"].items():
        kind = e[0]
        if kind == "unit":
            x, y = P(e[1], e[2]); f, s = COL[e[3]]
            svg.append(f'<g id="{eid}" class="el" transform="translate({x},{y})"><rect class="u" x="-26" y="-15" width="52" height="30" rx="3" fill="{f}" stroke="{s}" />'
                       f'<line x1="-26" y1="15" x2="26" y2="-15" stroke="{s}" stroke-width="2.5" opacity=".55" /></g>')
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
        elif kind == "walls":
            ps = [P(lon, lat) for lon, lat in e[1]]; f, s = COL[e[2]]
            d = "M" + " L".join(f"{x},{y}" for x, y in ps) + " Z"
            svg.append(f'<g id="{eid}" class="el"><path class="fill" d="{d}" fill="{f}" fill-opacity=".22" stroke="{f}" stroke-width="8" stroke-linejoin="round" />'
                       + "".join(f'<rect class="fill" x="{x-9}" y="{y-9}" width="18" height="18" fill="{f}" stroke="{s}" stroke-width="2" />' for x, y in ps) + '</g>')
        elif kind == "arrow":
            ps = [P(lon, lat) for lon, lat in e[1]]; f, s = COL[e[2]]
            (x0, y0), (x1, y1), (x2, y2) = ps
            ang = math.degrees(math.atan2(y2 - y1, x2 - x1))
            svg.append(f'<g id="{eid}" class="el arrow"><path class="ar-p" pathLength="100" d="M{x0},{y0} Q{x1},{y1} {x2},{y2}" fill="none" stroke="{s}" stroke-width="16" stroke-linecap="round" opacity=".55" />'
                       f'<path class="ar-p" pathLength="100" d="M{x0},{y0} Q{x1},{y1} {x2},{y2}" fill="none" stroke="{f}" stroke-width="10" stroke-linecap="round" />'
                       f'<g class="ar-h" transform="translate({x2},{y2}) rotate({round(ang,1)})"><path d="M10,0 L-22,-18 L-14,0 L-22,18 Z" fill="{f}" stroke="{s}" stroke-width="2.5" /></g></g>')

    for i, x in enumerate(svg):
        m = 'class="el" transform="'
        if m in x:
            j = x.index('>', x.index(m)) + 1
            svg[i] = x[:j] + '<g class="in">' + x[j:] + '</g>'
    T = lambda at: round(0.4 + at * (dur - 1.6), 3)
    for a in sc["acts"]:
        at, act, eid = a[0], a[1], a[2]
        t = T(at); kind = sc["els"][eid][0]
        if act == "show":
            if kind == "arrow":
                tw.append(f'tl.set("#{eid}", {{opacity:1}}, {t}); tl.fromTo("#{eid} .ar-p", {{strokeDashoffset:100}}, {{strokeDashoffset:0, duration:1.1, ease:"power1.inOut"}}, {t});'
                          f' tl.fromTo("#{eid} .ar-h", {{opacity:0}}, {{opacity:1, duration:0.25}}, {round(t + 0.95, 3)});')
            elif kind == "ring":
                tw.append(f'tl.set("#{eid}", {{opacity:1}}, {t}); tl.fromTo("#{eid} .in", {{opacity:0, scale:1.6, transformOrigin:"50% 50%"}}, {{opacity:1, scale:1, duration:0.9, ease:"power2.out"}}, {t});'
                          f' tl.to("#{eid} .ring-c", {{rotation:40, transformOrigin:"50% 50%", duration:{round(max(1, dur - t), 2)}, ease:"none"}}, {t});')
            elif kind in ("label", "walls"):
                tw.append(f'tl.fromTo("#{eid}", {{opacity:0}}, {{opacity:1, duration:0.6}}, {t});')
            else:
                tw.append(f'tl.set("#{eid}", {{opacity:1}}, {t}); tl.fromTo("#{eid} .in", {{scale:0, transformOrigin:"50% 50%"}}, {{scale:1, duration:0.45, ease:"back.out(2)"}}, {t});')
        elif act == "move":
            x, y = px(a[3], a[4])
            tw.append(f'tl.to("#{eid}", {{x:{x}, y:{y}, duration:1.6, ease:"power2.inOut"}}, {t});')
        elif act == "fade":
            tw.append(f'tl.to("#{eid}", {{opacity:{a[3]}, duration:0.8}}, {t});')
        elif act == "side":
            f, s = COL[a[3]]
            tw.append(f'tl.to("#{eid} .fill", {{attr:{{fill:"{f}", stroke:"{s if kind == "castle" else f}"}}, duration:0.8}}, {t});')
        elif act == "fall":
            tw.append(f'tl.to("#{eid} .pole", {{rotation:80, transformOrigin:"5% 100%", duration:0.9, ease:"power2.in"}}, {t}); tl.to("#{eid}", {{opacity:0.3, duration:0.6}}, {round(t + 0.6, 3)});')

    # camera: plate scaled to fill H, centred on the action; slow push-in
    cx = sum(p[0] for p in pts) / len(pts); cy = sum(p[1] for p in pts) / len(pts)
    pw, ph = W, H
    def off(s):
        ox = min(0, max(W - pw * s, W / 2 - cx * s)); oy = min(0, max(H - ph * s, (H * 0.43 if v else H / 2) - cy * s))
        return round(ox, 1), round(oy, 1)
    o0, o1 = off(1.0), off(1.07)
    fa, fb = COL["a"][0], COL["b"][0]
    vert = W < H
    leg_pos = "left: 60px; top: 300px;" if vert else "left: 50px; top: 46px;"
    tit_pos = "right: 60px; top: 170px;" if vert else "right: 60px; top: 40px;"
    return f"""<template>
  <style>
    @font-face {{ font-family: "Amiri"; src: url("assets/fonts/Amiri-Bold.ttf"); font-weight: 700; }}
    #root {{ position: absolute; inset: 0; overflow: hidden; background: #0d0904; }}
    #tc {{ position: absolute; left: 0; top: 0; width: {pw}px; height: {ph}px; transform-origin: 0 0; }}
    #tc img, #tc svg {{ position: absolute; left: 0; top: 0; width: {pw}px; height: {ph}px; }}
    #tc img {{ filter: sepia(.5) saturate(.75) contrast(1.05) brightness(.92) blur(1.4px); }}
    #tc svg {{ overflow: visible; }}
    .el {{ opacity: 0; }}
    .tl {{ font-family: "Amiri", serif; font-weight: 700; font-size: 34px; fill: #f3e9d2; paint-order: stroke; stroke: rgba(20,12,4,.92); stroke-width: 9px; stroke-linejoin: round; }}
    .ar-p {{ stroke-dasharray: 100 100; }}
    #grade {{ position: absolute; inset: 0; background: radial-gradient(ellipse 80% 75% at 50% 50%, rgba(0,0,0,0) 45%, rgba(10,6,2,.6) 100%), rgba(30,18,4,.22); }}
    #leg {{ position: absolute; {leg_pos} direction: rtl; background: rgba(13,9,4,.72); border: 1px solid rgba(226,184,92,.5); border-radius: 6px; padding: 14px 20px;
      font-family: "Amiri", serif; font-weight: 700; font-size: 30px; color: #f3e9d2; display: flex; flex-direction: column; gap: 8px; }}
    #leg i {{ display: inline-block; width: 30px; height: 18px; margin-left: 12px; border: 2px solid #111; vertical-align: middle; }}
    #tit {{ position: absolute; {tit_pos} direction: rtl; text-align: right; font-family: "Amiri", serif; font-weight: 700; color: #f3e9d2; font-size: 54px; text-shadow: 0 2px 16px rgba(0,0,0,.85); }}
    #tit span {{ color: #f2c65e; font-size: 40px; margin-right: 14px; }}
    #cr {{ position: absolute; left: 40px; bottom: 26px; font: 15px/1 "Inter", sans-serif; color: rgba(243,233,210,.8); background: rgba(10,6,2,.55); padding: 6px 10px; border-radius: 4px; direction: ltr; }}
  </style>
  <div id="root" data-composition-id="{cid}" data-width="{W}" data-height="{H}">
    <div id="tc">
      <img src="assets/map/tac_{name}{v}.jpg" alt="" />
      <svg viewBox="0 0 {W} {H}" preserveAspectRatio="none">
        {chr(10).join('        ' + x for x in svg).lstrip()}
      </svg>
    </div>
    <div id="grade" data-layout-ignore></div>
    <div id="tit">{esc(sc["title"])}<span>{esc(sc["year"])}</span></div>
    <div id="leg"><div><i style="background:{fa}"></i>{esc(sc["legend"][0])}</div><div><i style="background:{fb}"></i>{esc(sc["legend"][1])}</div></div>
    <div id="cr" data-layout-ignore>Imagery: Esri, Maxar, Earthstar Geographics</div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    gsap.set("#tc", {{ x: {o0[0]}, y: {o0[1]}, scale: 1 }});
    tl.fromTo("#root", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.6 }}, 0);
    tl.to("#tc", {{ x: {o1[0]}, y: {o1[1]}, scale: 1.07, duration: {dur}, ease: "none" }}, 0);
    tl.fromTo("#tit, #leg", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.6 }}, 0.3);
    {chr(10).join('    ' + x for x in tw).lstrip()}
    tl.set({{}}, {{}}, {dur});
    window.__timelines["{cid}"] = tl;
  </script>
</template>
"""
