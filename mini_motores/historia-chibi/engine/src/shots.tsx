import React from "react";
export type ShotProps = { t: number; T: number; d: number };
export type Shot = { id: string; t0: number; t1: number; C: React.FC<ShotProps>; inT?: "cut" | "smear" | "swirl"; inD?: number; outD?: number; push?: number; capY?: number };
// Your film's shot list: one row per storyboard row (id, start/end on the voice-over clock, the shot component,
// the transition in, optional push and caption height). The bundled worked example (18 s, 6 setups, own story) is
// shots/exemplo.tsx: copy its components and patterns into shots/film.tsx and point SHOTS at your film.
import * as K from "./shots/exemplo";
export const SHOTS: Shot[] = K.SHOTS;
