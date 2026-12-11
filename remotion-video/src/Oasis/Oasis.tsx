import React from "react";
import { AbsoluteFill, Easing, interpolate, random, staticFile, useCurrentFrame } from "remotion";
import { Audio } from "@remotion/media";
import "../WolfTale/fonts";
import { ALL_WORDS, at, FPS, END } from "./timing";
import { Bunches, Camel, Man, P, Palm, Rock, Room } from "./Art";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ease = Easing.bezier(0.65, 0, 0.35, 1);
const pop = Easing.bezier(0.34, 1.56, 0.64, 1);
/** 0..1 between seconds a and b. */
const k = (t: number, a: number, b: number, e = ease) => interpolate(t, [a, b], [0, 1], { ...clamp, easing: e });

type Key = [number, number, number, number]; // t, x, y, zoom (camera) or t, x, y, flip (man)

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

const ROW = [450, 610, 770, 930];
const ROW_Y = 1530;
const MOTHER = { x: 720, y: 1010 };
const WELL = { x: 300, y: 1080 };

export const Oasis: React.FC = () => {
  const fr = useCurrentFrame();
  const t = fr / FPS;

  // ---- camera ----
  const cam = track(
    [
      [0, 700, 1000, 1.7],
      [at(1, "فتحفر") - 0.6, 330, 1060, 1.9],
      [at(2, "فتربط"), 260, 1150, 1.45],
      [at(3, "فتحفر") - 0.3, 560, 1300, 1.2],
      [at(4, "وتغرسها") - 0.3, 690, 1420, 1.45],
      [at(4, "وبعد") - 0.2, 640, 1260, 1.1],
      [at(5, "فتقطع") - 0.3, 860, 1360, 1.25],
      [at(6, "فتطلع") - 0.3, 470, 1250, 1.45],
      [at(7, "الطيور") - 0.4, 660, 1200, 1.2],
      [at(8, "تنشر") - 0.3, 480, 1730, 1.45],
      [at(9, "مبروك") - 0.2, 580, 1360, 0.95],
    ],
    t,
    1.1,
  );
  const [cx, cy, z] = cam;
  const world = `translate(${540 - cx * z} ${1220 - cy * z}) scale(${z})`;

  // ---- the man ----
  const manKeys: Key[] = [
    [0, 610, 1050, 1],
    [at(1, "فتحفر") - 1.2, 395, 1105, 1],
    [at(3, "فتحفر") - 0.6, 380, 1330, 0],
    [at(3, "وتسوي") - 0.8, 600, 1575, 0],
    [at(4, "وتاخذ") - 0.4, 680, 1070, 0],
    [at(4, "وتغرسها") - 0.6, 520, 1585, 0],
    [at(5, "فتقطع") - 0.8, 960, 1620, 0],
    [at(6, "فتطلع") - 0.6, 430, ROW_Y + 10, 0],
    [at(6, "فتطلع") + 0.6, 430, 1200, 0],
    [at(7, "والتمر") + 0.4, 430, ROW_Y + 10, 0],
    [at(7, "فتغطي") - 0.4, 600, 1585, 0],
    [at(8, "تنشر") - 0.6, 640, 1770, 0],
    [at(8, "وتكنزه") - 0.6, 360, 1815, 1],
    [at(9, "مبروك") - 0.4, 560, 1700, 0],
  ];
  const [mx, my, mflip] = track(manKeys, t, 0.9);
  const [px, py] = track(manKeys, t - 1 / FPS, 0.9);
  const moving = Math.hypot(mx - px, my - py) > 0.4;
  const climbing = t > at(6, "فتطلع") - 0.1 && t < at(7, "والتمر") + 1.4 && mx < 440;
  const digging = (t > at(1, "فتحفر") && t < at(2, "المشكلة")) || (t > at(3, "فتحفر") && t < at(3, "طيب") + 9.5);
  const pulling = t > at(2, "تسحب") && t < at(2, "فتربط");
  const planting = t > at(4, "وتغرسها") && t < at(4, "وبعد");
  const arm = digging ? -40 + 50 * Math.abs(Math.sin(t * 5)) : pulling ? -150 + 60 * Math.abs(Math.sin(t * 3)) : climbing ? -160 : planting ? 30 * Math.abs(Math.sin(t * 4)) : moving ? 18 * Math.sin(t * 9) : 6;
  const bob = moving && !climbing ? -Math.abs(Math.sin(t * 9)) * 6 : 0;

  // ---- growth and builds ----
  const grow = k(t, at(4, "وبعد"), at(4, "وبعد") + 1.6);
  const motherG = 0.06 + 0.94 * grow;
  const holeD = k(t, at(1, "فتحفر"), at(1, "بير") + 0.4);
  const ring = k(t, at(1, "بير"), at(1, "بير") + 0.4, pop);
  const water = k(t, at(1, "الماي") - 0.2, at(1, "الماي") + 0.5);
  const frame = k(t, at(2, "بكرة"), at(2, "بكرة") + 0.45, pop);
  const camelIn = k(t, at(2, "جمل") - 0.2, at(2, "جمل") + 0.5);
  const walkU = t > at(2, "يمشي") ? (1 - Math.cos((t - at(2, "يمشي")) * 0.9)) / 2 : 0;
  const camel = { x: 200 - 120 * walkU, y: 1260 + 150 * walkU };
  const camelDir = Math.sin((t - at(2, "يمشي")) * 0.9) >= 0;
  const dig = k(t, at(3, "فتحفر"), at(3, "البير") + 0.6, Easing.linear);
  const basins = k(t, at(3, "حوض") - 0.2, at(3, "حوض") + 0.3, pop);
  const flow = k(t, at(3, "والماي"), at(3, "والماي") + 1.6, Easing.linear);
  const storm = Math.min(k(t, at(5, "هبت") - 0.2, at(5, "عاصفة") + 0.3), 1 - k(t, at(6, "النخل") - 0.6, at(6, "النخل") + 0.4));
  const buried = Math.min(k(t, at(5, "ودفنت"), at(5, "ودفنت") + 0.6), 1 - k(t, at(5, "والرمل"), at(5, "والرمل") + 0.8));
  const fenceUp = (i: number) => k(t, at(5, "حاجز") - 0.1 + i * 0.09, at(5, "حاجز") + i * 0.09 + 0.25, pop);
  const fenceDone = k(t, at(5, "والرمل") - 0.2, at(5, "والرمل") + 0.2);
  const bunches = k(t, at(6, "عذوق") - 0.1, at(6, "عذوق") + 0.4);
  const ripe = k(t, at(7, "يستوي"), at(7, "يستوي") + 1.0);
  const bag = (i: number) => k(t, at(7, "بأكياس") - 0.3 + i * 0.12, at(7, "بأكياس") + i * 0.12);
  const sparks = t > at(6, "وتحطه") - 0.1 && t < at(6, "وتحطه") + 2.0;
  const mat = k(t, at(8, "تنشر"), at(8, "تنشر") + 0.4, pop);
  const room = k(t, at(8, "غرفة") - 0.2, at(8, "غرفة") + 0.3, pop);
  const dibs = k(t, at(8, "والدبس"), at(8, "والدبس") + 1.4, Easing.linear);
  const sway = 3 * Math.sin(t * 1.3) + storm * 12 * Math.sin(t * 7);

  const rowG = (i: number) => {
    const plant = k(t, at(4, "وتغرسها") + i * 0.22, at(4, "وتغرسها") + i * 0.22 + 0.35, pop);
    return { o: plant, g: 0.9 * grow + 0.02, s: 0.7 + 0.3 * plant };
  };

  // birds
  const birdsIn = k(t, at(7, "الطيور") - 0.3, at(7, "الطيور") + 0.8);
  const birdsOut = k(t, at(7, "والطير"), at(7, "والطير") + 1.2, Easing.in(Easing.quad));
  const birds = [0, 1, 2, 3, 4].map((i) => {
    const tx = ROW[i % 4] + (i > 3 ? 40 : 0), ty = ROW_Y - 380 - 10;
    const sx = -200 - i * 60, sy = 900 + i * 30;
    const x = sx + (tx - sx) * birdsIn + birdsOut * (1500 + i * 80);
    const y = sy + (ty - sy) * birdsIn - birdsOut * (500 + i * 40) + (birdsIn > 0.99 && birdsOut === 0 ? Math.sin(t * 12 + i) * 4 : 0);
    return { x, y, flap: Math.sin(t * 22 + i) };
  });

  return (
    <AbsoluteFill style={{ background: "#9fd3ee" }}>
      <svg width={1080} height={1920} style={{ position: "absolute" }}>
        <defs>
          <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#7cc3ea" />
            <stop offset="100%" stopColor="#d9eef7" />
          </linearGradient>
        </defs>
        <g transform={world}>
          {/* sky and far mountains */}
          <rect x={-1600} y={-900} width={4300} height={1500} fill="url(#sky)" />
          <circle cx={900} cy={250} r={70} fill="#fff6c9" opacity={0.95} />
          <circle cx={900} cy={250} r={110} fill="#fff6c9" opacity={0.25 + 0.15 * k(t, at(1, "والشمس"), at(1, "والشمس") + 0.5)} />
          <polygon points="-1600,600 -1100,420 -800,560 -500,380 -300,520 -60,340 200,520 420,360 640,540 860,330 1120,520 1350,380 1700,520 2100,380 2700,600" fill="#c9a888" />
          <polygon points="-60,340 200,520 -60,600" fill="#b39274" />
          <polygon points="860,330 1120,520 860,600" fill="#b39274" />
          {/* ground */}
          <rect x={-1600} y={560} width={4300} height={2600} fill={P.sand} />
          <path d="M-800 640 Q 0 590 600 650 T 1900 630 L1900 700 L-800 700 Z" fill={P.sandLight} />
          {Array.from({ length: 26 }).map((_, i) => (
            <ellipse key={i} cx={-300 + random(`gx${i}`) * 1700} cy={700 + random(`gy${i}`) * 1300} rx={14 + random(`gr${i}`) * 20} ry={5} fill={P.sandDark} opacity={0.5} />
          ))}
          {Array.from({ length: 10 }).map((_, i) => (
            <g key={i} transform={`translate(${-200 + random(`bx${i}`) * 1500} ${700 + random(`by${i}`) * 300})`}>
              <polygon points="-14,0 0,-26 14,0" fill="#8aa255" />
              <polygon points="0,-26 14,0 0,0" fill="#6f8742" />
            </g>
          ))}

          <Rock x={850} y={980} s={1.25} />

          {/* channels: dug path, then water, then buried by sand */}
          <path id="ch" d={`M${WELL.x + 40} ${WELL.y + 30} L ${WELL.x + 40} ${ROW_Y + 30} L ${ROW[3]} ${ROW_Y + 30} M ${WELL.x + 60} ${WELL.y + 10} C 500 1110 600 1040 ${MOTHER.x - 10} ${MOTHER.y + 20}`}
            fill="none" stroke={P.sandDark} strokeWidth={22} strokeLinecap="round" pathLength={1} strokeDasharray={`${dig} 1`} />
          <path d={`M${WELL.x + 40} ${WELL.y + 30} L ${WELL.x + 40} ${ROW_Y + 30} L ${ROW[3]} ${ROW_Y + 30} M ${WELL.x + 60} ${WELL.y + 10} C 500 1110 600 1040 ${MOTHER.x - 10} ${MOTHER.y + 20}`}
            fill="none" stroke={P.water} strokeWidth={12} strokeLinecap="round" pathLength={1} strokeDasharray={`${flow} 1`} opacity={1 - buried} />
          {[...ROW.map((x) => ({ x, y: ROW_Y + 30 })), { x: MOTHER.x, y: MOTHER.y + 22 }].map((b, i) => (
            <g key={i} transform={`translate(${b.x} ${b.y}) scale(${basins})`}>
              <ellipse rx={58} ry={20} fill={P.sandDark} />
              <ellipse rx={46} ry={14} fill={P.water} opacity={flow > 0.9 ? 1 - buried : 0} />
            </g>
          ))}

          {/* the well */}
          <g transform={`translate(${WELL.x} ${WELL.y})`}>
            <ellipse rx={30 + 40 * holeD} ry={10 + 14 * holeD} fill="#5b4330" />
            <ellipse rx={24 + 30 * holeD} ry={7 + 10 * holeD} fill={P.water} opacity={water} />
            <g transform={`scale(${ring})`}>
              {Array.from({ length: 12 }).map((_, i) => {
                const a = (i / 12) * Math.PI * 2;
                return <ellipse key={i} cx={Math.cos(a) * 74} cy={Math.sin(a) * 26} rx={20} ry={13} fill={i % 2 ? "#b8aa98" : "#9d8f7d"} />;
              })}
            </g>
            {Array.from({ length: 4 }).map((_, i) => (
              <ellipse key={i} cx={-110 + i * 70} cy={60 + (i % 2) * 12} rx={30 * holeD} ry={12 * holeD} fill={P.sandDark} />
            ))}
            {/* hand bucket */}
            {pulling ? <g><line x1={60} y1={-40} x2={10} y2={-10 + 30 * Math.sin(t * 3)} stroke="#6b5136" strokeWidth={3} /><polygon points={`-6,${-6 + 30 * Math.sin(t * 3)} 26,${-6 + 30 * Math.sin(t * 3)} 22,${18 + 30 * Math.sin(t * 3)} -2,${18 + 30 * Math.sin(t * 3)}`} fill="#7a5a3a" /></g> : null}
            {/* pulley frame (السانية) */}
            <g transform={`scale(1 ${frame})`} opacity={frame > 0.02 ? 1 : 0}>
              <polygon points="-70,0 -56,0 -50,-150 -62,-150" fill={P.trunkDark} />
              <polygon points="56,0 70,0 62,-150 50,-150" fill={P.trunk} />
              <rect x={-66} y={-160} width={132} height={14} fill={P.trunk} />
              <circle cx={0} cy={-146} r={20} fill={P.trunkDark} stroke="#4a2f1a" strokeWidth={4} />
            </g>
            {frame > 0.5 ? <line x1={0} y1={-146} x2={0} y2={-20 + 40 * walkU} stroke="#5d4630" strokeWidth={4} /> : null}
            {frame > 0.5 ? <polygon points={`-16,${-26 + 40 * walkU} 16,${-26 + 40 * walkU} 12,${-2 + 40 * walkU} -12,${-2 + 40 * walkU}`} fill="#7a5a3a" /> : null}
          </g>
          {/* camel and rope */}
          {camelIn > 0 ? <line x1={WELL.x} y1={WELL.y - 146} x2={camel.x - 10} y2={camel.y - 110} stroke="#5d4630" strokeWidth={4} opacity={camelIn} /> : null}
          <Camel x={camel.x - 260 * (1 - camelIn)} y={camel.y} flip={!camelDir} phase={t * 6} o={camelIn} />

          {/* mother palm and the row */}
          <Palm x={MOTHER.x} y={MOTHER.y} g={motherG} sway={sway} />
          <Bunches x={MOTHER.x} y={MOTHER.y} h={40 + 360 * motherG} o={bunches} ripe={ripe} bag={bag(4)} />
          {ROW.map((x, i) => {
            const r = rowG(i);
            return (
              <g key={i} opacity={r.o}>
                <Palm x={x} y={ROW_Y} g={r.g} sway={sway + i} s={r.s} />
                <Bunches x={x} y={ROW_Y} h={(40 + 360 * r.g) * r.s} o={bunches} ripe={ripe} bag={bag(i)} />
              </g>
            );
          })}
          {sparks ? Array.from({ length: 16 }).map((_, i) => {
            const u = ((t - at(6, "وتحطه")) * 0.8 + i / 16) % 1;
            return <circle key={i} cx={ROW[i % 4] + Math.sin(i * 3 + t * 2) * 40} cy={ROW_Y - 380 - u * 60} r={5 * (1 - u)} fill="#fff3a8" opacity={1 - u} />;
          }) : null}

          {/* frond fence */}
          {Array.from({ length: 14 }).map((_, i) => {
            const u = fenceUp(i);
            const y = 1060 + i * 50;
            return (
              <g key={i} transform={`translate(${1030 + (i % 2) * 8} ${y}) scale(1 ${u})`} opacity={u > 0.02 ? 1 : 0}>
                <polygon points="-6,0 6,0 3,-150 -3,-150" fill={P.frond} />
                {Array.from({ length: 6 }).map((_, j) => <line key={j} x1={0} y1={-20 - j * 22} x2={-26} y2={-34 - j * 22} stroke="#8c6a3c" strokeWidth={4} />)}
              </g>
            );
          })}

          {/* mat of drying dates and the store room */}
          <g transform={`translate(700 1800) scale(${mat})`}>
            <polygon points="-150,-40 150,-40 170,40 -170,40" fill="#cdb27a" />
            {Array.from({ length: 40 }).map((_, i) => <ellipse key={i} cx={-140 + (i % 10) * 31} cy={-26 + Math.floor(i / 10) * 18} rx={9} ry={6} fill={P.date} />)}
          </g>
          <Room x={250} y={1850} o={room} s={0.9 * (0.6 + 0.4 * room)} />
          <path d="M250 1852 Q 320 1870 420 1866" fill="none" stroke="#5a2a10" strokeWidth={10} strokeLinecap="round" pathLength={1} strokeDasharray={`${dibs} 1`} />

          {/* the man */}
          <Man x={mx} y={my} flip={mflip > 0.5} bob={bob} arm={arm} tool={digging ? "shovel" : "none"} s={0.9} />

          {/* birds */}
          {birdsIn > 0 && birdsOut < 1 ? birds.map((b, i) => (
            <g key={i} transform={`translate(${b.x} ${b.y})`}>
              <polygon points={`-16,0 0,-6 16,0 0,4`} fill="#4a4a52" />
              <polygon points={`-4,-2 -20,${-14 * b.flap} 0,-4`} fill="#33333a" />
              <polygon points={`4,-2 20,${-14 * b.flap} 0,-4`} fill="#33333a" />
            </g>
          )) : null}

          {/* sandstorm: everywhere, then held back by the fence */}
          {storm > 0 ? (
            <g opacity={storm}>
              <rect x={fenceDone > 0 ? 1040 : -800} y={-400} width={2700} height={2600} fill="#d9a35a" opacity={0.55} />
              {Array.from({ length: 70 }).map((_, i) => {
                const lane = random(`sy${i}`) * 1900;
                const sp = 500 + random(`ss${i}`) * 700;
                let x = 1600 - (((t * sp) + random(`sx${i}`) * 2400) % 2400);
                if (fenceDone > 0 && x < 1045) x = 1045 + (x % 60 + 60) % 60;
                return <line key={i} x1={x} y1={lane} x2={x + 60} y2={lane - 6} stroke="#f2d39a" strokeWidth={4} opacity={0.8} />;
              })}
            </g>
          ) : null}
        </g>
      </svg>

      <Captions t={t} />
      <EndCard t={t} />
      <Audio name="Mix" src={staticFile("oasis/mix.wav")} />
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
  const since = t - c.s;
  const sc = interpolate(since, [0, 0.12], [0.86, 1], clamp);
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
      <div style={{ position: "absolute", top: 500, width: 1080, textAlign: "center", transform: `scale(${a})` }}>
        <span style={{ fontFamily: "Lalezar", fontSize: 96, color: "#fff", background: "#2f7d3a", padding: "10px 46px", borderRadius: 30, boxShadow: "0 10px 0 #1d5426" }}>واحة من الصفر</span>
      </div>
      <div style={{ position: "absolute", top: 660, width: 1080, textAlign: "center", transform: `scale(${q})` }}>
        <span style={{ fontFamily: "Cairo", fontWeight: 700, fontSize: 52, color: "#1b1b1b", background: "#fff", padding: "14px 40px", borderRadius: 26, direction: "rtl", display: "inline-block" }}>وش أصعب خطوة؟ اكتبها بالتعليقات</span>
      </div>
    </AbsoluteFill>
  );
};
