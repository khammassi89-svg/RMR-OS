import React from "react";
import { AbsoluteFill, staticFile, Easing, Interactive, interpolate, useCurrentFrame } from "remotion";
import { Audio } from "@remotion/media";
import "./fonts";
import { Wolf } from "./Characters";
import { hillPath, Stars } from "./Scenery";

export const TitleScene: React.FC = () => {
  const frame = useCurrentFrame();
  const howl = interpolate(frame, [25, 45, 95, 112], [0, 1, 1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill style={{ background: "linear-gradient(#141238 0%, #2B2160 55%, #5B3A78 100%)" }}>
      <Audio name="Sound" src={staticFile("audio/title.wav")} volume={(f) => interpolate(f, [0, 10, 114, 126], [1, 0.42, 0.42, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })} />
      <Audio name="Narration" from={6} volume={0.72} src={staticFile("audio/vo1.wav")} />
      <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ position: "absolute" }}>
        <Stars n={90} seed="title" frame={frame} maxY={700} />
        <circle cx={1380} cy={330} r={210} fill="rgba(255,240,200,.12)" />
        <circle cx={1380} cy={330} r={150} fill="#FFF3D2" />
        <circle cx={1330} cy={300} r={22} fill="rgba(200,190,160,.35)" />
        <circle cx={1420} cy={380} r={14} fill="rgba(200,190,160,.3)" />
        <path d={hillPath(760, 50, 380, 1)} fill="#251C4E" />
        <path d="M 1050 1200 L 1050 760 Q 1300 560 1560 620 Q 1760 670 2000 760 L 2000 1200 Z" fill="#1A1438" />
        <Wolf x={1400} y={612} s={0.9} howl={howl} wag={frame / 8} body="#1A1438" belly="#1A1438" />
        <path d={hillPath(900, 30, 300, 4)} fill="#120E2A" />
      </svg>
      <Interactive.Div
        name="Title"
        style={{
          position: "absolute",
          left: 160,
          top: 300,
          width: 900,
          textAlign: "center",
          fontFamily: "Lalezar",
          fontSize: 190,
          color: "#FFE7B8",
          direction: "rtl",
          opacity: interpolate(frame, [8, 30], [0, 1], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
            easing: Easing.bezier(0.16, 1, 0.3, 1),
          }),
          translate: interpolate(frame, [8, 40], ["0px 40px", "0px 0px"], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
            easing: Easing.bezier(0.16, 1, 0.3, 1),
          }),
        }}
      >
        الطفل والذيب
      </Interactive.Div>
      <Interactive.Div
        name="Subtitle"
        style={{
          position: "absolute",
          left: 160,
          top: 560,
          width: 900,
          textAlign: "center",
          fontFamily: "Cairo",
          fontWeight: 700,
          fontSize: 60,
          color: "#C9B8F0",
          direction: "rtl",
          opacity: interpolate(frame, [30, 55], [0, 1], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
            easing: Easing.bezier(0.16, 1, 0.3, 1),
          }),
        }}
      >
        حكاية صحبة ومغامرة
      </Interactive.Div>
    </AbsoluteFill>
  );
};
