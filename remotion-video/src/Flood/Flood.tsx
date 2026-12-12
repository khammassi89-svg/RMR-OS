import React from "react";
import { AbsoluteFill, random, staticFile, useCurrentFrame } from "remotion";
import { Audio } from "@remotion/media";
import { ALL_WORDS, at, END, FPS } from "./timing";
import { Captions, Car, EndCard, k, Key, Man, moving, track } from "../Shorts/kit";

const C = { skyTop: "#7cb7e3", sky: "#cfe6f2", storm: "#3b4250", stormDark: "#2a2f3a", mount: "#9a7b62", mountDark: "#7b5f49", bank: "#c9a37a", bankDark: "#a9845d", bed: "#e2c79f", stone: "#b9a48a", water: "#8a6a45", waterLight: "#a8885e", foam: "#efe3cf" };
const BED_Y = 1500;              // valley floor
const BANK = { x: 860, y: 1290 }; // edge of the high ground on the right
const TENT = { x: 470, y: BED_Y };
const CROSS = { x: 600, y: BED_Y + 40 };

export const Flood: React.FC = () => {
  const t = useCurrentFrame() / FPS;

  const [cx, cy, z] = track(
    [
      [0, 520, 1380, 1.05],
      [at(1, "بس") - 0.3, 260, 1050, 0.95],
      [at(2, "المطر") - 0.3, 200, 1080, 0.9],
      [at(2, "ويجري") - 0.3, 420, 1380, 0.95],
      [at(3, "تشيل") - 0.3, 600, 1400, 1.25],
      [at(4, "وإذا") - 0.3, 260, 1420, 1.05],
      [at(5, "وأخطر") - 0.3, 620, 1460, 1.25],
      [at(6, "وإذا") - 0.3, 760, 1440, 1.45],
      [at(7, "ولا") - 0.3, 760, 1460, 1.45],
      [at(8, "فتنتظر") - 0.3, 960, 1300, 1.35],
      [at(9, "مبروك") - 0.2, 640, 1330, 0.85],
    ],
    t,
    1.0,
  );
  const Z = z * 1.3;
  const world = `translate(${540 - cx * Z} ${1150 - cy * Z}) scale(${Z})`;

  // ---- weather and water ----
  const storm = k(t, 0.2, at(1, "غيم") + 0.4);
  const rain = k(t, at(2, "المطر") - 0.2, at(2, "المطر") + 0.4) * (1 - k(t, at(9, "مبروك"), at(9, "مبروك") + 1));
  const bolt = (t * 0.7) % 1 < 0.04 || Math.abs(t - at(1, "وبرق")) < 0.12;
  const front = interpolateFront(t);
  const level = 60 * k(t, at(4, "هذي") - 0.4, at(5, "وأخطر") + 1) + 40 * k(t, at(6, "والماي"), at(6, "والماي") + 1.2) - 50 * k(t, at(8, "يهدى"), at(8, "يهدى") + 2.5);
  const flowing = front > -600;
  const murky = k(t, at(4, "عكر") - 0.2, at(4, "عكر") + 0.6);

  // ---- the car ----
  const carIn = k(t, at(5, "تقطع") - 0.6, at(5, "بسيارتك") + 0.2);
  const lift = k(t, at(5, "يرفع") - 0.2, at(5, "ويسحبها"));
  const drift = k(t, at(5, "ويسحبها") - 0.1, at(6, "السقف") + 0.8);
  const carX = 1250 - (1250 - CROSS.x) * carIn + 260 * drift;
  const carY = CROSS.y - 40 * lift - 10 * Math.sin(t * 2) * lift;
  const showCar = t > at(5, "تقطع") - 0.8;
  const windowDown = k(t, at(6, "الشباك") - 0.1, at(6, "الشباك") + 0.4);

  // ---- the man ----
  const manKeys: Key[] = [
    [0, TENT.x + 120, BED_Y + 40, 1],
    [at(3, "تشيل") - 0.2, TENT.x + 140, BED_Y + 50, 0],
    [at(3, "وتطلع") - 0.2, BANK.x + 120, BANK.y + 10, 0],
    [at(9, "مبروك") - 0.2, BANK.x + 60, BANK.y + 10, 1],
  ];
  const [mx, my, mflip] = track(manKeys, t, 1.4);
  const walking = moving(manKeys, t, 1.4);
  const carrying = t > at(3, "تشيل") && t < at(3, "وتطلع") + 1.6;
  const onPhone = t > at(8, "وتتصل") - 0.2;
  const tentGone = k(t, at(3, "تشيل"), at(3, "تشيل") + 0.6);
  const onRoof = k(t, at(6, "وتطلع") - 0.1, at(6, "السقف") + 0.2);
  const driver = t > at(6, "وإذا") - 0.2 && t < at(8, "فتنتظر") + 3;
  const walker = t > at(7, "ولا") - 0.1 && t < at(8, "فتنتظر") - 0.2;
  const fall = k(t, at(7, "يطيحك") - 0.4, at(7, "الأرض"));

  return (
    <AbsoluteFill style={{ background: C.skyTop }}>
      <svg width={1080} height={1920} viewBox="0 0 1080 1920">
        <defs>
          <linearGradient id="fsky" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor={C.skyTop} />
            <stop offset="1" stopColor={C.sky} />
          </linearGradient>
        </defs>
        <g transform={world}>
          <rect x={-1600} y={-700} width={4400} height={1900} fill="url(#fsky)" />
          {/* mountains upstream (left) with the storm over them */}
          <polygon points="-1400,1120 -900,760 -620,900 -300,700 40,1000 300,880 520,1120" fill={C.mount} />
          <polygon points="-300,700 40,1000 -120,1120 -420,1120" fill={C.mountDark} />
          <polygon points="900,1120 1250,900 1500,1000 1800,860 2200,1120" fill={C.mount} opacity={0.8} />
          <g opacity={storm}>
            {[[-700, 640, 260], [-420, 600, 300], [-120, 650, 240], [120, 700, 180]].map(([x, y, r], i) => <ellipse key={i} cx={x} cy={y} rx={r} ry={r * 0.45} fill={i % 2 ? C.storm : C.stormDark} />)}
            {rain > 0 ? Array.from({ length: 60 }).map((_, i) => {
              const x = -900 + random(`rn${i}`) * 1100, y0 = 700 + ((t * 600 + random(`ry${i}`) * 400) % 400);
              return <line key={i} x1={x} y1={y0} x2={x - 10} y2={y0 + 40} stroke="#9fb0c4" strokeWidth={3} opacity={0.7 * rain} />;
            }) : null}
            {bolt ? <polyline points="-380,700 -420,800 -370,810 -430,930" stroke="#fffbe0" strokeWidth={10} fill="none" /> : null}
          </g>
          {/* clear sun over the camp */}
          <circle cx={1000} cy={600} r={70} fill="#fff6d8" />

          {/* ground: wadi bed between banks */}
          <rect x={-1600} y={1120} width={4400} height={2600} fill={C.bank} />
          <polygon points={`-1600,1330 ${BANK.x - 60},1330 ${BANK.x - 30},${BED_Y - 60} -1600,${BED_Y - 60}`} fill={C.bankDark} opacity={0.4} />
          <rect x={-1600} y={BED_Y - 60} width={4400} height={260} fill={C.bed} />
          {/* the high ground on the right */}
          <polygon points={`${BANK.x - 40},${BED_Y + 200} ${BANK.x},${BANK.y} 2800,${BANK.y} 2800,${BED_Y + 200}`} fill={C.bank} />
          <polygon points={`${BANK.x - 40},${BED_Y + 200} ${BANK.x},${BANK.y} ${BANK.x + 60},${BANK.y} ${BANK.x + 20},${BED_Y + 200}`} fill={C.bankDark} />
          {Array.from({ length: 30 }).map((_, i) => (
            <ellipse key={i} cx={-500 + random(`st${i}`) * 1300} cy={BED_Y - 40 + random(`sy${i}`) * 220} rx={10 + random(`sr${i}`) * 16} ry={6} fill={C.stone} />
          ))}
          {/* acacia on the bank */}
          <g transform={`translate(${BANK.x + 330} ${BANK.y})`}>
            <rect x={-6} y={-120} width={12} height={120} fill="#6b4a2d" />
            <ellipse cx={0} cy={-130} rx={110} ry={34} fill="#6f8f3a" />
          </g>

          {/* the tent in the bed, packed away on the warning */}
          {tentGone < 1 ? (
            <g opacity={1 - tentGone} transform={`translate(${TENT.x} ${TENT.y})`}>
              <polygon points="-110,0 110,0 0,-140" fill="#d0533a" />
              <polygon points="0,-140 110,0 20,0" fill="#a83c27" />
              <polygon points="-20,0 20,0 0,-60" fill="#4a2a1d" />
            </g>
          ) : null}
          {carrying ? <rect x={mx - 30} y={my - 190} width={60} height={34} rx={6} fill="#d0533a" /> : null}

          {/* the car crossing, lifted and dragged */}
          {showCar ? (
            <g>
              <Car x={carX} y={carY} flip tilt={lift * (6 + 3 * Math.sin(t * 2.4))} window={windowDown} spin={-t * (carIn < 1 ? 6 : 0)} s={0.9} body="#3d6fa8" dark="#2b5280" />
              {driver ? (
                <Man x={carX + 20} y={carY - 150 * onRoof - 30 * (1 - onRoof)} s={0.75 + 0.1 * onRoof} arm={onRoof ? -150 + Math.sin(t * 10) * 15 : 0} arm2={onRoof ? 150 + Math.sin(t * 10 + 1) * 15 : undefined} o={k(t, at(6, "وإذا") - 0.2, at(6, "تفك"))} />
              ) : null}
            </g>
          ) : null}

          {/* the flood: muddy water running left to right */}
          {flowing ? (
            <g>
              <polygon
                points={[
                  `-1600,${BED_Y + 200}`,
                  `-1600,${BED_Y - 10 - level}`,
                  ...Array.from({ length: 30 }).map((_, i) => {
                    const x = -1600 + ((front + 1600) * i) / 29;
                    return `${x},${BED_Y - 10 - level + Math.sin(i * 1.3 + t * 5) * 8 - (i === 29 ? 0 : 0)}`;
                  }),
                  `${front + 40},${BED_Y + 60}`,
                  `${front},${BED_Y + 200}`,
                ].join(" ")}
                fill={murky > 0.5 ? C.water : C.waterLight}
                opacity={0.95}
              />
              {/* foam at the front and branches in the flow */}
              {Array.from({ length: 8 }).map((_, i) => <circle key={i} cx={front - 20 + random(`fx${i}`) * 50} cy={BED_Y - 10 - level + i * 22} r={14} fill={C.foam} opacity={0.8} />)}
              {Array.from({ length: 6 }).map((_, i) => {
                const x = -900 + ((t * 260 + i * 330) % 1800);
                if (x > front - 40) return null;
                return (
                  <g key={i} transform={`translate(${x} ${BED_Y - level + 10 + (i % 3) * 30}) rotate(${(t * 40 + i * 50) % 360})`} opacity={murky}>
                    <line x1={-40} y1={0} x2={40} y2={0} stroke="#5a3e24" strokeWidth={6} />
                    <line x1={0} y1={0} x2={18} y2={-20} stroke="#5a3e24" strokeWidth={4} />
                  </g>
                );
              })}
              {Array.from({ length: 12 }).map((_, i) => {
                const x = -1200 + ((t * 320 + i * 170) % 2000);
                if (x > front - 60) return null;
                return <path key={i} d={`M${x} ${BED_Y - level + 20 + (i % 4) * 30} q 20 -8 40 0`} stroke={C.foam} strokeWidth={4} fill="none" opacity={0.6} />;
              })}
            </g>
          ) : null}

          {/* the walker who steps into a shallow flow and is knocked down */}
          {walker ? (
            <g>
              <g transform={`rotate(${fall * 80} ${BANK.x - 140} ${BED_Y})`}>
                <Man x={BANK.x - 140} y={BED_Y} s={0.85} arm={-30 - fall * 60} o={0.85} />
              </g>
              <g transform={`translate(${BANK.x - 140} ${BED_Y - 230})`} opacity={k(t, at(7, "ولا") - 0.1, at(7, "ولا") + 0.3)}>
                <circle r={46} fill="#e23b3b" />
                <line x1={-22} y1={-22} x2={22} y2={22} stroke="#fff" strokeWidth={10} />
                <line x1={22} y1={-22} x2={-22} y2={22} stroke="#fff" strokeWidth={10} />
              </g>
            </g>
          ) : null}

          {/* the camper */}
          <Man
            x={mx}
            y={my}
            flip={mflip > 0.5}
            bob={walking ? -Math.abs(Math.sin(t * 9)) * 6 : 0}
            arm={onPhone ? -150 : carrying ? -160 : walking ? Math.sin(t * 9) * 24 : 0}
            arm2={carrying ? 160 : undefined}
            tool={onPhone ? "phone" : "none"}
            s={0.95}
          />
          {onPhone ? [0, 1, 2].map((i) => {
            const u = (t * 1.5 + i / 3) % 1;
            return <path key={i} d={`M${mx + 40 + u * 40} ${my - 200 - u * 30} q 16 16 0 32`} stroke="#fff" strokeWidth={5} fill="none" opacity={1 - u} transform={`rotate(-30 ${mx + 40} ${my - 200})`} />;
          }) : null}
          {/* roar marks on the warning */}
          {t > at(4, "هدير") - 0.2 && t < at(4, "عكر") ? [0, 1, 2].map((i) => {
            const u = (t * 2 + i / 3) % 1;
            return <path key={i} d={`M${front + 60 + u * 100} ${BED_Y - 120 - i * 30} q 20 20 0 40`} stroke="#fff" strokeWidth={6} fill="none" opacity={1 - u} />;
          }) : null}
        </g>
      </svg>
      <Captions t={t} words={ALL_WORDS} />
      <EndCard t={t} title="نجيت من السيل" question="ليش الناس يستهينون بالسيل؟" titleAt={at(9, "مبروك")} questionAt={at(9, "برأيك")} end={END} color="#3d6fa8" shadow="#22446b" />
      <Audio name="Mix" src={staticFile("flood/mix.wav")} />
    </AbsoluteFill>
  );
};

/** Where the flood front is: still far upstream until part 2 says it runs down, then it sweeps the bed. */
function interpolateFront(t: number) {
  const a = at(2, "ويجري") - 0.2, b = at(2, "يوصلك") + 0.6;
  const c = at(4, "هذي") - 0.4, d = at(5, "وأخطر") + 1;
  if (t < a) return -1700;
  const first = -1700 + 1200 * k(t, a, b); // a first trickle reaches the bed near the camp
  return first + 2600 * k(t, c, d);
}
