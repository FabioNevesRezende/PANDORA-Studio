// Scene helpers used by template/src/custom/Film.tsx (copy the pattern, do not invent a new one).
import React from "react";
import { Cam } from "./motion";
import { Sprite, parts, mv, clamp01 } from "./refkit";
import FACING from "../../public/facing.json";

export type P6 = [string, number, number, number, number, number];
/** the biggest piece of a split layer (a layer with one person has one piece) */
export const big = (name: string): P6 | null => { const ps = parts(name); if (!ps.length) return null; return ps.reduce((a, b) => (b[5] > a[5] ? b : a)); };
/** re-box a piece into [centre x, top, height], keeping its aspect */
export const place = (pt: P6, box: [number, number, number]): P6 => { const [cx, top, hh] = box; const k = hh / (pt[4] - pt[2]); const w = (pt[3] - pt[1]) * k; return [pt[0], cx - w / 2, top, cx + w / 2, top + hh, pt[5]]; };
export const fade = (t: number, a: number, b: number) => clamp01((t - a) / (b - a));

/** every piece of a layer (a crowd image split person by person), each with its own idle phase */
export const All: React.FC<{ name: string; cam: Cam; t: number; p?: number; life?: number; blur?: number; o?: number; dx?: number; dy?: number; s?: number }> =
  ({ name, cam, t, p, life = 1, blur, o, dx = 0, dy = 0, s = 1 }) => (<>{parts(name).map((pt, k) => <Sprite key={k} part={pt} cam={cam} t={t} p={p} life={life} ph={k * 1.7} blur={blur} o={o} dx={dx} dy={dy} s={s} />)}</>);

/** a sprite placed in a box [centre x, top, height] (feet at top + height) */
export const At: React.FC<{ name: string; box: [number, number, number]; cam: Cam; t: number; p?: number; life?: number; blur?: number; o?: number; dx?: number; dy?: number; rot?: number }> =
  ({ name, box, cam, t, p, life = 1, blur, o, dx, dy, rot }) => { const b = big(name); return b ? <Sprite part={place(b, box)} cam={cam} t={t} p={p} life={life} blur={blur} o={o} dx={dx} dy={dy} rot={rot} /> : null; };

/** the narrator in a box; `id` names two pose layers `<id>_1` and `<id>_2`; with alt it swaps pose every `per` seconds (never closer than 0.4 s: that reads as flicker) */
export const Host: React.FC<{ id: string; cam: Cam; t: number; box: [number, number, number]; alt?: boolean; per?: number; p?: number; blur?: number; o?: number }> =
  ({ id, cam, t, box, alt = false, per = 0.9, p, blur, o }) => {
  const a = big(`${id}_1`), b = big(`${id}_2`);
  const use = alt && b && Math.floor(t / per) % 2 === 1 ? b : a;
  if (!use) return null;
  return <Sprite part={place(use, box)} cam={cam} t={t} life={1.2} ph={0.4} p={p} blur={blur} o={o} />;
};

/** Facing of side-view walker sprites (-1 faces screen-left, +1 faces screen-right, 0 faces the camera), from public/facing.json
 *  ({"name": -1|0|1}). A walker is flipped whenever its travel direction disagrees with its facing, so nobody moonwalks. */
const FACE = FACING as Record<string, number>;
/** Walker / passer: ONE directional path t0 -> t1 on the measured ease. No oscillation, no opacity cut: every caller starts and
 *  ends the path off-screen or behind an occluder that is drawn on top. */
export const Passer: React.FC<{ name: string; t: number; cam: Cam; t0: number; t1: number; x0: number; x1: number; h0: number; h1: number; foot0: number; foot1: number; p?: number; blur?: number }> =
  ({ name, t, cam, t0, t1, x0, x1, h0, h1, foot0, foot1, p = 0.95, blur }) => {
  if (t < t0 || t > t1) return null; const b = big(name); if (!b) return null;
  const h = mv(t, t0, t1, h0, h1), foot = mv(t, t0, t1, foot0, foot1), cx = mv(t, t0, t1, x0, x1);
  const f = FACE[name] ?? 0; const dir = Math.sign(x1 - x0);
  return <Sprite part={place(b, [cx, foot - h, h])} cam={cam} t={t} life={0} p={p} blur={blur} flipX={f !== 0 && dir !== 0 && dir !== f} />;
};
