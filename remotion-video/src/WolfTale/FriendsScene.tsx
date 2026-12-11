import React from "react";
import { AbsoluteFill, staticFile, Interactive, interpolate, useCurrentFrame } from "remotion";
import { Audio } from "@remotion/media";
import "./fonts";
import { Boy, Wolf } from "./Characters";
import { hillPath, Pine } from "./Scenery";

const GROUND = 880;
const SPEED = 14;

export const FriendsScene: React.FC = () => {
  const frame = useCurrentFrame();
  const scroll = frame * SPEED;
  const hop = Math.max(0, Math.sin(((frame - 120) / 34) * Math.PI)) * (frame > 120 && frame < 154 ? 120 : 0);

  return (
    <AbsoluteFill style={{ background: "linear-gradient(#F7B267 0%, #F7D08A 45%, #FBE7B5 100%)" }}>
      <Audio name="Sound" src={staticFile("audio/friends.wav")} volume={(f) => interpolate(f, [9, 19, 209, 221], [1, 0.42, 0.42, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })} />
      <Audio name="Narration" from={15} volume={0.72} src={staticFile("audio/vo3.wav")} />
      <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ position: "absolute" }}>
        <circle cx={1560} cy={440} r={130} fill="#FFF1C1" opacity={0.95} />
        <path d={hillPath(560, 60, 520, 3, scroll * 0.12)} fill="#D9A27A" />
        <path d={hillPath(690, 45, 360, 7, scroll * 0.35)} fill="#B9B36B" />
        {[0, 1, 2, 3, 4, 5].map((i) => {
          const px = ((i * 420 - scroll * 0.6) % 2520 + 2520) % 2520 - 300;
          return <Pine key={i} x={px} y={770} s={0.75} color="#7F9A54" />;
        })}
        <rect x={0} y={GROUND - 30} width={1920} height={260} fill="#9DB55E" />
        {[0, 1, 2, 3, 4, 5, 6, 7, 8].map((i) => {
          const px = ((i * 260 - scroll) % 2340 + 2340) % 2340 - 200;
          return (
            <path key={i} d={`M ${px} ${GROUND + 60} q 10 -40 20 0 q 10 -30 20 0 q 10 -40 20 0`} fill="#7E9B45" />
          );
        })}
        {/* stone they jump over */}
        <ellipse cx={1700 - (frame - 60) * SPEED} cy={GROUND - 10} rx={50} ry={30} fill="#9C8E7E" />
        <Boy x={760} y={GROUND} s={1.05} phase={scroll / 30} walking={hop ? 0.3 : 1} mood="happy" lift={hop} />
        <Wolf x={1110} y={GROUND} s={0.95} phase={frame * 0.42} walking={1} run wag={frame / 4} />
        <rect x={0} y={1020} width={1920} height={70} fill="#8BA650" />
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
          backgroundColor: "rgba(90,50,30,0.5)",
          opacity: interpolate(frame, [12, 26, 108, 120], [0, 1, 1, 0], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
          }),
        }}
      >
        من النهار هاذاك، ولاو صحاب ما يتفارقوش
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
          backgroundColor: "rgba(90,50,30,0.5)",
          opacity: interpolate(frame, [126, 140, 228, 240], [0, 1, 1, 0], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
          }),
        }}
      >
        يجريو في السهول، ويكبرو مع بعضهم
      </Interactive.Div>
    </AbsoluteFill>
  );
};
