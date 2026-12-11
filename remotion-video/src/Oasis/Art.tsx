import React from "react";

// Flat low-poly pieces: each shape has a lit face and a shaded face.
export const P = {
  sand: "#e9c58a", sandDark: "#d4a868", sandLight: "#f3d8a6",
  rock: "#c9a27a", rockDark: "#a8805c",
  trunk: "#8a5a35", trunkDark: "#6d4527",
  leaf: "#4f9a3c", leafDark: "#367a2a",
  water: "#4fb6e3", waterDark: "#2f8fbf",
  mud: "#c08a5a", mudDark: "#9c6a40",
  thobe: "#f7f5ef", thobeDark: "#d9d5c9", skin: "#c98f62",
  camel: "#c79a63", camelDark: "#a67a45",
  date: "#d9692b", dateGreen: "#9cbf3a", frond: "#a9824f",
};

/** A palm: g is growth 0..1 (0 = offshoot), sway in degrees. */
export const Palm: React.FC<{ x: number; y: number; g: number; sway?: number; s?: number }> = ({ x, y, g, sway = 0, s = 1 }) => {
  const h = 40 + 360 * g; // trunk height
  const segs = Math.max(1, Math.round(h / 34));
  const leafLen = 70 + 150 * g;
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <ellipse cx={0} cy={4} rx={36 + 30 * g} ry={12 + 8 * g} fill="#000" opacity={0.12} />
      {Array.from({ length: segs }).map((_, i) => {
        const y0 = -i * (h / segs), w = 22 - (i / segs) * 6;
        return (
          <g key={i}>
            <polygon points={`${-w / 2},${y0} ${w / 2},${y0} ${w / 2 - 1},${y0 - h / segs - 1} ${-w / 2 + 1},${y0 - h / segs - 1}`} fill={i % 2 ? P.trunk : P.trunkDark} />
          </g>
        );
      })}
      <g transform={`translate(0 ${-h}) rotate(${sway})`}>
        {Array.from({ length: 9 }).map((_, i) => {
          const a = -170 + i * 20 + (i > 4 ? 0 : 0);
          return (
            <g key={i} transform={`rotate(${a + 90})`}>
              <polygon points={`0,0 ${leafLen * 0.5},-14 ${leafLen},${8 + 10 * g} ${leafLen * 0.5},6`} fill={i % 2 ? P.leaf : P.leafDark} />
            </g>
          );
        })}
      </g>
    </g>
  );
};

/** Date bunches hanging under a crown at height h. ripe 0..1 turns green to orange; bag 0..1 covers them. */
export const Bunches: React.FC<{ x: number; y: number; h: number; o: number; ripe: number; bag: number }> = ({ x, y, h, o, ripe, bag }) => {
  const col = mix(P.dateGreen, P.date, ripe);
  return (
    <g transform={`translate(${x} ${y - h + 18})`} opacity={o}>
      {[-30, 26].map((dx, k) => (
        <g key={k} transform={`translate(${dx} 0)`}>
          {Array.from({ length: 9 }).map((_, i) => <circle key={i} cx={(i % 3) * 9 - 9} cy={Math.floor(i / 3) * 9 + 6} r={6} fill={col} />)}
          <path d="M-18 -4 Q0 -10 18 -4 L14 34 Q0 44 -14 34 Z" fill="#efe6d2" opacity={bag} stroke="#cbbf9f" strokeWidth={2} strokeOpacity={bag} />
        </g>
      ))}
    </g>
  );
};

export const mix = (a: string, b: string, t: number) => {
  const pa = [1, 3, 5].map((i) => parseInt(a.slice(i, i + 2), 16));
  const pb = [1, 3, 5].map((i) => parseInt(b.slice(i, i + 2), 16));
  return `rgb(${pa.map((v, i) => Math.round(v + (pb[i] - v) * t)).join(",")})`;
};

/** A man in a thobe and ghutra. pose: arm angle in degrees; tool: shovel | bucket | none. */
export const Man: React.FC<{ x: number; y: number; flip?: boolean; bob?: number; arm?: number; tool?: "shovel" | "bucket" | "none"; s?: number }> = ({ x, y, flip, bob = 0, arm = 0, tool = "none", s = 1 }) => (
  <g transform={`translate(${x} ${y + bob}) scale(${flip ? -s : s} ${s})`}>
    <ellipse cx={0} cy={2} rx={34} ry={10} fill="#000" opacity={0.15} />
    <polygon points="-26,0 26,0 20,-110 -20,-110" fill={P.thobe} />
    <polygon points="0,0 26,0 20,-110 0,-110" fill={P.thobeDark} />
    <rect x={-8} y={-122} width={16} height={14} fill={P.skin} />
    <circle cx={0} cy={-138} r={22} fill={P.skin} />
    <path d="M-25 -140 Q0 -172 25 -140 L28 -108 L18 -112 L14 -140 L-14 -140 L-18 -112 L-28 -108 Z" fill="#fdfdfb" />
    <ellipse cx={0} cy={-150} rx={23} ry={6} fill="#222" />
    <g transform={`translate(14 -100) rotate(${arm})`}>
      <polygon points="-6,0 6,0 5,52 -5,52" fill={P.thobeDark} />
      <circle cx={0} cy={56} r={6} fill={P.skin} />
      {tool === "shovel" ? (
        <g transform="translate(0 56) rotate(20)">
          <rect x={-3} y={-40} width={6} height={90} fill={P.trunk} />
          <polygon points="-14,50 14,50 10,74 -10,74" fill="#8b9198" />
        </g>
      ) : null}
      {tool === "bucket" ? <polygon points="-14,58 14,58 10,84 -10,84" fill="#7a5a3a" /> : null}
    </g>
  </g>
);

/** Camel facing right; phase drives the legs. */
export const Camel: React.FC<{ x: number; y: number; flip?: boolean; phase?: number; o?: number }> = ({ x, y, flip, phase = 0, o = 1 }) => {
  const l = Math.sin(phase) * 14;
  return (
    <g transform={`translate(${x} ${y}) scale(${flip ? -1 : 1} 1)`} opacity={o}>
      <ellipse cx={0} cy={4} rx={70} ry={14} fill="#000" opacity={0.14} />
      {[[-40, l], [-22, -l], [26, -l], [44, l]].map(([lx, sw], i) => (
        <polygon key={i} points={`${lx - 5},-70 ${lx + 5},-70 ${lx + 4 + sw},0 ${lx - 4 + sw},0`} fill={i % 2 ? P.camel : P.camelDark} />
      ))}
      <polygon points="-58,-70 60,-70 50,-104 18,-120 -4,-104 -22,-122 -48,-104" fill={P.camel} />
      <polygon points="-58,-70 60,-70 50,-86 -52,-86" fill={P.camelDark} />
      <polygon points="52,-92 66,-96 88,-150 104,-150 108,-138 92,-134 72,-86" fill={P.camel} />
      <circle cx={100} cy={-145} r={2.5} fill="#222" />
    </g>
  );
};

/** Mud-brick room with a door (الجصة). */
export const Room: React.FC<{ x: number; y: number; o: number; s?: number }> = ({ x, y, o, s = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`} opacity={o}>
    <polygon points="-120,0 120,0 120,-170 -120,-170" fill={P.mud} />
    <polygon points="40,0 120,0 120,-170 40,-170" fill={P.mudDark} />
    {Array.from({ length: 7 }).map((_, i) => <polygon key={i} points={`${-120 + i * 34},-170 ${-104 + i * 34},-170 ${-112 + i * 34},-192`} fill={P.mud} />)}
    <rect x={-34} y={-104} width={56} height={104} fill="#6b4a2d" />
    <rect x={-80} y={-150} width={18} height={18} fill="#5a3b22" />
  </g>
);

/** Low-poly rock. */
export const Rock: React.FC<{ x: number; y: number; s?: number }> = ({ x, y, s = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <polygon points="-110,0 120,0 100,-120 30,-170 -60,-150 -100,-80" fill={P.rock} />
    <polygon points="30,-170 100,-120 120,0 40,0" fill={P.rockDark} />
  </g>
);
