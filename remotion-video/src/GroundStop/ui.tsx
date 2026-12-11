import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import "../WolfTale/fonts";

export const C = {
  bg0: "#050b18",
  bg1: "#0d1b33",
  ink: "#e8eef8",
  dim: "#7f90ad",
  amber: "#ffb43a",
  red: "#ff3b3b",
  green: "#38e08c",
  radar: "#3cff9e",
};

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
export const lin = (fr: number, a: number, b: number, v0 = 0, v1 = 1, ease?: (t: number) => number) =>
  interpolate(fr, [a, b], [v0, v1], ease ? { ...clamp, easing: ease } : clamp);
export const outCubic = Easing.bezier(0.22, 1, 0.36, 1);
export const inOut = Easing.bezier(0.65, 0, 0.35, 1);

/** Dark backdrop with a soft centre glow; fades in and out at the scene edges. */
export const Stage: React.FC<{ dur: number; glow?: string; children: React.ReactNode }> = ({ dur, glow = "#16305a", children }) => {
  const fr = useCurrentFrame();
  const o = Math.min(lin(fr, 0, 12), lin(fr, dur - 12, dur, 1, 0));
  return (
    <AbsoluteFill style={{ background: `radial-gradient(ellipse at 50% 45%, ${glow} 0%, ${C.bg1} 38%, ${C.bg0} 100%)`, opacity: o }}>
      {children}
      <Grain />
    </AbsoluteFill>
  );
};

/** Faint scanlines so flat colour reads as a screen. */
const Grain: React.FC = () => (
  <AbsoluteFill
    style={{ backgroundImage: "repeating-linear-gradient(0deg, rgba(255,255,255,0.025) 0px, rgba(255,255,255,0.025) 1px, transparent 1px, transparent 4px)", pointerEvents: "none" }}
  />
);

/** Arabic text that rises in at `at` (frames) and leaves at `out`. */
export const Say: React.FC<{
  at: number; out?: number; x?: number; y: number; size?: number; color?: string; font?: "Cairo" | "Lalezar"; box?: string; children: React.ReactNode; width?: number;
}> = ({ at, out = 99999, x = 960, y, size = 56, color = C.ink, font = "Cairo", box, children, width = 1500 }) => {
  const fr = useCurrentFrame();
  const o = Math.min(lin(fr, at, at + 10), lin(fr, out, out + 10, 1, 0));
  const dy = lin(fr, at, at + 14, 24, 0, outCubic);
  return (
    <div
      style={{
        position: "absolute", left: x - width / 2, top: y, width, textAlign: "center", direction: "rtl",
        fontFamily: font, fontWeight: font === "Cairo" ? 700 : 400, fontSize: size, color, opacity: o, transform: `translateY(${dy}px)`, lineHeight: 1.35,
      }}
    >
      <span style={box ? { background: box, padding: "6px 28px", borderRadius: 14 } : undefined}>{children}</span>
    </div>
  );
};

/** A digital clock face. */
export const Clock: React.FC<{ text: string; x: number; y: number; size?: number; color?: string; at?: number }> = ({ text, x, y, size = 64, color = C.amber, at = 0 }) => {
  const fr = useCurrentFrame();
  return (
    <div style={{ position: "absolute", left: x, top: y, opacity: lin(fr, at, at + 10), fontFamily: "monospace", fontWeight: 700, fontSize: size, color, letterSpacing: 4, textShadow: `0 0 18px ${color}88`, direction: "ltr" }}>
      {text}
    </div>
  );
};

/** Side-view airliner, nose pointing right, about 420 px long at s = 1. */
export const Plane: React.FC<{ x: number; y: number; s?: number; flip?: boolean; color?: string; cross?: boolean }> = ({ x, y, s = 1, flip, color = "#dfe7f3", cross }) => (
  <g transform={`translate(${x} ${y}) scale(${flip ? -s : s} ${s})`}>
    <path d="M-200 -6 C-140 -30 120 -30 170 -22 C205 -16 215 0 205 10 C190 22 120 22 -150 18 Z" fill={color} />
    <path d="M-170 -10 L-205 -78 L-178 -78 L-120 -14 Z" fill={color} />
    <path d="M-20 4 L-90 52 L-62 54 L40 8 Z" fill="#b8c4d6" />
    <ellipse cx={-30} cy={30} rx={34} ry={11} fill="#9aa8bd" />
    {Array.from({ length: 12 }).map((_, i) => (
      <rect key={i} x={-120 + i * 22} y={-12} width={9} height={8} rx={2} fill="#2b3a55" />
    ))}
    <path d="M175 -18 C190 -14 198 -8 200 -2 L182 -4 Z" fill="#2b3a55" />
    {cross ? (
      <g transform="translate(-170 -48)">
        <rect x={-6} y={-16} width={12} height={32} fill={C.red} />
        <rect x={-16} y={-6} width={32} height={12} fill={C.red} />
      </g>
    ) : null}
  </g>
);

/** Small top-view plane icon for the apron. */
export const PlaneTop: React.FC<{ x: number; y: number; s?: number; rot?: number; color?: string; o?: number }> = ({ x, y, s = 1, rot = 0, color = "#dfe7f3", o = 1 }) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`} opacity={o}>
    <path d="M0 -40 C5 -40 6 -30 6 -20 L6 -6 L38 10 L38 18 L6 10 L5 28 L15 36 L15 41 L0 37 L-15 41 L-15 36 L-5 28 L-6 10 L-38 18 L-38 10 L-6 -6 L-6 -20 C-6 -30 -5 -40 0 -40 Z" fill={color} />
  </g>
);

export const num = (n: number) => Math.round(n).toLocaleString("en-US");
