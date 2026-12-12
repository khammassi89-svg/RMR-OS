import React from "react";
import { AbsoluteFill, Easing, interpolate } from "remotion";
import "../WolfTale/fonts";

// Shared pieces for the vertical "from zero" shorts: camera tracks, captions and the end card.
export const FPS = 30;
export const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
export const ease = Easing.bezier(0.65, 0, 0.35, 1);
export const pop = Easing.bezier(0.34, 1.56, 0.64, 1);
/** 0..1 between seconds a and b. */
export const k = (t: number, a: number, b: number, e = ease) => interpolate(t, [a, b], [0, 1], { ...clamp, easing: e });

export type Key = [number, number, number, number]; // t, x, y, zoom (camera) or t, x, y, flip

/** Hold each key, then glide to the next over `dur` seconds. */
export const track = (keys: Key[], t: number, dur: number) => {
  let v = keys[0].slice(1) as number[];
  for (let i = 1; i < keys.length; i++) {
    const u = k(t, keys[i][0], keys[i][0] + dur);
    if (u <= 0) break;
    v = v.map((x, j) => x + (keys[i][j + 1] - x) * u);
  }
  return v;
};
export const moving = (keys: Key[], t: number, dur: number) => {
  const [x, y] = track(keys, t, dur), [px, py] = track(keys, t - 1 / FPS, dur);
  return Math.hypot(x - px, y - py) > 0.4;
};

type W = { w: string; s: number; e: number; part: number };

/** Two or three words at a time, each lighting up as it is spoken. */
export const Captions: React.FC<{ t: number; words: W[] }> = ({ t, words }) => {
  const chunks = React.useMemo(() => {
    const out: { s: number; words: W[] }[] = [];
    let cur: W[] = [];
    words.forEach((w, i) => {
      const prev = words[i - 1];
      if (cur.length && (cur.length >= 3 || w.part !== prev.part || /[،.؟]$/.test(prev.w))) { out.push({ s: cur[0].s, words: cur }); cur = []; }
      cur.push(w);
    });
    if (cur.length) out.push({ s: cur[0].s, words: cur });
    return out;
  }, [words]);
  let idx = -1;
  for (let i = 0; i < chunks.length; i++) if (chunks[i].s - 0.05 <= t) idx = i;
  if (idx < 0) return null;
  const c = chunks[idx];
  if (t > c.words[c.words.length - 1].e + 0.6) return null;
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

export const EndCard: React.FC<{ t: number; title: string; question: string; titleAt: number; questionAt: number; end: number; color: string; shadow: string }> = ({ t, title, question, titleAt, questionAt, end, color, shadow }) => {
  const a = k(t, titleAt + 0.1, titleAt + 0.5, pop);
  const q = k(t, questionAt - 0.1, questionAt + 0.4, pop);
  return (
    <AbsoluteFill style={{ opacity: 1 - k(t, end - 0.5, end) }}>
      <div style={{ position: "absolute", top: 540, width: 1080, textAlign: "center", transform: `scale(${a})` }}>
        <span style={{ fontFamily: "Lalezar", fontSize: 92, color: "#fff", background: color, padding: "10px 46px", borderRadius: 30, boxShadow: `0 10px 0 ${shadow}`, direction: "rtl", display: "inline-block" }}>{title}</span>
      </div>
      <div style={{ position: "absolute", top: 700, width: 1080, textAlign: "center", transform: `scale(${q})` }}>
        <span style={{ fontFamily: "Cairo", fontWeight: 700, fontSize: 50, color: "#1b1b1b", background: "#fff", padding: "14px 40px", borderRadius: 26, direction: "rtl", display: "inline-block" }}>{question}</span>
      </div>
    </AbsoluteFill>
  );
};

/** A man in a thobe and ghutra. arm in degrees; tool: shovel | phone | mirror | bottle | none. */
export const Man: React.FC<{ x: number; y: number; flip?: boolean; bob?: number; arm?: number; arm2?: number; tool?: "phone" | "mirror" | "bottle" | "none"; s?: number; sit?: boolean; o?: number }> = ({ x, y, flip, bob = 0, arm = 0, arm2, tool = "none", s = 1, sit, o = 1 }) => (
  <g transform={`translate(${x} ${y + bob}) scale(${flip ? -s : s} ${s})`} opacity={o}>
    <ellipse cx={0} cy={2} rx={34} ry={10} fill="#000" opacity={0.18} />
    {sit ? (
      <g>
        <polygon points="-28,0 40,0 40,-30 -20,-30" fill="#d9d4c6" />
        <polygon points="-26,-30 22,-30 18,-100 -20,-100" fill="#f7f5ef" />
      </g>
    ) : (
      <g>
        <polygon points="-26,0 26,0 20,-110 -20,-110" fill="#f7f5ef" />
        <polygon points="0,0 26,0 20,-110 0,-110" fill="#d9d5c9" />
      </g>
    )}
    <g transform={sit ? "translate(0 20)" : undefined}>
      <rect x={-8} y={-122} width={16} height={14} fill="#c98f62" />
      <circle cx={0} cy={-138} r={22} fill="#c98f62" />
      <path d="M-25 -140 Q0 -172 25 -140 L28 -108 L18 -112 L14 -140 L-14 -140 L-18 -112 L-28 -108 Z" fill="#fdfdfb" />
      <path d="M-25 -140 Q0 -158 25 -140" stroke="#d23a3a" strokeWidth={3} fill="none" opacity={0.0} />
      <ellipse cx={0} cy={-150} rx={23} ry={6} fill="#222" />
      {arm2 !== undefined ? (
        <g transform={`translate(-14 -100) rotate(${arm2})`}>
          <polygon points="-6,0 6,0 5,52 -5,52" fill="#cfcabd" />
          <circle cx={0} cy={56} r={6} fill="#c98f62" />
        </g>
      ) : null}
      <g transform={`translate(14 -100) rotate(${arm})`}>
        <polygon points="-6,0 6,0 5,52 -5,52" fill="#d9d5c9" />
        <circle cx={0} cy={56} r={6} fill="#c98f62" />
        {tool === "phone" ? <rect x={-7} y={52} width={14} height={24} rx={3} fill="#222" /> : null}
        {tool === "mirror" ? <rect x={-12} y={54} width={24} height={16} rx={3} fill="#cfe8ff" stroke="#555" strokeWidth={2} /> : null}
        {tool === "bottle" ? <g><rect x={-7} y={50} width={14} height={30} rx={4} fill="#7fc8ef" opacity={0.85} /><rect x={-4} y={44} width={8} height={7} fill="#2a6fb0" /></g> : null}
      </g>
    </g>
  </g>
);

/** Low-poly SUV facing right. spin turns the wheels (radians), sink buries them, hood 0..1 opens it, tilt in degrees. */
export const Car: React.FC<{ x: number; y: number; spin?: number; sink?: number; hood?: number; tilt?: number; s?: number; flip?: boolean; body?: string; dark?: string; window?: number }> = ({ x, y, spin = 0, sink = 0, hood = 0, tilt = 0, s = 1, flip, body = "#e8e4dc", dark = "#bdb7ab", window = 0 }) => {
  const wheel = (cx: number) => (
    <g transform={`translate(${cx} -34)`}>
      <circle r={34} fill="#262626" />
      <circle r={18} fill="#9aa0a6" />
      <g transform={`rotate(${(spin * 180) / Math.PI})`}>
        {[0, 72, 144, 216, 288].map((a) => <rect key={a} x={-3} y={-17} width={6} height={17} fill="#5d6166" transform={`rotate(${a})`} />)}
      </g>
    </g>
  );
  return (
    <g transform={`translate(${x} ${y + sink}) scale(${flip ? -s : s} ${s}) rotate(${tilt})`}>
      <ellipse cx={0} cy={2 - sink} rx={170} ry={16} fill="#000" opacity={0.18} />
      <polygon points="-170,-40 170,-40 176,-96 120,-104 70,-150 -120,-150 -160,-104" fill={body} />
      <polygon points="-170,-40 170,-40 172,-62 -168,-62" fill={dark} />
      <polygon points="-104,-140 -26,-140 -26,-104 -138,-104" fill="#4a6b85" />
      <polygon points="-14,-140 60,-140 92,-104 -14,-104" fill="#4a6b85" opacity={1 - window} />
      <rect x={-150} y={-160} width={230} height={10} rx={4} fill="#555" />
      <circle cx={168} cy={-82} r={8} fill="#ffe9a8" />
      {/* hood swings up from the windscreen */}
      <g transform={`translate(96 -104) rotate(${-55 * hood})`}>
        <polygon points="0,0 80,8 80,0 0,-6" fill={dark} />
      </g>
      {wheel(-100)}
      {wheel(108)}
    </g>
  );
};
