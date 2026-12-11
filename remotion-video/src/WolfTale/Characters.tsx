import React from "react";

// Shared characters drawn in SVG. Coordinates are local: (0,0) is the point between the feet.

type Pt = [number, number];

const leg = (hip: Pt, angle: number, len: number): Pt => [
  hip[0] + Math.sin(angle) * len,
  hip[1] + Math.cos(angle) * len,
];

export type BoyProps = {
  x: number;
  y: number;
  s?: number;
  flip?: boolean;
  phase?: number; // walk cycle, radians
  walking?: number; // 0 standing .. 1 full stride
  hand?: Pt | null; // front hand target in local units
  wave?: number | null; // front arm raised and waving, value is the wave phase
  mood?: "happy" | "worried" | "calm";
  lift?: number; // vertical offset for jumps/bounces (px, local)
  shiver?: number;
};

export const Boy: React.FC<BoyProps> = ({
  x,
  y,
  s = 1,
  flip = false,
  phase = 0,
  walking = 0,
  hand = null,
  wave = null,
  mood = "calm",
  lift = 0,
  shiver = 0,
}) => {
  const swing = Math.sin(phase) * 0.55 * walking;
  const hipB: Pt = [-10, -110];
  const hipF: Pt = [10, -110];
  const footB = leg(hipB, -swing, 110);
  const footF = leg(hipF, swing, 110);
  const shB: Pt = [-24, -198];
  const shF: Pt = [24, -198];
  const handB = leg(shB, swing * 1.1, 92);
  let handF: Pt = leg(shF, -swing * 1.1, 92);
  if (hand) {
    const dx = hand[0] - shF[0];
    const dy = hand[1] - shF[1];
    const d = Math.hypot(dx, dy) || 1;
    const k = Math.min(1, 96 / d);
    handF = [shF[0] + dx * k, shF[1] + dy * k];
  }
  if (wave !== null) {
    handF = [shF[0] + 34 + Math.sin(wave) * 26, shF[1] - 86];
  }
  const elbow = (a: Pt, b: Pt, bend: number): Pt => {
    const mx = (a[0] + b[0]) / 2;
    const my = (a[1] + b[1]) / 2;
    const dx = b[0] - a[0];
    const dy = b[1] - a[1];
    const l = Math.hypot(dx, dy) || 1;
    const slack = Math.max(0, 96 - l) * 0.5 + 4;
    return [mx - (dy / l) * slack * bend, my + (dx / l) * slack * bend];
  };
  const eB = elbow(shB, handB, -1);
  const eF = elbow(shF, handF, -1);
  const jit = Math.sin(shiver * 1.7) * 3 * (shiver ? 1 : 0);
  const skin = "#F3C9A0";
  const jacket = "#E2553F";
  const jacketDark = "#B23A2B";
  const pants = "#2E3A59";
  const pantsDark = "#222B45";

  return (
    <g
      transform={`translate(${x + jit} ${y - lift}) scale(${flip ? -s : s} ${s})`}
    >
      <ellipse cx={0} cy={4 + lift / s} rx={60} ry={10} fill="rgba(0,0,0,.22)" />
      {/* back leg and arm */}
      <line x1={hipB[0]} y1={hipB[1]} x2={footB[0]} y2={footB[1]} stroke={pantsDark} strokeWidth={24} strokeLinecap="round" />
      <ellipse cx={footB[0] + 10} cy={footB[1] + 4} rx={20} ry={9} fill="#1B1B26" />
      <polyline points={`${shB[0]},${shB[1]} ${eB[0]},${eB[1]} ${handB[0]},${handB[1]}`} fill="none" stroke={jacketDark} strokeWidth={17} strokeLinecap="round" strokeLinejoin="round" />
      <circle cx={handB[0]} cy={handB[1]} r={9} fill={skin} />
      {/* front leg */}
      <line x1={hipF[0]} y1={hipF[1]} x2={footF[0]} y2={footF[1]} stroke={pants} strokeWidth={24} strokeLinecap="round" />
      <ellipse cx={footF[0] + 10} cy={footF[1] + 4} rx={20} ry={9} fill="#1B1B26" />
      {/* body */}
      <path d="M -40 -110 L -38 -200 Q -36 -222 -14 -224 L 14 -224 Q 36 -222 38 -200 L 40 -110 Q 0 -100 -40 -110 Z" fill={jacket} />
      <rect x={-40} y={-124} width={80} height={12} rx={6} fill={jacketDark} />
      {/* scarf */}
      <path d="M -30 -226 Q 0 -212 32 -226 L 32 -212 Q 0 -200 -30 -212 Z" fill="#F2B33D" />
      <path d={`M -22 -214 L -40 -168 L -26 -166 L -12 -212 Z`} fill="#E09A22" />
      {/* head */}
      <circle cx={4} cy={-268} r={46} fill={skin} />
      <path d="M -42 -272 Q -40 -324 6 -322 Q 46 -320 50 -282 Q 30 -298 4 -296 Q -14 -300 -24 -286 Q -34 -282 -42 -272 Z" fill="#4A2C1F" />
      <circle cx={-34} cy={-262} r={9} fill={skin} />
      {/* face, looking right */}
      <circle cx={16} cy={-266} r={5} fill="#22202E" />
      <circle cx={36} cy={-266} r={5} fill="#22202E" />
      {mood === "worried" ? (
        <>
          <line x1={9} y1={-282} x2={22} y2={-278} stroke="#22202E" strokeWidth={4} strokeLinecap="round" />
          <line x1={30} y1={-278} x2={43} y2={-282} stroke="#22202E" strokeWidth={4} strokeLinecap="round" />
          <ellipse cx={28} cy={-243} rx={6} ry={7} fill="#7A2E2A" />
        </>
      ) : mood === "happy" ? (
        <path d="M 12 -248 Q 27 -232 42 -248" fill="#7A2E2A" stroke="#7A2E2A" strokeWidth={3} strokeLinejoin="round" />
      ) : (
        <path d="M 16 -246 Q 27 -238 38 -246" fill="none" stroke="#7A2E2A" strokeWidth={4} strokeLinecap="round" />
      )}
      <ellipse cx={46} cy={-252} rx={7} ry={4} fill="rgba(230,110,100,.45)" />
      {/* front arm on top */}
      <polyline points={`${shF[0]},${shF[1]} ${eF[0]},${eF[1]} ${handF[0]},${handF[1]}`} fill="none" stroke={jacket} strokeWidth={17} strokeLinecap="round" strokeLinejoin="round" />
      <circle cx={handF[0]} cy={handF[1]} r={9.5} fill={skin} />
    </g>
  );
};

export type WolfProps = {
  x: number;
  y: number;
  s?: number;
  flip?: boolean;
  phase?: number;
  walking?: number;
  run?: boolean;
  lie?: number; // 0 standing .. 1 lying down
  howl?: number; // 0..1 head raised
  wag?: number; // radians, tail wag phase
  glow?: number; // eye glow 0..1 for night scenes
  opacity?: number;
  body?: string;
  belly?: string;
};

export const Wolf: React.FC<WolfProps> = ({
  x,
  y,
  s = 1,
  flip = false,
  phase = 0,
  walking = 0,
  run = false,
  lie = 0,
  howl = 0,
  wag = 0,
  glow = 0,
  opacity = 1,
  body = "#6B7186",
  belly = "#C3C8D4",
}) => {
  const amp = (run ? 0.8 : 0.5) * walking;
  const off = run ? [0, 0.5, Math.PI, Math.PI + 0.5] : [0, Math.PI, Math.PI, 0];
  const bob = walking ? Math.abs(Math.sin(phase)) * (run ? 10 : 4) * walking : 0;
  const drop = lie * 52;
  const hips: Pt[] = [
    [-62, -88],
    [-44, -88],
    [48, -88],
    [66, -88],
  ];
  const legAngle = (i: number) => {
    const a = Math.sin(phase + off[i]) * amp;
    return a * (1 - lie) + 1.45 * lie;
  };
  const legEnd = (i: number): Pt => {
    const h: Pt = [hips[i][0], hips[i][1] - bob + drop];
    return leg(h, legAngle(i), 88 * (1 - lie * 0.35));
  };
  const dark = "#4C5165";
  const headX = 112 - howl * 10;
  const headY = -146 - howl * 34 - bob + drop * 0.9;
  const headRot = -howl * 42 + lie * 8;
  const tail = Math.sin(wag) * 14;

  return (
    <g
      transform={`translate(${x} ${y}) scale(${flip ? -s : s} ${s})`}
      opacity={opacity}
    >
      <ellipse cx={0} cy={4} rx={120} ry={12} fill="rgba(0,0,0,.22)" />
      {/* far legs */}
      {[1, 3].map((i) => {
        const h: Pt = [hips[i][0], hips[i][1] - bob + drop];
        const e = legEnd(i);
        return (
          <line key={i} x1={h[0]} y1={h[1]} x2={e[0]} y2={e[1]} stroke={dark} strokeWidth={19} strokeLinecap="round" />
        );
      })}
      {/* tail */}
      <path
        d={`M -88 ${-112 - bob + drop} Q -140 ${-118 - bob + drop + tail * 0.4} -172 ${-92 - bob + drop * 0.6 + tail}`}
        fill="none"
        stroke={body}
        strokeWidth={26}
        strokeLinecap="round"
      />
      <circle cx={-170} cy={-92 - bob + drop * 0.6 + tail} r={11} fill={belly} />
      {/* body */}
      <ellipse cx={0} cy={-104 - bob + drop} rx={100} ry={40} fill={body} />
      <ellipse cx={14} cy={-82 - bob + drop} rx={70} ry={16} fill={belly} />
      {/* near legs */}
      {[0, 2].map((i) => {
        const h: Pt = [hips[i][0], hips[i][1] - bob + drop];
        const e = legEnd(i);
        return (
          <g key={i}>
            <line x1={h[0]} y1={h[1]} x2={e[0]} y2={e[1]} stroke={body} strokeWidth={21} strokeLinecap="round" />
            <ellipse cx={e[0] + 6} cy={e[1] + 2} rx={14} ry={7} fill={dark} />
          </g>
        );
      })}
      {/* neck */}
      <path
        d={`M 60 ${-132 - bob + drop} Q ${headX - 20} ${headY - 20} ${headX + 6} ${headY + 4} L ${headX + 10} ${headY + 34} Q 90 ${-96 - bob + drop} 70 ${-82 - bob + drop} Z`}
        fill={body}
      />
      {/* head */}
      <g transform={`translate(${headX} ${headY}) rotate(${headRot})`}>
        <path d="M -14 -22 L -4 -66 L 14 -24 Z" fill={dark} />
        <ellipse cx={0} cy={0} rx={36} ry={30} fill={body} />
        <path d="M 20 -12 Q 54 -8 74 2 L 72 14 Q 46 20 18 20 Z" fill={body} />
        <path d={`M 22 14 L 70 ${14 + howl * 6} L 62 ${22 + howl * 14} L 22 24 Z`} fill={howl > 0.3 ? "#3A2A3A" : body} />
        <ellipse cx={74} cy={4} rx={8} ry={6} fill="#22202E" />
        <path d="M -2 -24 L 8 -70 L 24 -22 Z" fill={body} />
        <path d="M 4 -28 L 9 -56 L 18 -28 Z" fill="#E8A9A9" />
        <ellipse cx={-6} cy={14} rx={20} ry={10} fill={belly} />
        {glow > 0 ? (
          <circle cx={18} cy={-6} r={16} fill={`rgba(255,200,80,${0.35 * glow})`} />
        ) : null}
        {howl > 0.6 ? (
          <path d="M 12 -6 Q 19 -1 26 -6" fill="none" stroke="#22202E" strokeWidth={3} strokeLinecap="round" />
        ) : (
          <ellipse cx={19} cy={-6} rx={5.5} ry={5} fill={glow > 0 ? "#FFC94A" : "#22202E"} />
        )}
      </g>
    </g>
  );
};
