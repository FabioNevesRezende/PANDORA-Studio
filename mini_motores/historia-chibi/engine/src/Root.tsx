import React from "react";
import { Composition } from "remotion";
import { Video } from "./Video";
import storyboard from "../public/storyboard.json";
export const Root: React.FC = () => {
  const m = (storyboard as any).meta;
  return <Composition id="Main" component={Video} durationInFrames={Math.round(m.duration * m.fps)} fps={m.fps} width={m.width} height={m.height} />;
};
