import React from "react";
import { AbsoluteFill, staticFile, Easing, Interactive, interpolate, useCurrentFrame } from "remotion";
import { Audio } from "@remotion/media";
import "./fonts";
import { Boy, Wolf } from "./Characters";
import { hillPath, House, Pine, Snow } from "./Scenery";

const GROUND = 870;

export const StormScene: React.FC = () => {
  const frame = useCurrentFrame();
  const c = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
  const pan = interpolate(frame, [244, 374], [0, -760], { ...c, easing: Easing.bezier(0.4, 0, 0.6, 1) });
  const boyX = interpolate(frame, [250, 374], [700, 1480], { ...c, easing: Easing.bezier(0.4, 0, 0.6, 1) });
  const boyWalk = interpolate(frame, [246, 258], [0, 1], c);
  const turned = frame >= 240;
  const wolfX = turned
    ? interpolate(frame, [242, 374], [1000, 1820], { ...c, easing: Easing.bezier(0.4, 0, 0.6, 1) })
    : interpolate(frame, [182, 236], [1720, 1000], { ...c, easing: Easing.bezier(0.2, 0, 0.4, 1) });
  const wolfWalk = turned
    ? interpolate(frame, [242, 252], [0, 1], c)
    : interpolate(frame, [182, 190, 228, 238], [0, 1, 1, 0], c);
  const eyes = interpolate(frame, [150, 170, 180, 195], [0, 1, 1, 0], c);
  const wolfShow = interpolate(frame, [178, 208], [0.15, 1], c);

  return (
    <AbsoluteFill style={{ background: "linear-gradient(#0E1630 0%, #22355E 60%, #3C5682 100%)" }}>
      <Audio name="Sound" src={staticFile("audio/storm.wav")} volume={(f) => interpolate(f, [3, 13, 319, 331], [1, 0.42, 0.42, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })} />
      <Audio name="Narration" from={9} volume={0.72} src={staticFile("audio/vo4.wav")} />
      <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ position: "absolute" }}>
        <g transform={`translate(${pan * 0.3} 0)`}>
          <path d={hillPath(640, 50, 420, 9, 0, -200, 3200)} fill="#2E4470" />
        </g>
        <g transform={`translate(${pan} 0)`}>
          {[150, 520, 1300, 1900, 2700].map((px, i) => (
            <Pine key={px} x={px} y={GROUND - 40 + (i % 2) * 20} s={1.1} color="#1C2C4D" snow />
          ))}
          <House x={2420} y={GROUND} s={1} light={interpolate(frame, [270, 330], [0.3, 1], c)} snow />
          <rect x={-200} y={GROUND - 20} width={3600} height={300} fill="#D8E4F0" />
          <path d={hillPath(GROUND - 16, 6, 120, 2, 0, -200, 3400)} fill="#E8F0F8" />
          <Wolf
            x={wolfX}
            y={GROUND}
            s={0.95}
            flip={!turned}
            phase={wolfX / 26}
            walking={wolfWalk}
            wag={frame > 215 ? frame / 5 : 0}
            glow={1}
            opacity={wolfShow}
          />
          {eyes > 0 ? (
            <g opacity={eyes}>
              <circle cx={1580} cy={735} r={18} fill="rgba(255,200,80,.35)" />
              <circle cx={1580} cy={735} r={6} fill="#FFC94A" />
              <circle cx={1612} cy={738} r={18} fill="rgba(255,200,80,.35)" />
              <circle cx={1612} cy={738} r={6} fill="#FFC94A" />
            </g>
          ) : null}
          <Boy
            x={boyX}
            y={GROUND}
            s={1.05}
            phase={boyX / 32}
            walking={boyWalk}
            mood={frame < 230 ? "worried" : "calm"}
            shiver={frame < 230 ? frame : 0}
          />
        </g>
        <rect x={0} y={0} width={1920} height={1080} fill="url(#vig)" />
        <defs>
          <radialGradient id="vig" cx="50%" cy="55%" r="70%">
            <stop offset="55%" stopColor="rgba(5,10,25,0)" />
            <stop offset="100%" stopColor="rgba(5,10,25,0.75)" />
          </radialGradient>
        </defs>
        <Snow frame={frame} />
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
          backgroundColor: "rgba(10,15,35,0.6)",
          opacity: interpolate(frame, [12, 26, 140, 152], [0, 1, 1, 0], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
          }),
        }}
      >
        ليلة من الليالي، ضاع ياسين في الثلج...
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
          backgroundColor: "rgba(10,15,35,0.6)",
          opacity: interpolate(frame, [196, 210, 358, 372], [0, 1, 1, 0], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
          }),
        }}
      >
        أما الذيب ما خلاهش، ودلّو على طريق الدار
      </Interactive.Div>
    </AbsoluteFill>
  );
};
