import React from "react";
import { AbsoluteFill, Easing, interpolate, random, staticFile, useCurrentFrame } from "remotion";
import { Audio } from "@remotion/media";
import "../WolfTale/fonts";
import { ALL_WORDS, at, FPS, END } from "./timing";
import { Dog, Fire, Hill, Hut, Hyena as HyenaArt, Lantern, Man, N, Pen, Sheep, Stone, ThornGate } from "./Art";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ease = Easing.bezier(0.65, 0, 0.35, 1);
const pop = Easing.bezier(0.34, 1.56, 0.64, 1);
const k = (t: number, a: number, b: number, e = ease) => interpolate(t, [a, b], [0, 1], { ...clamp, easing: e });

type Key = [number, number, number, number]; // t, x, y, zoom (camera) or t, x, y, flip

/** Hold each key, then glide to the next over `dur` seconds. */
const track = (keys: Key[], t: number, dur: number) => {
  let v = keys[0].slice(1) as number[];
  for (let i = 1; i < keys.length; i++) {
    const u = k(t, keys[i][0], keys[i][0] + dur);
    if (u <= 0) break;
    v = v.map((x, j) => x + (keys[i][j + 1] - x) * u);
  }
  return v;
};
const moved = (keys: Key[], t: number, dur: number) => {
  const [x, y] = track(keys, t, dur), [px, py] = track(keys, t - 1 / FPS, dur);
  return Math.hypot(x - px, y - py) > 0.4;
};

// ---- the yard ----
const PEN = { cx: 600, cy: 1420, rx: 300, ry: 115 };
const GATE = { x: 600, y: PEN.cy + PEN.ry };
const FIRE = { x: 470, y: GATE.y + 70 };
const POLE = { x: 760, y: GATE.y + 60 };
const HUT = { x: 1080, y: 1330 };
const GRAVE = { x: 1180, y: 1640 };
const HILL = { x: 150, y: 930 };
// ten sheep, the last one is taken on the first night
const FLOCK: [number, number, boolean][] = [
  [470, 1360, false], [590, 1350, true], [710, 1365, false],
  [420, 1440, true], [540, 1430, false], [660, 1445, true], [780, 1430, false],
  [500, 1500, false], [640, 1505, true], [330, 1470, false],
];

export const HyenaShort: React.FC = () => {
  const fr = useCurrentFrame();
  const t = fr / FPS;

  // ---- camera ----
  const [cx, cy, z] = track(
    [
      [0, 520, 1430, 1.3],
      [at(1, "صوت") - 0.3, 260, 1000, 1.4],
      [at(1, "خطف") - 0.4, 420, 1400, 1.35],
      [at(2, "فتجمع") - 0.4, 600, 1420, 1.25],
      [at(3, "يحفر") - 0.6, 330, 1400, 1.7],
      [at(4, "لأنه") - 0.3, 520, 1450, 0.82],
      [at(4, "تدفنها") - 0.3, 1020, 1560, 1.2],
      [at(5, "والضبع") - 0.3, 260, 1500, 1.2],
      [at(5, "فتشب") - 0.4, 560, 1560, 1.2],
      [at(5, "ويشوف") - 0.3, 330, 1480, 0.95],
      [at(6, "فتربي") - 0.3, 620, 1480, 1.45],
      [at(7, "فتبني") - 0.3, 880, 1430, 0.95],
      [at(8, "ويقولون") - 0.2, 380, 1470, 1.3],
      [at(8, "الضبع", 2) - 0.2, 380, 1470, 1.3],
      [at(9, "مبروك") - 0.2, 720, 1460, 0.72],
    ],
    t,
    1.0,
  );
  const Z = z * 1.45;
  const world = `translate(${540 - cx * Z} ${1120 - cy * Z}) scale(${Z})`;

  // ---- the man ----
  const manKeys: Key[] = [
    [0, 980, 1420, 1],
    [at(2, "فتجمع") - 0.6, 260, 1560, 0],
    [at(2, "وتبني") - 0.2, 300, 1420, 0],
    [at(2, "وتسكره") - 0.4, 690, GATE.y + 30, 1],
    [at(3, "فتدفن") - 0.8, 400, 1480, 1],
    [at(4, "فأي") - 0.2, 900, 1560, 0],
    [at(4, "تدفنها") + 0.2, GRAVE.x - 80, GRAVE.y, 0],
    [at(5, "فتشب") - 0.8, FIRE.x + 70, FIRE.y, 1],
    [at(5, "وتعلق") - 0.4, POLE.x - 50, POLE.y, 0],
    [at(6, "فتربي") - 0.6, 860, 1560, 1],
    [at(7, "فتبني") - 0.4, HUT.x - 140, HUT.y + 40, 0],
    [at(7, "وتنام") - 0.2, HUT.x, HUT.y + 30, 0],
    [at(7, "تقوم") - 0.2, HUT.x - 120, HUT.y + 60, 1],
    [at(8, "لا") - 0.4, 520, 1600, 1],
    [at(9, "مبروك") - 0.2, 740, 1620, 1],
  ];
  const [mx, my, mflip] = track(manKeys, t, 0.9);
  const walking = moved(manKeys, t, 0.9);
  const inHut = t > at(7, "وتنام") + 0.7 && t < at(7, "تقوم");
  const carrying = (t > at(2, "فتجمع") && t < at(2, "وتسكره")) || (t > at(3, "فتدفن") - 0.6 && t < at(3, "والحفر"));
  const shouting = t > at(8, "واقف") - 0.3 && t < at(9, "مبروك");

  // ---- the hyena ----
  const hyKeys: Key[] = [
    [0, -300, 1200, 0],
    [at(1, "صوت") - 0.2, HILL.x, HILL.y - 66, 0],
    [at(1, "خطف") - 0.1, 300, 1470, 0],
    [at(1, "خروف") + 0.2, -350, 1380, 1],
    [at(3, "الضبع") - 0.4, 200, 1395, 0],
    [at(3, "والحفر") + 0.2, -320, 1390, 1],
    [at(4, "لأنه") - 0.3, 40, 1330, 0],
    [at(4, "تدفنها") + 1.0, -360, 1330, 1],
    [at(5, "والضبع") - 0.2, 0, 1500, 0],
    [at(5, "ويتردد") - 0.2, -380, 1480, 1],
    [at(8, "ويقولون") - 0.2, 120, 1560, 0],
    [at(8, "ويهرب") - 0.1, -420, 1520, 1],
    [at(9, "والضبع") - 0.2, HILL.x - 40, HILL.y - 66, 1],
  ];
  const [hx, hy, hflip] = track(hyKeys, t, 1.1);
  const hyMoving = moved(hyKeys, t, 1.1);
  const hyDig = t > at(3, "يحفر") && t < at(3, "والحفر") + 0.2;
  const stolen = k(t, at(1, "خطف") + 0.5, at(1, "خطف") + 0.6);

  // ---- builds ----
  const wall = k(t, at(2, "وتبني"), at(2, "وتسكره") - 0.2);
  const gate = k(t, at(2, "بباب"), at(2, "بباب") + 0.5, pop);
  const footing = k(t, at(3, "فتدفن"), at(3, "والحفر") - 0.2);
  const dead = k(t, at(4, "فأي") - 0.2, at(4, "فأي") + 0.3);
  const dragged = k(t, at(4, "تدفنها") - 0.6, at(4, "تدفنها") + 0.6);
  const buried = k(t, at(4, "تدفنها") + 0.6, at(4, "وعميق") + 0.4);
  const scent = (t > at(4, "يشم") - 0.2 && t < at(4, "والريحة")) ? 1 - buried : 0;
  const fire = k(t, at(5, "نار") - 0.1, at(5, "نار") + 0.7) * (1 - k(t, at(6, "تطفى") - 0.2, at(6, "تطفى") + 1.2));
  const lit = k(t, at(5, "فانوس"), at(5, "فانوس") + 0.4) * (1 - k(t, at(6, "تطفى"), at(6, "تطفى") + 1.0));
  const relit = k(t, at(9, "مبروك"), at(9, "مبروك") + 0.6);
  const dogIn = k(t, at(6, "كلب") - 0.1, at(6, "كلب") + 0.4, pop);
  const dogGrow = k(t, at(6, "مع") - 0.2, at(6, "يحسبها"));
  const hut = k(t, at(7, "عشة") - 0.3, at(7, "عشة") + 0.8, pop);
  const bark = (t > at(7, "ينبح") && t < at(7, "تقوم") + 0.4) || (t > at(8, "ويهرب") - 1.2 && t < at(8, "ويهرب") + 0.8) ? Math.abs(Math.sin(t * 12)) : 0;
  const night = 1;

  return (
    <AbsoluteFill style={{ background: N.sky }}>
      <svg width={1080} height={1920} viewBox="0 0 1080 1920">
        <defs>
          <linearGradient id="hsky" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor="#0b1228" />
            <stop offset="1" stopColor={N.skyLow} />
          </linearGradient>
          <radialGradient id="glow">
            <stop offset="0" stopColor="#ffd27a" stopOpacity="0.35" />
            <stop offset="1" stopColor="#ffd27a" stopOpacity="0" />
          </radialGradient>
        </defs>
        <g transform={world}>
          {/* sky, stars, moon */}
          <rect x={-1600} y={-600} width={4300} height={1540} fill="url(#hsky)" />
          {Array.from({ length: 140 }).map((_, i) => (
            <circle key={i} cx={-900 + random(`sx${i}`) * 3000} cy={-500 + random(`sy${i}`) * 1350} r={1 + random(`sr${i}`) * 2.2} fill="#fff" opacity={0.35 + 0.5 * Math.abs(Math.sin(t * (0.6 + random(`st${i}`)) + i))} />
          ))}
          <circle cx={980} cy={420} r={70} fill={N.moon} />
          <circle cx={905} cy={505} r={62} fill="#0e1630" opacity={0.0} />
          <circle cx={980} cy={420} r={160} fill={N.moon} opacity={0.06} />
          {/* far dunes and the hill */}
          <Hill x={-500} y={960} w={1500} h={130} fill="#2a2a36" />
          <Hill x={1200} y={960} w={1700} h={160} fill="#2a2a36" />
          <Hill x={HILL.x} y={960} w={900} h={100} fill="#5a5266" />
          {/* ground */}
          <rect x={-1600} y={930} width={4300} height={2600} fill={N.sand} />
          <rect x={-1600} y={930} width={4300} height={40} fill={N.sandDark} opacity={0.6} />
          {Array.from({ length: 50 }).map((_, i) => (
            <ellipse key={i} cx={-600 + random(`gx${i}`) * 2400} cy={1000 + random(`gy${i}`) * 1000} rx={20 + random(`gr${i}`) * 60} ry={4 + random(`gr${i}`) * 6} fill={i % 2 ? N.sandDark : N.sandLight} opacity={0.35} />
          ))}

          {/* moonlight glow around the yard */}
          

          {/* buried stones under the wall: a cut-away trench on the left */}
          {footing > 0 || hyDig ? (
            <g>
              <rect x={PEN.cx - PEN.rx - 50} y={PEN.cy - 30} width={110} height={110} fill="#3b3026" opacity={0.85} rx={10} />
              {[0, 1, 2, 3, 4, 5].map((i) => (
                <Stone key={i} x={PEN.cx - PEN.rx - 28 + (i % 3) * 36} y={PEN.cy + 70 - Math.floor(i / 3) * 34} s={0.9} o={k(footing, i / 6, (i + 1) / 6)} />
              ))}
            </g>
          ) : null}

          {/* back half of the pen wall */}
          <Pen {...PEN} h={wall} back gate={0} />

          {/* the dead ewe, then the grave */}
          {dead > 0 && dragged < 1 ? (
            <g transform={`translate(${880 + (GRAVE.x - 880) * dragged} ${1580 + (GRAVE.y - 1580) * dragged}) rotate(160)`} opacity={dead}>
              <Sheep x={0} y={0} s={0.9} />
            </g>
          ) : null}
          {buried > 0 ? (
            <g opacity={buried}>
              <ellipse cx={GRAVE.x} cy={GRAVE.y} rx={70} ry={20} fill={N.sandDark} />
              <polygon points={`${GRAVE.x - 64},${GRAVE.y} ${GRAVE.x + 64},${GRAVE.y} ${GRAVE.x + 30},${GRAVE.y - 26 * buried} ${GRAVE.x - 30},${GRAVE.y - 26 * buried}`} fill={N.sandLight} />
            </g>
          ) : null}
          {/* the smell drifting toward the hyena */}
          {scent > 0 ? Array.from({ length: 5 }).map((_, i) => {
            const u = ((t * 0.5 + i / 5) % 1);
            const x0 = 860 - u * 760, y0 = 1540 - u * 200;
            return <path key={i} d={`M${x0} ${y0} q 20 -20 40 0 t 40 0 t 40 0`} stroke="#b9e07a" strokeWidth={6} fill="none" opacity={scent * (1 - u) * 0.8} />;
          }) : null}

          {/* the flock */}
          {FLOCK.map(([x, y, f], i) => {
            const last = i === FLOCK.length - 1;
            if (last && stolen >= 1) return null;
            return <Sheep key={i} x={x} y={y} flip={f} phase={t * 2 + i} s={0.85} o={last ? 1 - stolen : 1} />;
          })}

          {/* the dog */}
          {dogIn > 0 ? <Dog x={GATE.x + 120} y={GATE.y + 20} flip phase={t * 6} s={(0.6 + 0.6 * dogGrow) * dogIn} bark={bark} sit={t > at(6, "ويحرسها")} /> : null}

          {/* front half of the pen wall and the thorn gate */}
          <Pen {...PEN} h={wall} gate={0.32} />
          <ThornGate x={GATE.x} y={GATE.y + 4} o={gate} w={170} />

          {/* the hyena: behind the man when far, digging by the wall */}
          <HyenaArt x={hx} y={hy} flip={hflip > 0.5} phase={hyMoving ? t * 9 : hyDig ? t * 6 : 0} s={hy < 1000 ? 0.75 : 1} dig={hyDig ? 1 : 0} />
          {hyDig ? Array.from({ length: 8 }).map((_, i) => {
            const u = (t * 2.2 + i / 8) % 1;
            return <circle key={i} cx={hx + 60 + u * 60} cy={hy - 30 - Math.sin(u * Math.PI) * 70} r={6} fill={N.sandLight} opacity={1 - u} />;
          }) : null}
          {/* the stolen sheep in its jaws */}
          {t > at(1, "خطف") + 0.5 && t < at(1, "خروف") + 1.5 ? <Sheep x={hx + (hflip > 0.5 ? -70 : 70)} y={hy - 30} flip s={0.6} /> : null}
          {/* eyes on the hill */}
          {t > at(1, "صوت") - 0.2 && t < at(1, "خطف") ? (
            <g opacity={0.6 + 0.4 * Math.sin(t * 5)}>
              <circle cx={hx + 50} cy={hy - 52} r={4} fill="#ffe27a" />
            </g>
          ) : null}

          {/* fire and lantern */}
          {t > at(5, "نار") - 0.2 ? <Fire x={FIRE.x} y={FIRE.y} t={t} size={Math.max(fire, relit)} s={0.9} /> : null}
          {t > at(5, "وتعلق") - 0.3 ? <Lantern x={POLE.x} y={POLE.y} lit={Math.max(lit, relit)} t={t} o={k(t, at(5, "وتعلق") - 0.3, at(5, "وتعلق") + 0.2)} /> : null}

          {/* hut */}
          {hut > 0 ? <Hut x={HUT.x} y={HUT.y} o={Math.min(1, hut)} s={0.6 + 0.4 * hut} /> : null}
          {inHut ? <text x={HUT.x + 40} y={HUT.y - 230} fontFamily="Lalezar" fontSize={54} fill="#fff" opacity={0.6 + 0.4 * Math.sin(t * 3)}>z z</text> : null}

          {/* the man */}
          {!inHut ? (
            <g>
              <Man x={mx} y={my} flip={mflip > 0.5} bob={walking ? -Math.abs(Math.sin(t * 9)) * 6 : 0} arm={shouting ? -150 + Math.sin(t * 14) * 12 : walking ? Math.sin(t * 9) * 26 : carrying ? -30 : 0} tool={carrying ? "stone" : t > at(4, "تدفنها") - 0.6 && t < at(4, "وعميق") + 0.4 ? "shovel" : "none"} s={0.95} />
              {shouting ? [0, 1, 2].map((i) => {
                const u = (t * 2 + i / 3) % 1;
                return <path key={i} d={`M${mx - 40 - u * 80} ${my - 170 - i * 18} q -14 18 0 36`} stroke="#fff" strokeWidth={6} fill="none" opacity={1 - u} />;
              }) : null}
            </g>
          ) : null}

          {/* bark marks */}
          {bark > 0.3 && dogIn > 0 ? <text x={GATE.x + 40} y={GATE.y - 70} fontFamily="Lalezar" fontSize={56} fill="#fff" stroke="#111" strokeWidth={8} paintOrder="stroke">!!</text> : null}

          {/* night tint */}
          <rect x={-1600} y={-600} width={4300} height={3800} fill="#0b1230" opacity={0.18 * night} />
          {fire > 0.05 || relit > 0.05 ? <circle cx={FIRE.x} cy={FIRE.y - 40} r={420} fill="url(#glow)" opacity={Math.max(fire, relit)} /> : null}
        </g>
      </svg>

      <Captions t={t} />
      <EndCard t={t} />
      <Audio name="Mix" src={staticFile("hyena/mix.wav")} />
    </AbsoluteFill>
  );
};

/* ---------- word-by-word captions, two or three words at a time ---------- */
const CHUNKS = (() => {
  const out: { s: number; words: typeof ALL_WORDS }[] = [];
  let cur: typeof ALL_WORDS = [];
  ALL_WORDS.forEach((w, i) => {
    const prev = ALL_WORDS[i - 1];
    if (cur.length && (cur.length >= 3 || w.part !== prev.part || /[،.؟]$/.test(prev.w))) { out.push({ s: cur[0].s, words: cur }); cur = []; }
    cur.push(w);
  });
  if (cur.length) out.push({ s: cur[0].s, words: cur });
  return out;
})();

const Captions: React.FC<{ t: number }> = ({ t }) => {
  let idx = -1;
  for (let i = 0; i < CHUNKS.length; i++) if (CHUNKS[i].s - 0.05 <= t) idx = i;
  if (idx < 0) return null;
  const c = CHUNKS[idx];
  const last = c.words[c.words.length - 1];
  if (t > last.e + 0.6) return null;
  const sc = interpolate(t - c.s, [0, 0.12], [0.86, 1], clamp);
  return (
    <div style={{ position: "absolute", top: 300, width: 1080, textAlign: "center", direction: "rtl", transform: `scale(${sc})` }}>
      {c.words.map((w, i) => (
        <span key={i} style={{ fontFamily: "Lalezar", fontSize: 118, lineHeight: 1.25, color: t >= w.s - 0.03 ? "#ffffff" : "#ffffff99", WebkitTextStroke: "16px #111", paintOrder: "stroke fill", margin: "0 12px", display: "inline-block", textShadow: "0 8px 0 rgba(0,0,0,0.35)" }}>
          {w.w.replace(/[،.]/g, "")}
        </span>
      ))}
    </div>
  );
};

const EndCard: React.FC<{ t: number }> = ({ t }) => {
  const a = k(t, at(9, "مبروك") + 0.1, at(9, "مبروك") + 0.5, pop);
  const q = k(t, at(9, "برأيك") - 0.1, at(9, "برأيك") + 0.4, pop);
  const out = 1 - k(t, END - 0.5, END);
  return (
    <AbsoluteFill style={{ opacity: out }}>
      <div style={{ position: "absolute", top: 520, width: 1080, textAlign: "center", transform: `scale(${a})` }}>
        <span style={{ fontFamily: "Lalezar", fontSize: 96, color: "#fff", background: "#a5552a", padding: "10px 46px", borderRadius: 30, boxShadow: "0 10px 0 #6e3519" }}>مراح ضد الضبع</span>
      </div>
      <div style={{ position: "absolute", top: 680, width: 1080, textAlign: "center", transform: `scale(${q})` }}>
        <span style={{ fontFamily: "Cairo", fontWeight: 700, fontSize: 52, color: "#1b1b1b", background: "#fff", padding: "14px 40px", borderRadius: 26, direction: "rtl", display: "inline-block" }}>وش أقوى حماية؟ اكتبها بالتعليقات</span>
      </div>
    </AbsoluteFill>
  );
};
