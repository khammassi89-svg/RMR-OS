import { Composition, Folder } from "remotion";
import { MyComposition } from "./Composition";
import { WolfTale } from "./WolfTale/WolfTale";
import { TitleScene } from "./WolfTale/TitleScene";
import { MeetScene } from "./WolfTale/MeetScene";
import { FriendsScene } from "./WolfTale/FriendsScene";
import { StormScene } from "./WolfTale/StormScene";
import { EndScene } from "./WolfTale/EndScene";
import { GroundStop } from "./GroundStop/GroundStop";
import { TOTAL } from "./GroundStop/timing";
import { Oasis } from "./Oasis/Oasis";
import { TOTAL as OASIS_TOTAL } from "./Oasis/timing";
import { HyenaShort } from "./Hyena/Hyena";
import { TOTAL as HYENA_TOTAL } from "./Hyena/timing";
import { Sand } from "./Sand/Sand";
import { TOTAL as SAND_TOTAL } from "./Sand/timing";
import { Flood } from "./Flood/Flood";
import { TOTAL as FLOOD_TOTAL } from "./Flood/timing";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <MyComposition />
      <Folder name="WolfTale-Scenes">
        <Composition id="WolfTale-Title" component={TitleScene} width={1920} height={1080} fps={30} durationInFrames={120} />
        <Composition id="WolfTale-Meet" component={MeetScene} width={1920} height={1080} fps={30} durationInFrames={390} />
        <Composition id="WolfTale-Friends" component={FriendsScene} width={1920} height={1080} fps={30} durationInFrames={240} />
        <Composition id="WolfTale-Storm" component={StormScene} width={1920} height={1080} fps={30} durationInFrames={375} />
        <Composition id="WolfTale-End" component={EndScene} width={1920} height={1080} fps={30} durationInFrames={290} />
      </Folder>
      <Composition id="WolfTale" component={WolfTale} width={1920} height={1080} fps={30} durationInFrames={1335} />
      <Composition id="GroundStop" component={GroundStop} width={1920} height={1080} fps={30} durationInFrames={TOTAL} />
      <Composition id="Oasis" component={Oasis} width={1080} height={1920} fps={30} durationInFrames={OASIS_TOTAL} />
      <Composition id="Hyena" component={HyenaShort} width={1080} height={1920} fps={30} durationInFrames={HYENA_TOTAL} />
      <Composition id="Sand" component={Sand} width={1080} height={1920} fps={30} durationInFrames={SAND_TOTAL} />
      <Composition id="Flood" component={Flood} width={1080} height={1920} fps={30} durationInFrames={FLOOD_TOTAL} />
    </>
  );
};
