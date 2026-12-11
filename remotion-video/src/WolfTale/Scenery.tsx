import React from "react";
import { random } from "remotion";

// Background pieces shared by the scenes. All drawn in a 1920x1080 SVG space.

export const hillPath = (
  base: number,
  amp: number,
  wave: number,
  seed: number,
  offset = 0,
  x0 = -200,
  x1 = 2200,
) => {
  let d = `M ${x0} 1200 L ${x0} ${base}`;
  for (let px = x0; px <= x1; px += 20) {
    const u = px + offset;
    const y =
      base -
      amp *
        (0.6 * Math.sin(u / wave + seed) +
          0.4 * Math.sin(u / (wave * 0.43) + seed * 2.1));
    d += ` L ${px} ${y.toFixed(1)}`;
  }
  return d + ` L ${x1} 1200 Z`;
};

export const Pine: React.FC<{ x: number; y: number; s?: number; color: string; snow?: boolean }> = ({
  x,
  y,
  s = 1,
  color,
  snow = false,
}) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <rect x={-9} y={-40} width={18} height={44} fill="#3B2A26" />
    <path d="M 0 -300 L 70 -150 L 40 -150 L 95 -40 L -95 -40 L -40 -150 L -70 -150 Z" fill={color} />
    {snow ? (
      <path d="M 0 -300 L 32 -232 Q 0 -222 -32 -232 Z M -40 -150 L 40 -150 L 56 -118 Q 0 -104 -56 -118 Z" fill="#E9F1FA" />
    ) : null}
  </g>
);

export const Stars: React.FC<{ n: number; seed: string; frame: number; maxY?: number }> = ({
  n,
  seed,
  frame,
  maxY = 600,
}) => (
  <g>
    {new Array(n).fill(0).map((_, i) => {
      const x = random(`${seed}x${i}`) * 1920;
      const y = random(`${seed}y${i}`) * maxY;
      const tw = 0.55 + 0.45 * Math.sin(frame / 12 + random(`${seed}t${i}`) * 6);
      return <circle key={i} cx={x} cy={y} r={1.2 + random(`${seed}r${i}`) * 1.8} fill="#FFFFFF" opacity={tw} />;
    })}
  </g>
);

export const Snow: React.FC<{ frame: number; n?: number; wind?: number }> = ({
  frame,
  n = 170,
  wind = 2.2,
}) => (
  <g>
    {new Array(n).fill(0).map((_, i) => {
      const sp = 2 + random(`sv${i}`) * 3.5;
      const r = 2 + random(`sr${i}`) * 4;
      const y = (random(`sy${i}`) * 1200 + frame * sp) % 1200 - 60;
      const x =
        ((random(`sx${i}`) * 2300 + frame * wind * sp * 0.6 + Math.sin(frame / 20 + i) * 12) % 2300) - 190;
      return <circle key={i} cx={x} cy={y} r={r} fill="#FFFFFF" opacity={0.55 + random(`so${i}`) * 0.4} />;
    })}
  </g>
);

export const House: React.FC<{ x: number; y: number; s?: number; light: number; snow?: boolean }> = ({
  x,
  y,
  s = 1,
  light,
  snow = false,
}) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <circle cx={60} cy={-170} r={260} fill={`rgba(255,190,90,${0.18 * light})`} />
    <rect x={-170} y={-260} width={340} height={260} fill="#8A5A44" />
    <path d="M -200 -250 L 0 -400 L 200 -250 Z" fill="#5B3A30" />
    {snow ? <path d="M -206 -246 L 0 -404 L 206 -246 L 180 -238 L 0 -372 L -180 -238 Z" fill="#E9F1FA" /> : null}
    <rect x={-120} y={-200} width={90} height={80} rx={6} fill={light > 0 ? "#FFD27A" : "#3A2A2A"} opacity={0.35 + 0.65 * light} />
    <line x1={-75} y1={-200} x2={-75} y2={-120} stroke="#5B3A30" strokeWidth={6} />
    <rect x={30} y={-150} width={80} height={150} rx={8} fill="#4A2E24" />
    <circle cx={96} cy={-74} r={5} fill="#E8C27A" />
  </g>
);
