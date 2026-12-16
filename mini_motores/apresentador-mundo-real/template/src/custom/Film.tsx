// YOUR film. Phase 8 replaces the starter scene below with one entry per shot of projects/<slug>/storyboard.json.
// Pattern for every shot: a camera preset, the plate, background life, the narrator, the subject, the occluder, at most one doodle.
// Times: t0/t1 are seconds on the whole film; inside C, `t` is the time from the shot start and `T` the film time.
// Captions come from public/words_caption.json automatically (kit/captions.tsx).
import React from "react";
import type { ShotProps, Shot } from "../shots";
import { camPreset, Full } from "../kit/refkit";
// import { All, At, Host, Passer } from "../kit/cena";
// import { Question, Zz, Notes, Bubble, shake } from "../kit/doodles";

type Def = { id: string; t0: number; t1: number; C: React.FC<ShotProps> };
const D: Def[] = [
  // starter: a flat colour card so the engine renders before any asset exists. Replace.
  {
    id: "s01", t0: 0, t1: 5, C: ({ t, T }) => {
      const c = camPreset("push", t, 5, { push: 0.06 });
      return (<>
        <div style={{ position: "absolute", inset: 0, background: "#1b2230" }} />
        {/* real shot example:
        <Full src="s01_plate.png" cam={c} p={0.92} s={1.06} blur={0.5} />
        <All name="s01_cast" cam={c} t={t} life={0.8} />
        <Host id="avatar_talk_mic" cam={c} t={t} box={[540, 775, 470]} alt />  */}
      </>);
    },
  },
];
// life: 0 = the shot sets its own camera (the engine adds no extra push)
export const SHOTS: Shot[] = D.map((d) => ({ id: d.id, t0: d.t0, t1: d.t1, C: d.C, life: 0 }));
export const SCENES = SHOTS;
export type SceneProps = ShotProps;
