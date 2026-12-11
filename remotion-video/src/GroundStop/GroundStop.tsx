import React from "react";
import { AbsoluteFill, Sequence, staticFile } from "remotion";
import { Audio } from "@remotion/media";
import { SCENES, f } from "./timing";
import { BillScene, Blank, BoardScene, CabinScene, CauseScene, RadarScene, StrandedScene, TitleScene } from "./Scenes";

const LIST = [TitleScene, RadarScene, BoardScene, CabinScene, StrandedScene, CauseScene, BillScene];

// The sound (effects, music and the Saudi narration from gemini-tts) is one mixed file:
// scripts/gen_groundstop_audio.py builds public/groundstop/mix.wav.
export const GroundStop: React.FC = () => (
  <AbsoluteFill>
    <Blank />
    {LIST.map((Scene, i) => {
      const from = f(SCENES[i]);
      const dur = f(SCENES[i + 1]) - from;
      return (
        <Sequence key={i} from={from} durationInFrames={dur} name={`Scene ${i}`}>
          <Scene dur={dur} />
        </Sequence>
      );
    })}
    <Audio name="Mix" src={staticFile("groundstop/mix.wav")} />
  </AbsoluteFill>
);
