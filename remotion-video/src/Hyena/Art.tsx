import React from "react";

// Flat low-poly pieces for a night in the desert: each shape has a lit face and a shaded face.
export const N = {
  sky: "#16203b", skyLow: "#2c3a63", moon: "#f4ecd2",
  sand: "#7d6a55", sandDark: "#66553f", sandLight: "#93806a",
  stone: "#9a8f84", stoneDark: "#756b61",
  wool: "#ece6da", woolDark: "#c9c0b0", face: "#3a2f28",
  hyena: "#b8a07a", hyenaDark: "#8f7a58", stripe: "#3d3228",
  dog: "#c98a4b", dogDark: "#9d6634",
  thorn: "#6e5a3c", thornDark: "#4f3f29",
  fire: "#ffb340", fireCore: "#fff1b0", ember: "#ff6a2a",
  palm: "#8a6a45", palmDark: "#6a4f31", frond: "#a88a5a",
  thobe: "#efece4", thobeDark: "#c9c4b6", skin: "#b9805a",
};

/** A sheep facing right. bob lifts it while grazing or walking. */
export const Sheep: React.FC<{ x: number; y: number; flip?: boolean; phase?: number; s?: number; o?: number }> = ({ x, y, flip, phase = 0, s = 1, o = 1 }) => {
  const l = Math.sin(phase) * 5;
  return (
    <g transform={`translate(${x} ${y}) scale(${flip ? -s : s} ${s})`} opacity={o}>
      <ellipse cx={0} cy={3} rx={40} ry={9} fill="#000" opacity={0.25} />
      {[[-22, l], [-10, -l], [14, -l], [26, l]].map(([lx, sw], i) => (
        <rect key={i} x={lx - 3 + sw} y={-24} width={6} height={24} fill={N.face} />
      ))}
      <ellipse cx={0} cy={-38} rx={42} ry={24} fill={N.wool} />
      <ellipse cx={4} cy={-30} rx={36} ry={14} fill={N.woolDark} />
      {[-26, -10, 8, 24].map((cx, i) => <circle key={i} cx={cx} cy={-56} r={11} fill={N.wool} />)}
      <polygon points="34,-50 58,-56 64,-40 52,-28 36,-34" fill={N.face} />
      <polygon points="40,-54 30,-62 36,-48" fill={N.face} />
      <circle cx={54} cy={-46} r={2} fill="#eee" />
    </g>
  );
};

/** A striped hyena facing right: high shoulders, sloping back, mane, stripes. */
export const Hyena: React.FC<{ x: number; y: number; flip?: boolean; phase?: number; s?: number; o?: number; dig?: number }> = ({ x, y, flip, phase = 0, s = 1, o = 1, dig = 0 }) => {
  const l = Math.sin(phase) * 12;
  const head = dig ? Math.sin(phase * 2) * 10 + 30 : 0;
  return (
    <g transform={`translate(${x} ${y}) scale(${flip ? -s : s} ${s})`} opacity={o}>
      <ellipse cx={0} cy={4} rx={70} ry={12} fill="#000" opacity={0.3} />
      {[[-46, l], [-30, -l], [30, -l], [46, l]].map(([lx, sw], i) => (
        <polygon key={i} points={`${lx - 5},${i < 2 ? -50 : -66} ${lx + 5},${i < 2 ? -50 : -66} ${lx + 4 + sw},0 ${lx - 4 + sw},0`} fill={i % 2 ? N.hyena : N.hyenaDark} />
      ))}
      {/* body slopes down to the rump */}
      <polygon points="-60,-48 -54,-74 0,-92 52,-104 64,-74 52,-58 -50,-44" fill={N.hyena} />
      <polygon points="-60,-48 52,-58 54,-66 -58,-58" fill={N.hyenaDark} />
      {[-34, -14, 6, 26].map((sx, i) => <polygon key={i} points={`${sx},${-80 - i * 4} ${sx + 6},${-82 - i * 4} ${sx + 2},${-54} ${sx - 4},${-54}`} fill={N.stripe} opacity={0.75} />)}
      {/* mane */}
      {Array.from({ length: 6 }).map((_, i) => <polygon key={i} points={`${-10 + i * 11},${-92 - i * 2} ${-4 + i * 11},${-108 - i * 2} ${2 + i * 11},${-94 - i * 2}`} fill={N.stripe} />)}
      {/* tail */}
      <polygon points="-58,-70 -84,-40 -76,-36 -54,-60" fill={N.hyenaDark} />
      {/* head */}
      <g transform={`translate(58 -92) rotate(${head})`}>
        <polygon points="0,-6 34,-14 58,4 54,18 20,22 -2,14" fill={N.hyena} />
        <polygon points="34,6 58,4 54,18 30,18" fill={N.stripe} />
        <polygon points="8,-8 4,-30 18,-12" fill={N.hyenaDark} />
        <polygon points="18,-10 20,-32 28,-12" fill={N.hyena} />
        <circle cx={30} cy={-2} r={3} fill="#ffe27a" />
      </g>
    </g>
  );
};

/** A herding dog facing right. tail wags with phase, bark opens the mouth. */
export const Dog: React.FC<{ x: number; y: number; flip?: boolean; phase?: number; s?: number; o?: number; bark?: number; sit?: boolean }> = ({ x, y, flip, phase = 0, s = 1, o = 1, bark = 0, sit }) => {
  const l = sit ? 0 : Math.sin(phase) * 9;
  return (
    <g transform={`translate(${x} ${y}) scale(${flip ? -s : s} ${s})`} opacity={o}>
      <ellipse cx={0} cy={3} rx={46} ry={9} fill="#000" opacity={0.25} />
      {[[-26, l], [-14, -l], [18, -l], [30, l]].map(([lx, sw], i) => (
        <rect key={i} x={lx - 3 + sw} y={sit && i < 2 ? -16 : -34} width={7} height={sit && i < 2 ? 16 : 34} fill={i % 2 ? N.dog : N.dogDark} />
      ))}
      <polygon points={sit ? "-36,-20 -30,-50 30,-62 40,-36 28,-30 -30,-14" : "-36,-34 -30,-58 34,-60 40,-36 -30,-30"} fill={N.dog} />
      <polygon points={`-36,${sit ? -20 : -34} -60,${-64 + Math.sin(phase * 3) * 10} -52,${-66 + Math.sin(phase * 3) * 10} -30,${sit ? -40 : -50}`} fill={N.dogDark} />
      <g transform="translate(36 -60)">
        <polygon points="-6,6 10,-18 30,-14 42,0 34,10 6,12" fill={N.dog} />
        <polygon points="8,-16 6,-34 18,-18" fill={N.dogDark} />
        <polygon points={`30,4 44,${2 + bark * 4} 30,${10 + bark * 8}`} fill="#5a2a1a" />
        <circle cx={22} cy={-6} r={2.5} fill="#222" />
      </g>
    </g>
  );
};

/** Campfire; f is flicker time, size 0..1 grows it and 0 puts it out (embers stay). */
export const Fire: React.FC<{ x: number; y: number; t: number; size: number; s?: number }> = ({ x, y, t, size, s = 1 }) => {
  const fl = (k: number) => Math.sin(t * 13 + k) * 0.12 + Math.sin(t * 7.3 + k * 2) * 0.08;
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <circle cx={0} cy={-40} r={260 * size} fill={N.fire} opacity={0.12 * size} />
      <circle cx={0} cy={-40} r={130 * size} fill={N.fire} opacity={0.14 * size} />
      {[-24, 0, 24].map((dx, i) => <rect key={i} x={dx - 30} y={-10} width={60} height={12} rx={5} fill={N.palmDark} transform={`rotate(${(i - 1) * 24} ${dx} -4)`} />)}
      <circle cx={0} cy={-6} r={18} fill={N.ember} opacity={0.6 + 0.4 * (1 - size)} />
      {size > 0.02 ? (
        <g transform={`scale(${size})`}>
          <polygon points={`-30,0 30,0 ${10 + fl(1) * 60},${-90 - fl(2) * 60} 0,${-120 - fl(3) * 50} ${-12 + fl(4) * 40},${-80}`} fill={N.ember} />
          <polygon points={`-20,0 20,0 ${6 + fl(5) * 40},${-70 - fl(6) * 40} ${-6},${-90 - fl(7) * 30}`} fill={N.fire} />
          <polygon points={`-10,0 10,0 ${fl(8) * 20},${-46 - fl(9) * 20}`} fill={N.fireCore} />
        </g>
      ) : null}
    </g>
  );
};

/** A lantern hanging from a pole. lit 0..1. */
export const Lantern: React.FC<{ x: number; y: number; lit: number; t: number; o?: number }> = ({ x, y, lit, t, o = 1 }) => {
  const sw = Math.sin(t * 2) * 4;
  return (
    <g transform={`translate(${x} ${y})`} opacity={o}>
      <rect x={-5} y={-260} width={10} height={260} fill={N.palmDark} />
      <rect x={-5} y={-260} width={60} height={8} fill={N.palmDark} />
      <g transform={`translate(48 -252) rotate(${sw})`}>
        <line x1={0} y1={0} x2={0} y2={22} stroke="#333" strokeWidth={2} />
        <circle cx={0} cy={50} r={180 * lit} fill={N.fire} opacity={0.12 * lit} />
        <polygon points="-14,22 14,22 18,70 -18,70" fill={lit > 0.1 ? N.fireCore : "#555"} opacity={0.9} />
        <rect x={-18} y={66} width={36} height={8} fill="#333" />
        <polygon points="-16,22 16,22 0,10" fill="#333" />
      </g>
    </g>
  );
};

/** A palm-frond hut (عشة). */
export const Hut: React.FC<{ x: number; y: number; o: number; s?: number }> = ({ x, y, o, s = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`} opacity={o}>
    <ellipse cx={0} cy={4} rx={130} ry={16} fill="#000" opacity={0.25} />
    <polygon points="-110,0 110,0 100,-120 -100,-120" fill={N.frond} />
    <polygon points="20,0 110,0 100,-120 20,-120" fill={N.palm} />
    {Array.from({ length: 11 }).map((_, i) => <line key={i} x1={-100 + i * 20} y1={-120} x2={-108 + i * 21.6} y2={0} stroke={N.palmDark} strokeWidth={3} opacity={0.6} />)}
    <polygon points="-130,-110 130,-110 0,-200" fill={N.palm} />
    <polygon points="0,-200 130,-110 0,-110" fill={N.palmDark} />
    <rect x={-26} y={-80} width={46} height={80} fill="#2a1f14" />
  </g>
);

/** A dry-stone wall ring (المراح) seen from slightly above. h 0..1 builds it up; gap leaves the gate open on the front. */
export const Pen: React.FC<{ cx: number; cy: number; rx: number; ry: number; h: number; back?: boolean; gate: number }> = ({ cx, cy, rx, ry, h, back, gate }) => {
  const n = 26, H = 70 * h;
  const out: React.ReactNode[] = [];
  for (let i = 0; i < n; i++) {
    const a0 = (i / n) * Math.PI * 2, a1 = ((i + 1) / n) * Math.PI * 2;
    const mid = (a0 + a1) / 2;
    const front = Math.sin(mid) > 0;
    if (front === !!back) continue;
    if (Math.abs(mid - Math.PI / 2) < gate) continue; // the gate opening faces the viewer
    const x0 = cx + Math.cos(a0) * rx, y0 = cy + Math.sin(a0) * ry;
    const x1 = cx + Math.cos(a1) * rx, y1 = cy + Math.sin(a1) * ry;
    out.push(<polygon key={i} points={`${x0},${y0} ${x1},${y1} ${x1},${y1 - H} ${x0},${y0 - H}`} fill={i % 2 ? N.stone : N.stoneDark} stroke="#5d544b" strokeWidth={2} />);
    if (H > 20) out.push(<line key={`m${i}`} x1={x0} y1={y0 - H / 2} x2={x1} y2={y1 - H / 2} stroke="#5d544b" strokeWidth={2} />);
  }
  return <g>{out}</g>;
};

/** Thorny acacia branches stacked as a gate. o fades it in. */
export const ThornGate: React.FC<{ x: number; y: number; o: number; w?: number }> = ({ x, y, o, w = 150 }) => (
  <g transform={`translate(${x} ${y})`} opacity={o}>
    {Array.from({ length: 7 }).map((_, i) => {
      const yy = -10 - (i % 3) * 22, xx = -w / 2 + (i * w) / 6;
      return (
        <g key={i} transform={`translate(${xx} ${yy}) rotate(${(i % 2 ? 1 : -1) * 14})`}>
          <rect x={-40} y={-3} width={80} height={6} fill={i % 2 ? N.thorn : N.thornDark} />
          {Array.from({ length: 6 }).map((_, j) => <line key={j} x1={-34 + j * 13} y1={0} x2={-30 + j * 13} y2={j % 2 ? -14 : 14} stroke={N.thornDark} strokeWidth={2.5} />)}
        </g>
      );
    })}
  </g>
);

/** A man in a thobe and ghutra. arm angle in degrees; tool: shovel | stone | none. */
export const Man: React.FC<{ x: number; y: number; flip?: boolean; bob?: number; arm?: number; tool?: "shovel" | "stone" | "none"; s?: number; lie?: boolean }> = ({ x, y, flip, bob = 0, arm = 0, tool = "none", s = 1 }) => (
  <g transform={`translate(${x} ${y + bob}) scale(${flip ? -s : s} ${s})`}>
    <ellipse cx={0} cy={2} rx={34} ry={10} fill="#000" opacity={0.25} />
    <polygon points="-26,0 26,0 20,-110 -20,-110" fill={N.thobe} />
    <polygon points="0,0 26,0 20,-110 0,-110" fill={N.thobeDark} />
    <rect x={-8} y={-122} width={16} height={14} fill={N.skin} />
    <circle cx={0} cy={-138} r={22} fill={N.skin} />
    <path d="M-25 -140 Q0 -172 25 -140 L28 -108 L18 -112 L14 -140 L-14 -140 L-18 -112 L-28 -108 Z" fill="#f4f1ea" />
    <ellipse cx={0} cy={-150} rx={23} ry={6} fill="#222" />
    <g transform={`translate(14 -100) rotate(${arm})`}>
      <polygon points="-6,0 6,0 5,52 -5,52" fill={N.thobeDark} />
      <circle cx={0} cy={56} r={6} fill={N.skin} />
      {tool === "shovel" ? (
        <g transform="translate(0 56) rotate(20)">
          <rect x={-3} y={-40} width={6} height={90} fill={N.palm} />
          <polygon points="-14,50 14,50 10,74 -10,74" fill="#8b9198" />
        </g>
      ) : null}
      {tool === "stone" ? <polygon points="-16,54 14,52 18,74 -12,78" fill={N.stone} stroke={N.stoneDark} strokeWidth={2} /> : null}
    </g>
  </g>
);

/** A loose stone. */
export const Stone: React.FC<{ x: number; y: number; s?: number; o?: number }> = ({ x, y, s = 1, o = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`} opacity={o}>
    <polygon points="-22,0 24,0 18,-20 0,-28 -18,-18" fill={N.stone} />
    <polygon points="0,-28 18,-20 24,0 4,0" fill={N.stoneDark} />
  </g>
);

/** Low hill silhouette. */
export const Hill: React.FC<{ x: number; y: number; w: number; h: number; fill: string }> = ({ x, y, w, h, fill }) => (
  <polygon points={`${x - w / 2},${y} ${x - w / 4},${y - h * 0.7} ${x},${y - h} ${x + w / 3},${y - h * 0.6} ${x + w / 2},${y}`} fill={fill} />
);
