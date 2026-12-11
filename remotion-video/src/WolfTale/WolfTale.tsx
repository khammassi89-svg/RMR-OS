import React from "react";
import { linearTiming, TransitionSeries } from "@remotion/transitions";
import { fade } from "@remotion/transitions/fade";
import { TitleScene } from "./TitleScene";
import { MeetScene } from "./MeetScene";
import { FriendsScene } from "./FriendsScene";
import { StormScene } from "./StormScene";
import { EndScene } from "./EndScene";

// 120 + 270 + 240 + 300 + 240 = 1170 frames, minus 4 fades of 20 = 1090 frames (about 36 s at 30 fps).
export const WolfTale: React.FC = () => (
  <TransitionSeries>
    <TransitionSeries.Sequence name="Title" durationInFrames={120}>
      <TitleScene />
    </TransitionSeries.Sequence>
    <TransitionSeries.Transition presentation={fade()} timing={linearTiming({ durationInFrames: 20 })} />
    <TransitionSeries.Sequence name="Meet" durationInFrames={270}>
      <MeetScene />
    </TransitionSeries.Sequence>
    <TransitionSeries.Transition presentation={fade()} timing={linearTiming({ durationInFrames: 20 })} />
    <TransitionSeries.Sequence name="Friends" durationInFrames={240}>
      <FriendsScene />
    </TransitionSeries.Sequence>
    <TransitionSeries.Transition presentation={fade()} timing={linearTiming({ durationInFrames: 20 })} />
    <TransitionSeries.Sequence name="Storm" durationInFrames={300}>
      <StormScene />
    </TransitionSeries.Sequence>
    <TransitionSeries.Transition presentation={fade()} timing={linearTiming({ durationInFrames: 20 })} />
    <TransitionSeries.Sequence name="End" durationInFrames={240}>
      <EndScene />
    </TransitionSeries.Sequence>
  </TransitionSeries>
);
