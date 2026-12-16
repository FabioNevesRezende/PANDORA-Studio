import React from "react";
export type ShotProps = { t: number; T: number; d: number };
// life: strength of the automatic push-in (1 = measured default, 0 = none, negative = pull-out)
export type Shot = { id: string; t0: number; t1: number; C: React.FC<ShotProps>; life?: number };
import { SCENES } from "./custom";
export const SHOTS: Shot[] = SCENES;
