import React from "react";
import { AbsoluteFill, random, staticFile, useCurrentFrame } from "remotion";
import { Audio } from "@remotion/media";
import { ALL_WORDS, at, END, FPS } from "./timing";
import { Captions, Car, EndCard, k, Key, Man, moving, track } from "../Shorts/kit";

const S = { sky: "#f6c27a", skyTop: "#7fb6e0", sand: "#e7b86f", sandDark: "#cf9a52", sandLight: "#f3cf8e", far: "#e9a964" };
const CAR0 = { x: 520, y: 1470 };
const CAR1 = { x: 900, y: 1440 };

/** A dune crest from x0 to x1 peaking at h above y. */
const Dune: React.FC<{ x0: number; x1: number; y: number; h: number; fill: string; shade: string }> = ({ x0, x1, y, h, fill, shade }) => {
  const m = x0 + (x1 - x0) * 0.6;
  return (
    <g>
      <polygon points={`${x0},${y} ${m},${y - h} ${x1},${y}`} fill={fill} />
      <polygon points={`${m},${y - h} ${x1},${y} ${m + (x1 - m) * 0.2},${y}`} fill={shade} />
    </g>
  );
};

export const Sand: React.FC = () => {
  const t = useCurrentFrame() / FPS;

  const [cx, cy, z] = track(
    [
      [0, 560, 1380, 1.0],
      [at(1, "وفجأة") - 0.3, 520, 1430, 1.35],
      [at(2, "فتوقف") - 0.3, 500, 1420, 1.15],
      [at(3, "أول") - 0.2, 660, 1440, 1.6],
      [at(4, "فتحفر") - 0.3, 600, 1450, 1.45],
      [at(5, "وتمشي") - 0.3, 700, 1420, 1.0],
      [at(6, "لا") - 0.3, 900, 1380, 1.05],
      [at(6, "فتسوي") - 0.3, 760, 1440, 1.45],
      [at(7, "والماي") - 0.2, 720, 1440, 1.7],
      [at(8, "وإذا") - 0.2, 760, 1250, 0.9],
      [at(8, "وتفتح") - 0.3, 960, 1400, 1.3],
      [at(9, "مبروك") - 0.2, 800, 1380, 0.9],
    ],
    t,
    1.0,
  );
  const Z = z * 1.3;
  const world = `translate(${540 - cx * Z} ${1150 - cy * Z}) scale(${Z})`;

  // ---- the car ----
  const drive = k(t, at(5, "وتمشي"), at(5, "صلبة") + 0.4);
  const arrive = k(t, -1, at(1, "وفجأة"));
  const carX = CAR0.x - 700 * (1 - arrive) + (CAR1.x - CAR0.x) * drive;
  const carY = CAR0.y + (CAR1.y - CAR0.y) * drive;
  const stuck = t > at(1, "وقفت") && t < at(2, "فتوقف");
  const sink = 26 * k(t, at(1, "وقفت"), at(2, "فتوقف")) * (1 - drive);
  const spinRate = t < at(1, "وفجأة") ? 10 : stuck ? 16 : drive > 0 && drive < 1 ? 3 : 0;
  // integrate wheel spin piecewise so it never jumps
  const spin = (() => {
    let a = 0;
    for (let f = 0; f < t * FPS; f++) {
      const tt = f / FPS;
      const st = tt > at(1, "وقفت") && tt < at(2, "فتوقف");
      const dv = k(tt, at(5, "وتمشي"), at(5, "صلبة") + 0.4);
      a += (tt < at(1, "وفجأة") ? 10 : st ? 16 : dv > 0 && dv < 1 ? 3 : 0) / FPS;
    }
    return a;
  })();
  void spinRate;
  const hood = k(t, at(8, "وتفتح"), at(8, "وتفتح") + 0.6);

  // ---- the man ----
  const out = at(2, "وتنزل", 2);
  const manKeys: Key[] = [
    [0, CAR0.x - 20, CAR0.y, 0],
    [out - 0.2, CAR0.x - 20, CAR0.y + 60, 0],
    [at(3, "أول") - 0.4, CAR0.x + 150, CAR0.y + 60, 1],
    [at(4, "فتحفر") - 0.6, CAR0.x + 190, CAR0.y + 50, 1],
    [at(4, "كل") - 0.2, CAR0.x - 20, CAR0.y + 50, 1],
    [at(5, "وتمشي") - 0.6, CAR1.x - 200, CAR1.y + 40, 0],
    [at(6, "لا") - 0.4, CAR1.x - 200, CAR1.y + 40, 0],
    [at(6, "فتسوي") + 0.6, CAR1.x - 240, CAR1.y + 60, 0],
    [at(8, "تاخذ") - 0.4, CAR1.x - 260, CAR1.y + 60, 1],
    [at(8, "وتفتح") - 0.5, CAR1.x + 250, CAR1.y + 50, 1],
    [at(9, "مبروك") - 0.2, CAR1.x - 250, CAR1.y + 60, 0],
  ];
  const [mx, my, mflip] = track(manKeys, t, 0.9);
  const walking = moving(manKeys, t, 0.9);
  const visible = t > out - 0.3 && !(t > at(5, "وتمشي") - 0.3 && t < at(6, "لا") - 0.2);
  const inCar = t < out - 0.3;
  const deflate = t > at(3, "تنقص") - 0.1 && t < at(3, "لينة") + 0.6;
  const digging = t > at(4, "فتحفر") && t < at(4, "وتحط");
  const boards = k(t, at(4, "ألواح") - 0.2, at(4, "ألواح") + 0.3);
  const mat = k(t, at(4, "فرش") - 0.2, at(4, "فرش") + 0.3);
  const frond = k(t, at(4, "جريد") - 0.2, at(4, "جريد") + 0.3);
  const shade = k(t, at(6, "فتسوي"), at(6, "فتسوي") + 0.8);
  const sitting = t > at(6, "وتقعد") - 0.2 && t < at(8, "تاخذ") - 0.4;
  const drinking = t > at(7, "تشرب") - 0.2 && t < at(7, "وتقلل");
  const plane = k(t, at(8, "وإذا") - 0.5, at(8, "علامة") + 1.5, (x) => x);
  const flashing = t > at(8, "وتعكس") - 0.1 && t < at(8, "وتفتح") - 0.5;
  const planeX = 150 + 1300 * plane, planeY = 860 - 60 * plane;
  const heat = k(t, at(7, "الحر") - 0.3, at(7, "الحر") + 0.2) * (1 - k(t, at(8, "وإذا"), at(8, "وإذا") + 0.5));

  return (
    <AbsoluteFill style={{ background: S.skyTop }}>
      <svg width={1080} height={1920} viewBox="0 0 1080 1920">
        <defs>
          <linearGradient id="ssky" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor={S.skyTop} />
            <stop offset="1" stopColor={S.sky} />
          </linearGradient>
        </defs>
        <g transform={world}>
          <rect x={-1600} y={-700} width={4400} height={1800} fill="url(#ssky)" />
          <circle cx={300} cy={520} r={80} fill="#fff6d8" />
          <circle cx={300} cy={520} r={170} fill="#fff6d8" opacity={0.18} />
          {/* far dunes */}
          <Dune x0={-1200} x1={300} y={1080} h={200} fill={S.far} shade="#d99450" />
          <Dune x0={100} x1={1500} y={1080} h={260} fill={S.far} shade="#d99450" />
          <Dune x0={1200} x1={2600} y={1080} h={210} fill={S.far} shade="#d99450" />
          <rect x={-1600} y={1060} width={4400} height={2600} fill={S.sand} />
          <Dune x0={-900} x1={500} y={1260} h={160} fill={S.sandLight} shade={S.sandDark} />
          <Dune x0={1050} x1={2300} y={1300} h={190} fill={S.sandLight} shade={S.sandDark} />
          {/* ripples */}
          {Array.from({ length: 40 }).map((_, i) => {
            const x = -600 + random(`rx${i}`) * 2600, y = 1300 + random(`ry${i}`) * 700;
            return <path key={i} d={`M${x} ${y} q 30 -10 60 0 t 60 0`} stroke={S.sandDark} strokeWidth={3} fill="none" opacity={0.35} />;
          })}
          {/* firm ground patch where the car ends up */}
          <ellipse cx={CAR1.x + 40} cy={CAR1.y + 6} rx={260} ry={30} fill="#c9a06a" opacity={0.6} />

          {/* the plane */}
          {plane > 0 && plane < 1 ? (
            <g transform={`translate(${planeX} ${planeY})`}>
              <polygon points="-60,0 60,-6 76,0 60,8 -60,6" fill="#f2f2f2" />
              <polygon points="-10,0 20,0 -20,-40 -34,-40" fill="#d8d8d8" />
              <polygon points="-56,0 -40,0 -66,-24 -74,-24" fill="#d8d8d8" />
            </g>
          ) : null}
          {flashing ? <line x1={mx + 30} y1={my - 160} x2={planeX} y2={planeY} stroke="#fffbe0" strokeWidth={10} opacity={0.5 + 0.5 * Math.abs(Math.sin(t * 9))} /> : null}

          {/* shade cloth from the roof rack to two sticks */}
          {shade > 0 ? (
            <g opacity={shade}>
              <line x1={CAR1.x - 300} y1={CAR1.y + 80} x2={CAR1.x - 300} y2={CAR1.y + 80 - 150 * shade} stroke="#6b4a2d" strokeWidth={6} />
              <polygon points={`${CAR1.x - 130},${CAR1.y - 160} ${CAR1.x - 300},${CAR1.y + 80 - 150 * shade} ${CAR1.x - 320},${CAR1.y + 90 - 150 * shade} ${CAR1.x - 130},${CAR1.y - 150}`} fill="#3f6fa6" />
              <polygon points={`${CAR1.x - 130},${CAR1.y - 30} ${CAR1.x - 300},${CAR1.y + 90} ${CAR1.x - 160},${CAR1.y + 90}`} fill="#000" opacity={0.12} />
            </g>
          ) : null}

          {/* boards, mat and frond in front of the wheels */}
          {[CAR0.x - 100, CAR0.x + 108].map((wx, i) => (
            <g key={i}>
              {boards > 0 ? <rect x={wx + 10} y={CAR0.y - 4} width={90} height={12} rx={3} fill="#c2592c" opacity={boards * (1 - k(drive, 0.6, 1))} /> : null}
            </g>
          ))}
          {mat > 0 ? <rect x={CAR0.x + 220} y={CAR0.y + 2} width={70} height={10} fill="#333" opacity={mat * (1 - k(drive, 0.6, 1))} /> : null}
          {frond > 0 ? (
            <g opacity={frond * (1 - k(drive, 0.6, 1))} transform={`translate(${CAR0.x - 10} ${CAR0.y + 10})`}>
              <line x1={0} y1={0} x2={100} y2={-4} stroke="#8a6a3a" strokeWidth={5} />
              {Array.from({ length: 9 }).map((_, i) => <line key={i} x1={i * 11} y1={-1} x2={i * 11 + 16} y2={i % 2 ? -14 : 12} stroke="#6f8f3a" strokeWidth={4} />)}
            </g>
          ) : null}

          {/* the car */}
          <Car x={carX} y={carY} spin={spin} sink={sink} hood={hood} tilt={stuck ? Math.sin(t * 30) * 0.6 : 0} body="#f0ece2" dark="#c7c0b2" />
          {/* sand piling over the buried wheels */}
          {sink > 2 ? [carX - 100, carX + 108].map((wx, i) => (
            <polygon key={i} points={`${wx - 50},${carY + 4} ${wx + 50},${carY + 4} ${wx + 30},${carY - sink * 0.9} ${wx - 30},${carY - sink * 0.9}`} fill={S.sandDark} />
          )) : null}
          {/* spray from the spinning rear wheel */}
          {stuck ? Array.from({ length: 16 }).map((_, i) => {
            const u = (t * 2.5 + i / 16) % 1;
            return <circle key={i} cx={carX - 140 - u * 180} cy={carY - 20 - Math.sin(u * Math.PI) * (80 + 40 * random(`sp${i}`))} r={7 - 4 * u} fill={S.sandDark} opacity={1 - u} />;
          }) : null}
          {/* dust trail while driving */}
          {(t < at(1, "وفجأة") || (drive > 0 && drive < 1)) ? Array.from({ length: 8 }).map((_, i) => {
            const u = (t * 1.5 + i / 8) % 1;
            return <circle key={i} cx={carX - 180 - u * 200} cy={carY - 30 - u * 40} r={14 + 30 * u} fill={S.sandLight} opacity={0.6 * (1 - u)} />;
          }) : null}
          {/* air hissing out of the tyre */}
          {deflate ? [0, 1, 2].map((i) => {
            const u = (t * 2 + i / 3) % 1;
            return <path key={i} d={`M${CAR0.x + 150 + u * 40} ${CAR0.y - 30 - i * 10} q 14 -10 28 0`} stroke="#fff" strokeWidth={5} fill="none" opacity={1 - u} />;
          }) : null}
          {/* hands digging */}
          {digging ? Array.from({ length: 10 }).map((_, i) => {
            const u = (t * 2.4 + i / 10) % 1;
            const wx = t < at(4, "كل") ? CAR0.x + 150 : CAR0.x - 60;
            return <circle key={i} cx={wx + 20 + u * 70} cy={CAR0.y - Math.sin(u * Math.PI) * 60} r={6} fill={S.sandDark} opacity={1 - u} />;
          }) : null}
          {/* heat shimmer */}
          {heat > 0 ? Array.from({ length: 6 }).map((_, i) => (
            <path key={i} d={`M${560 + i * 70} ${1260 - ((t * 40 + i * 30) % 120)} q 10 -16 0 -32 t 0 -32`} stroke="#fff" strokeWidth={4} fill="none" opacity={0.35 * heat} />
          )) : null}

          {/* the man */}
          {!inCar && visible ? (
            <Man
              x={mx}
              y={my}
              flip={mflip > 0.5}
              bob={walking ? -Math.abs(Math.sin(t * 9)) * 6 : digging ? Math.abs(Math.sin(t * 8)) * 18 : 0}
              arm={drinking ? -150 : flashing ? -140 : digging ? -40 + Math.sin(t * 8) * 40 : deflate ? -50 : walking ? Math.sin(t * 9) * 24 : 0}
              tool={drinking ? "bottle" : flashing ? "mirror" : "none"}
              sit={sitting && !drinking}
              s={0.95}
            />
          ) : null}
        </g>
      </svg>
      <Captions t={t} words={ALL_WORDS} />
      <EndCard t={t} title="طلعت من الربع الخالي" question="وش أهم شي لازم يكون معك؟" titleAt={at(9, "مبروك")} questionAt={at(9, "برأيك")} end={END} color="#c06a2a" shadow="#7a3f14" />
      <Audio name="Mix" src={staticFile("sand/mix.wav")} />
    </AbsoluteFill>
  );
};
