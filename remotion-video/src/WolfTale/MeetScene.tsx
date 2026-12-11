import React from "react";
import { AbsoluteFill, staticFile, Easing, Interactive, interpolate, useCurrentFrame } from "remotion";
import { Audio } from "@remotion/media";
import "./fonts";
import { Boy, Wolf } from "./Characters";
import { hillPath, Pine } from "./Scenery";

const GROUND = 860;
const BS = 1.1;
const PIVOT: [number, number] = [1400, 850];
const BLEN = Math.hypot(1400 - 930, 850 - 740);
const A0 = Math.atan2(110, 470);

export const MeetScene: React.FC = () => {
  const frame = useCurrentFrame();
  const c = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
  const boyX = interpolate(frame, [0, 110], [260, 905], { ...c, easing: Easing.bezier(0.3, 0, 0.4, 1) });
  const walking = interpolate(frame, [0, 8, 96, 112], [0.4, 1, 1, 0], c);
  const ang = interpolate(frame, [216, 261], [A0, 0.6], { ...c, easing: Easing.bezier(0.5, 0, 0.3, 1) });
  const end: [number, number] = [PIVOT[0] - Math.cos(ang) * BLEN, PIVOT[1] - Math.sin(ang) * BLEN];
  const reaching = frame >= 198;
  const reach = interpolate(frame, [190, 208], [0, 1], c);
  const handLocal: [number, number] = [
    ((end[0] - boyX) / BS) * reach + 40 * (1 - reach),
    ((end[1] - GROUND) / BS) * reach - 110 * (1 - reach),
  ];
  const lie = interpolate(frame, [290, 312], [1, 0], c);
  const pupX = interpolate(frame, [316, 348], [1150, 1080], { ...c, easing: Easing.bezier(0.3, 0, 0.4, 1) });
  const pupWalk = interpolate(frame, [314, 320, 342, 350], [0, 1, 1, 0], c);
  const mood = frame < 112 ? "calm" : frame < 294 ? "worried" : "happy";

  return (
    <AbsoluteFill style={{ background: "linear-gradient(#7FC6D8 0%, #BFE3D6 60%, #E9F0C8 100%)" }}>
      <Audio name="Sound" src={staticFile("audio/meet.wav")} volume={(f) => interpolate(f, [6, 16, 342, 354], [1, 0.42, 0.42, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })} />
      <Audio name="Narration" from={12} volume={0.72} src={staticFile("audio/vo2.wav")} />
      <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ position: "absolute" }}>
        <circle cx={1740} cy={360} r={80} fill="#FFF6CF" opacity={0.9} />
        <path d={hillPath(620, 40, 420, 2, frame * 0.2)} fill="#8DBFA4" />
        {[120, 420, 1640, 1820].map((px, i) => (
          <Pine key={px} x={px} y={700 + (i % 2) * 20} s={0.9} color="#4F8F74" />
        ))}
        <path d={hillPath(760, 22, 300, 5)} fill="#6FAE7A" />
        <rect x={0} y={GROUND - 20} width={1920} height={300} fill="#5E9E5F" />
        {[60, 340, 610, 1500, 1760].map((px) => (
          <Pine key={px} x={px} y={GROUND} s={1.25} color="#2F6E50" />
        ))}
        {/* rock the branch rests on */}
        <ellipse cx={920} cy={815} rx={54} ry={48} fill="#8A8A94" />
        <ellipse cx={906} cy={800} rx={30} ry={18} fill="#A3A3AE" />
        <Wolf
          x={pupX}
          y={GROUND}
          s={0.62}
          flip
          lie={lie}
          phase={pupX / 24}
          walking={pupWalk}
          wag={frame > 298 ? frame / 3 : 0}
          body="#8C8FA2"
          belly="#E1E3EA"
        />
        {/* branch */}
        <line x1={PIVOT[0]} y1={PIVOT[1]} x2={end[0]} y2={end[1]} stroke="#6B4A33" strokeWidth={30} strokeLinecap="round" />
        <line x1={PIVOT[0] - (PIVOT[0] - end[0]) * 0.55} y1={PIVOT[1] - (PIVOT[1] - end[1]) * 0.55} x2={PIVOT[0] - (PIVOT[0] - end[0]) * 0.55 - 30} y2={PIVOT[1] - (PIVOT[1] - end[1]) * 0.55 - 70} stroke="#6B4A33" strokeWidth={14} strokeLinecap="round" />
        <circle cx={PIVOT[0] - (PIVOT[0] - end[0]) * 0.55 - 34} cy={PIVOT[1] - (PIVOT[1] - end[1]) * 0.55 - 84} r={28} fill="#3F7F4F" />
        <Boy
          x={boyX}
          y={GROUND}
          s={BS}
          phase={boyX / 34}
          walking={walking}
          hand={reaching ? handLocal : null}
          mood={mood}
        />
        <rect x={0} y={1010} width={1920} height={80} fill="#4C8A4F" />
      </svg>
      <Interactive.Div
        name="Caption 1"
        style={{
          position: "absolute",
          left: 260,
          top: 110,
          width: 1400,
          textAlign: "center",
          fontFamily: "Cairo",
          fontWeight: 700,
          fontSize: 60,
          color: "#FFFFFF",
          direction: "rtl",
          padding: "18px 30px",
          borderRadius: 24,
          backgroundColor: "rgba(20,30,50,0.55)",
          opacity: interpolate(frame, [15, 30, 200, 212], [0, 1, 1, 0], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
          }),
        }}
      >
        ياسين لقى ذيب صغير محصور تحت غصن
      </Interactive.Div>
      <Interactive.Div
        name="Caption 2"
        style={{
          position: "absolute",
          left: 260,
          top: 110,
          width: 1400,
          textAlign: "center",
          fontFamily: "Cairo",
          fontWeight: 700,
          fontSize: 60,
          color: "#FFFFFF",
          direction: "rtl",
          padding: "18px 30px",
          borderRadius: 24,
          backgroundColor: "rgba(20,30,50,0.55)",
          opacity: interpolate(frame, [216, 230, 372, 386], [0, 1, 1, 0], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
          }),
        }}
      >
        رفع الغصن بكل قوتو... والذيب الصغير تحرر
      </Interactive.Div>
    </AbsoluteFill>
  );
};
