import React from "react";
import { AbsoluteFill, staticFile, Easing, Interactive, interpolate, useCurrentFrame } from "remotion";
import { Audio } from "@remotion/media";
import "./fonts";
import { Boy, Wolf } from "./Characters";
import { hillPath, House, Snow, Stars } from "./Scenery";

const GROUND = 880;

export const EndScene: React.FC = () => {
  const frame = useCurrentFrame();
  const howl = interpolate(frame, [40, 62, 130, 150], [0, 1, 1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill style={{ background: "linear-gradient(#0F1638 0%, #26306A 60%, #49508A 100%)" }}>
      <Audio name="Sound" src={staticFile("audio/end.wav")} volume={(f) => interpolate(f, [144, 154, 276, 288], [1, 0.42, 0.42, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })} />
      <Audio name="Narration" from={150} volume={0.72} src={staticFile("audio/vo5.wav")} />
      <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ position: "absolute" }}>
        <Stars n={80} seed="end" frame={frame} maxY={650} />
        <circle cx={1480} cy={300} r={230} fill="rgba(255,240,200,.1)" />
        <circle cx={1480} cy={300} r={165} fill="#FFF3D2" />
        <path d="M 1000 1200 L 1000 820 Q 1250 620 1500 660 Q 1720 700 2000 800 L 2000 1200 Z" fill="#D0DCEC" />
        <Wolf x={1460} y={655} s={0.85} howl={howl} wag={frame / 7} />
        <rect x={0} y={GROUND - 20} width={1920} height={300} fill="#DCE6F2" />
        <House x={420} y={GROUND} s={1.05} light={1} snow />
        <Boy x={680} y={GROUND} s={1} mood="happy" wave={frame > 200 ? (frame - 200) / 4 : null} />
        <path d={hillPath(1000, 12, 200, 3)} fill="#C2D0E4" />
        <Snow frame={frame} n={70} wind={0.6} />
      </svg>
      <Interactive.Div
        name="Moral"
        style={{
          position: "absolute",
          left: 160,
          top: 120,
          width: 1000,
          textAlign: "center",
          fontFamily: "Cairo",
          fontWeight: 700,
          fontSize: 64,
          color: "#FFFFFF",
          direction: "rtl",
          opacity: interpolate(frame, [146, 166], [0, 1], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
          }),
        }}
      >
        الصحبة الحقيقية... ما تتنساش
      </Interactive.Div>
      <Interactive.Div
        name="The end"
        style={{
          position: "absolute",
          left: 160,
          top: 230,
          width: 1000,
          textAlign: "center",
          fontFamily: "Lalezar",
          fontSize: 150,
          color: "#FFE7B8",
          direction: "rtl",
          opacity: interpolate(frame, [252, 272], [0, 1], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
          }),
          scale: interpolate(frame, [252, 282], [0.8, 1], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
            easing: Easing.spring({ damping: 200 }),
            output: "perceptual-scale",
          }),
        }}
      >
        النهاية
      </Interactive.Div>
    </AbsoluteFill>
  );
};
