import React from "react";
import { AbsoluteFill, random, useCurrentFrame } from "remotion";
import { C, Clock, lin, num, outCubic, inOut, Plane, PlaneTop, Say, Stage } from "./ui";

// Frame times inside each scene come from the Whisper timings of its narration part (part starts at frame 9).

/* ---------- 0. Title ---------- */
export const TitleScene: React.FC<{ dur: number }> = ({ dur }) => {
  const fr = useCurrentFrame();
  const px = lin(fr, 0, 70, -300, 980, outCubic);
  return (
    <Stage dur={dur} glow="#1d2c4f">
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <line x1={0} y1={330} x2={1920} y2={330} stroke={C.dim} strokeOpacity={0.25} strokeDasharray="6 14" />
        <Plane x={px} y={300} s={0.45} />
      </svg>
      <Say at={18} y={430} size={128} font="Lalezar" color={C.ink}>يوم وقفت سماء أمريكا</Say>
      <Say at={36} y={620} size={46} color={C.amber}>الجمعة ١٣ نوفمبر ٢٠٢٦</Say>
    </Stage>
  );
};

/* ---------- 1. Radar ---------- */
const BLIPS = Array.from({ length: 13 }).map((_, i) => ({
  a: random(`a${i}`) * 360, r: 90 + random(`r${i}`) * 270, id: ["AA", "UA", "DL", "WN", "B6", "AS"][i % 6] + (100 + Math.floor(random(`n${i}`) * 899)),
}));

export const RadarScene: React.FC<{ dur: number }> = ({ dur }) => {
  const fr = useCurrentFrame();
  const sweep = (fr * 3) % 360; // one turn every 4 s
  const glitch = lin(fr, 276, 300); // "أرقام ما تركب على بعض"
  const cut = fr >= 348; // "الاتصال ... صار يتقطع"
  const cx = 700, cy = 560, R = 380;
  const sec = 36 * 60 + Math.floor(fr / 30);
  return (
    <Stage dur={dur} glow="#0c2a24">
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <defs>
          <radialGradient id="scope"><stop offset="0%" stopColor="#0c3a2a" /><stop offset="100%" stopColor="#03130d" /></radialGradient>
          <linearGradient id="beam" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stopColor={C.radar} stopOpacity={0} /><stop offset="100%" stopColor={C.radar} stopOpacity={0.45} /></linearGradient>
        </defs>
        <circle cx={cx} cy={cy} r={R} fill="url(#scope)" stroke={C.radar} strokeOpacity={0.5} strokeWidth={3} />
        {[1, 2, 3].map((k) => <circle key={k} cx={cx} cy={cy} r={(R * k) / 4} fill="none" stroke={C.radar} strokeOpacity={0.18} />)}
        <line x1={cx - R} y1={cy} x2={cx + R} y2={cy} stroke={C.radar} strokeOpacity={0.15} />
        <line x1={cx} y1={cy - R} x2={cx} y2={cy + R} stroke={C.radar} strokeOpacity={0.15} />
        <g transform={`rotate(${sweep} ${cx} ${cy})`}>
          <path d={`M${cx} ${cy} L${cx + R} ${cy} A${R} ${R} 0 0 0 ${cx + R * Math.cos(-0.5)} ${cy + R * Math.sin(-0.5)} Z`} fill="url(#beam)" />
          <line x1={cx} y1={cy} x2={cx + R} y2={cy} stroke={C.radar} strokeWidth={3} />
        </g>
        {BLIPS.map((b, i) => {
          const drift = fr * 0.04;
          const ang = b.a + drift;
          const since = ((sweep - (ang % 360)) + 360) % 360; // degrees since the beam passed
          let o = Math.max(0.15, 1 - since / 300);
          const j = glitch * (random(`j${i}-${Math.floor(fr / 3)}`) - 0.5) * 70;
          const x = cx + Math.cos((ang * Math.PI) / 180) * b.r + j;
          const y = cy + Math.sin((ang * Math.PI) / 180) * b.r - j * 0.6;
          if (cut && random(`c${i}-${Math.floor(fr / 5)}`) < 0.55) o = 0;
          const col = glitch > 0.5 && i % 3 === 0 ? C.red : C.radar;
          return (
            <g key={i} opacity={o}>
              <circle cx={x} cy={y} r={7} fill={col} />
              {glitch > 0.3 && i % 2 === 0 ? <circle cx={x + 40 * glitch} cy={y + 22} r={6} fill={C.red} opacity={0.6} /> : null}
              <text x={x + 14} y={y - 10} fill={col} fontFamily="monospace" fontSize={20}>{b.id}</text>
            </g>
          );
        })}
        {glitch > 0 ? <rect x={cx - R} y={cy - R + ((fr * 23) % (2 * R))} width={2 * R} height={10} fill={C.red} opacity={0.25 * glitch} /> : null}
      </svg>
      <Clock text={`3:${String(Math.floor(sec / 60) % 60).padStart(2, "0")}:${String(sec % 60).padStart(2, "0")} PM`} x={1210} y={150} size={78} />
      <Say at={10} x={1500} y={260} size={40} color={C.dim} width={700}>بتوقيت نيويورك</Say>
      <Say at={60} x={1500} y={400} size={48} width={720}>غرفة المراقبة الجوية</Say>
      <Say at={276} x={1500} y={540} size={50} color="#fff" box={C.red} width={720}>بيانات الرادار ما تركب</Say>
      <Say at={348} x={1500} y={660} size={50} color="#fff" box="#7a1d1d" width={720}>الاتصال يتقطع</Say>
    </Stage>
  );
};

/* ---------- 2. Departures board ---------- */
const ROWS = [
  ["AA 1182", "CHICAGO O'HARE"], ["DL 0904", "ATLANTA"], ["UA 0377", "DENVER"], ["B6 0615", "NEW YORK JFK"],
  ["WN 2210", "DALLAS"], ["AS 0331", "SEATTLE"], ["AA 2047", "WASHINGTON DCA"],
];
export const BoardScene: React.FC<{ dur: number }> = ({ dur }) => {
  const fr = useCurrentFrame();
  const stamp = 132; // "إيقاف كل الرحلات"
  const medic = 279; // "ما سمحوا إلا لرحلات الإسعاف"
  const sc = lin(fr, stamp, stamp + 8, 2.4, 1, outCubic);
  const so = lin(fr, stamp, stamp + 5);
  const rowH = 74, top = 250;
  const flip = (i: number) => stamp - 30 + i * 7;
  const medX = lin(fr, medic + 10, dur, 1250, 2200, inOut);
  return (
    <Stage dur={dur} glow="#2a1a12">
      <Clock text="3:54 PM" x={120} y={90} size={78} />
      <div style={{ position: "absolute", left: 120, top: 190, fontFamily: "monospace", fontSize: 30, color: C.amber, letterSpacing: 6 }}>DEPARTURES</div>
      <div style={{ position: "absolute", left: 120, top }}>
        {ROWS.map(([fl, city], i) => {
          const done = fr >= flip(i);
          const mid = fr >= flip(i) - 4 && fr < flip(i);
          return (
            <div key={fl} style={{ display: "flex", gap: 40, height: rowH - 10, marginBottom: 10, alignItems: "center", fontFamily: "monospace", fontSize: 40, color: C.ink, background: "#101826", padding: "0 26px", width: 1100, borderRadius: 8 }}>
              <span style={{ width: 200 }}>{fl}</span>
              <span style={{ width: 460 }}>{city}</span>
              <span style={{ color: done ? C.red : C.green, transform: mid ? "scaleY(0.2)" : undefined, display: "inline-block" }}>{done ? "GROUND STOP" : "ON TIME"}</span>
            </div>
          );
        })}
        <div style={{ display: "flex", gap: 40, height: rowH - 10, alignItems: "center", fontFamily: "monospace", fontSize: 40, color: C.ink, background: "#101826", padding: "0 26px", width: 1100, borderRadius: 8, outline: fr >= medic ? `3px solid ${C.green}` : undefined }}>
          <span style={{ width: 200 }}>MEDEVAC</span>
          <span style={{ width: 460 }}>ORGAN TRANSPORT</span>
          <span style={{ color: fr >= medic ? C.green : fr >= flip(7) ? C.amber : C.green }}>{fr >= medic ? "CLEARED" : fr >= flip(7) ? "HOLD" : "ON TIME"}</span>
        </div>
      </div>
      <div style={{ position: "absolute", left: 1320, top: 300, width: 520, height: 210, border: `10px solid ${C.red}`, borderRadius: 18, color: C.red, fontFamily: "monospace", fontWeight: 900, fontSize: 70, display: "flex", alignItems: "center", justifyContent: "center", textAlign: "center", lineHeight: 1, transform: `rotate(-8deg) scale(${sc})`, opacity: so }}>
        GROUND<br />STOP
      </div>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        {fr > medic + 10 ? <Plane x={medX} y={760} s={0.5} cross /> : null}
      </svg>
      <Say at={stamp + 6} x={1580} y={560} size={44} width={620}>كل المطارات، مرة وحدة</Say>
      <Say at={medic} x={1580} y={880} size={44} color={C.green} width={620}>إلا رحلات الإسعاف</Say>
    </Stage>
  );
};

/* ---------- 3. The cabin story ---------- */
export const CabinScene: React.FC<{ dur: number }> = ({ dur }) => {
  const fr = useCurrentFrame();
  const back = 387; // "ورجعت الطيارة للبوابة"
  const taxi = lin(fr, 20, 160, 1040, 1260, outCubic);
  const turn = lin(fr, back, back + 16);
  const ret = lin(fr, back + 10, dur - 6, 0, 760, inOut);
  const x = taxi - ret;
  const bubble = (at: number, out: number, text: string, color: string) => {
    const o = Math.min(lin(fr, at, at + 8), lin(fr, out, out + 8, 1, 0));
    return (
      <div style={{ position: "absolute", left: 980, top: 200, width: 760, opacity: o, transform: `scale(${lin(fr, at, at + 10, 0.8, 1, outCubic)})`, background: "#f4f6fb", color: "#0c1424", borderRadius: 26, padding: "24px 36px", direction: "rtl", fontFamily: "Cairo", fontWeight: 700, fontSize: 50, textAlign: "center", boxShadow: `0 0 0 6px ${color}` }}>
        <div style={{ fontSize: 28, color: "#5a6680" }}>الكابتن</div>
        {text}
      </div>
    );
  };
  return (
    <Stage dur={dur} glow="#22324f">
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <rect x={0} y={800} width={1920} height={280} fill="#141c2b" />
        <line x1={0} y1={860} x2={1920} y2={860} stroke={C.amber} strokeWidth={4} strokeDasharray="60 50" opacity={0.6} />
        {/* terminal and jet bridge */}
        <rect x={60} y={520} width={380} height={280} fill="#1e2a40" />
        {Array.from({ length: 6 }).map((_, i) => <rect key={i} x={90 + i * 58} y={560} width={40} height={140} fill="#33507a" opacity={0.7} />)}
        <rect x={440} y={640} width={220} height={36} fill="#2a3954" />
        <text x={250} y={505} textAnchor="middle" fill={C.dim} fontFamily="monospace" fontSize={30}>GATE B12</text>
        <g transform={`translate(0 ${-6 * Math.sin(turn * Math.PI)})`}>
          <Plane x={x} y={760} s={1} flip={turn > 0.5} />
        </g>
      </svg>
      <Say at={10} x={480} y={110} size={48} width={820}>إنديانابوليس ← شيكاغو</Say>
      <Say at={40} out={180} x={480} y={190} size={36} color={C.dim} width={820}>الراكب ديفرين ويرن</Say>
      {bubble(193, 320, "فيه مشكلة في الراديو", C.amber)}
      {bubble(333, dur, "فيه شي أخطر من كذا", C.red)}
    </Stage>
  );
};

/* ---------- 4. Stranded ---------- */
export const StrandedScene: React.FC<{ dur: number }> = ({ dur }) => {
  const fr = useCurrentFrame();
  const a = lin(fr, 12, 140, 0, 1, outCubic);
  const b = lin(fr, 162, 250, 0, 7000, outCubic);
  const full = 270; // "ومطار ريغان في واشنطن"
  const slots = Array.from({ length: 24 }).map((_, i) => ({ x: 1080 + (i % 6) * 125, y: 520 + Math.floor(i / 6) * 120 }));
  return (
    <Stage dur={dur} glow="#2b1830">
      <div style={{ position: "absolute", left: 90, top: 170, width: 900, direction: "ltr", fontFamily: "monospace", fontWeight: 700, color: C.amber, fontSize: 76, textAlign: "center", whiteSpace: "nowrap", opacity: lin(fr, 8, 18) }}>
        {num(300000 * a)} – {num(400000 * a)}
      </div>
      <Say at={20} x={540} y={285} size={52} width={900}>راكب عالق</Say>
      <div style={{ position: "absolute", left: 90, top: 470, width: 900, textAlign: "center", fontFamily: "monospace", fontWeight: 700, color: C.red, fontSize: 120, opacity: lin(fr, 160, 170) }}>
        +{num(b)}
      </div>
      <Say at={168} x={540} y={630} size={52} width={900}>رحلة تكنسلت يوم الجمعة</Say>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <g opacity={lin(fr, full - 10, full + 6)}>
          <rect x={1020} y={455} width={780} height={500} rx={20} fill="#1a2232" stroke="#34405a" strokeWidth={3} />
          {slots.map((s, i) => (
            <g key={i}>
              <rect x={s.x - 48} y={s.y - 50} width={96} height={100} fill="none" stroke={C.amber} strokeOpacity={0.35} strokeDasharray="8 8" />
              <PlaneTop x={s.x} y={s.y} s={1.05} o={lin(fr, full + 6 + i * 4, full + 12 + i * 4)} color={fr >= 380 ? "#ffb0b0" : "#dfe7f3"} />
            </g>
          ))}
        </g>
      </svg>
      <Say at={full} x={1410} y={330} size={46} width={800}>مطار ريغان · واشنطن</Say>
      <Say at={380} x={1410} y={975} size={46} color="#fff" box={C.red} width={800}>ما بقى مكان لطيارة</Say>
    </Stage>
  );
};

/* ---------- 5. The cause ---------- */
export const CauseScene: React.FC<{ dur: number }> = ({ dur }) => {
  const fr = useCurrentFrame();
  const flood = 93; // "راوتر واحد أرسل بيانات أكثر من اللازم"
  const heat = lin(fr, 200, 316); // "وحمّل أجهزة ... فوق طاقتها"
  const shield = 324; // "ما فيه أي دليل على هجوم إلكتروني"
  const diagram = lin(fr, flood - 12, flood + 4);
  const big = 1 - lin(fr, 78, 92);
  const rate = 1 + lin(fr, flood, 300, 0, 5);
  const packets = Array.from({ length: 40 }).map((_, i) => {
    const t0 = flood + i * (6 / rate) * 3;
    const u = (fr - t0) / 30;
    return u > 0 && u < 1 ? { x: 640 + u * 560, y: 600 + Math.sin(i * 1.7) * 40, i } : null;
  }).filter(Boolean) as { x: number; y: number; i: number }[];
  const shake = heat > 0.4 ? (random(`s${fr}`) - 0.5) * 14 * heat : 0;
  return (
    <Stage dur={dur} glow="#12302a">
      <div style={{ position: "absolute", inset: 0, opacity: big, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center" }}>
        <div style={{ fontFamily: "monospace", fontWeight: 700, fontSize: 180, color: C.green, textShadow: `0 0 30px ${C.green}88` }}>8:15 PM</div>
      </div>
      <Say at={10} out={80} y={720} size={60} color={C.green}>رفعوا الإيقاف</Say>
      <Clock text="8:15 PM" x={120} y={90} size={56} color={C.green} at={88} />
      <svg width={1920} height={1080} style={{ position: "absolute", opacity: diagram }}>
        {/* router */}
        <rect x={400} y={540} width={240} height={110} rx={16} fill="#22324c" stroke="#6b84ad" strokeWidth={4} />
        {[0, 1, 2].map((k) => <line key={k} x1={450 + k * 70} y1={540} x2={440 + k * 80} y2={470} stroke="#6b84ad" strokeWidth={6} strokeLinecap="round" />)}
        {Array.from({ length: 5 }).map((_, k) => <circle key={k} cx={440 + k * 40} cy={615} r={7} fill={(fr + k * 3) % 8 < 4 ? C.green : "#174d34"} />)}
        {packets.map((p) => <rect key={p.i} x={p.x} y={p.y} width={30} height={18} rx={3} fill={C.amber} />)}
        {/* old equipment */}
        <g transform={`translate(${shake} 0)`}>
          <rect x={1220} y={430} width={300} height={360} rx={10} fill={`rgb(${50 + heat * 150},${52 - heat * 20},${60 - heat * 30})`} stroke="#8a8f99" strokeWidth={4} />
          {Array.from({ length: 6 }).map((_, k) => <rect key={k} x={1250} y={460 + k * 50} width={240} height={30} rx={4} fill="#11151d" />)}
          <circle cx={1370} cy={760} r={12} fill={heat > 0.7 && fr % 10 < 5 ? C.red : "#3a3f48"} />
        </g>
        {heat > 0.5 ? <path d="M1370 300 L1430 400 L1310 400 Z" fill={C.amber} opacity={fr % 14 < 9 ? 1 : 0.3} /> : null}
        {heat > 0.5 ? <text x={1370} y={390} textAnchor="middle" fontFamily="monospace" fontWeight={900} fontSize={60} fill="#1a1a1a">!</text> : null}
      </svg>
      <Say at={flood} x={520} y={700} size={44} width={500}>راوتر واحد</Say>
      <Say at={200} x={1370} y={820} size={44} width={600}>أجهزة مراقبة قديمة</Say>
      <Say at={shield} y={930} size={50} color="#fff" box="#1d6b46">لا دليل على هجوم إلكتروني</Say>
    </Stage>
  );
};

/* ---------- 6. The bill ---------- */
export const BillScene: React.FC<{ dur: number }> = ({ dur }) => {
  const fr = useCurrentFrame();
  const money = lin(fr, 160, 268, 0, 50, outCubic);
  const card = 318;
  const one = 1 - lin(fr, card - 12, card);
  const bar = lin(fr, card + 10, card + 70, 0, 1, inOut);
  return (
    <Stage dur={dur} glow="#2d2512">
      <div style={{ position: "absolute", inset: 0, opacity: one }}>
        <Say at={10} y={170} size={52}>شون دافي · وزير النقل</Say>
        <Say at={40} y={260} size={40} color={C.dim}>الأجهزة القديمة بتتعطل مرة ثانية</Say>
        <div style={{ position: "absolute", top: 400, width: 1920, textAlign: "center", fontFamily: "monospace", fontWeight: 700, fontSize: 210, color: C.amber, opacity: lin(fr, 156, 166), textShadow: `0 0 34px ${C.amber}66` }}>
          ${Math.round(money)}B
        </div>
        <Say at={170} y={690} size={56}>خمسين مليار دولار لتجديد النظام</Say>
      </div>
      <div style={{ position: "absolute", inset: 0, opacity: lin(fr, card, card + 12) }}>
        <Say at={card} y={250} size={110} font="Lalezar">يوم وقفت سماء أمريكا</Say>
        <svg width={1920} height={1080} style={{ position: "absolute" }}>
          <line x1={460} y1={600} x2={460 + 1000 * bar} y2={600} stroke={C.red} strokeWidth={14} strokeLinecap="round" />
          <circle cx={460} cy={600} r={16} fill={C.red} />
          {bar > 0.98 ? <circle cx={1460} cy={600} r={16} fill={C.green} /> : null}
        </svg>
        <Clock text="3:54 PM" x={380} y={630} size={54} color={C.red} at={card + 10} />
        <Clock text="8:15 PM" x={1370} y={630} size={54} color={C.green} at={card + 66} />
        <Say at={card + 30} y={500} size={46} color={C.ink}>٤ ساعات و٢١ دقيقة</Say>
        <Say at={card + 40} y={900} size={30} color={C.dim}>المصدر: تقارير NBC News، نوفمبر ٢٠٢٦</Say>
      </div>
    </Stage>
  );
};

export const Blank: React.FC = () => <AbsoluteFill style={{ background: C.bg0 }} />;
