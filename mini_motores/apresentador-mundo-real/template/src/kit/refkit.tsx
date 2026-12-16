// Motion kit measured on the style's reference numbers (see reference/ANIMATION_CURVE_PRESETS.json and guia/camera-e-movimento.md).
// - E(): the measured ease (21-point table, public/refease.json); no linear moves anywhere
// - camPreset(): the camera moves (push, punch_out, seek_jerk, impact_shake, pan, pull_back, camera_pass)
// - Full/Sprite: full-frame or bbox-placed image cards with idle life (breath, sway around the feet, bob), 2.5D depth
import React from "react";
import { Img, staticFile } from "remotion";
import { Layer, Cam, W, H } from "./motion";
import EASE from "../../public/refease.json";
import PARTS from "../../public/parts.json";

const EZ = EASE as number[];
export const PARTSv = PARTS as unknown as Record<string, [string, number, number, number, number, number][]>;
export const clamp01 = (v: number) => Math.min(1, Math.max(0, v));
/** the measured ease (interpolated table, monotone) */
export const E = (u: number) => { u = clamp01(u); const x = u * (EZ.length - 1); const i = Math.min(EZ.length - 2, Math.floor(x)); return EZ[i] + (EZ[i + 1] - EZ[i]) * (x - i); };
/** move a->b between t0 and t1 on the measured ease */
export const mv = (t: number, t0: number, t1: number, a: number, b: number) => a + (b - a) * E((t - t0) / (t1 - t0 || 1));
/** keyframes on the measured ease: [[t, v], ...] */
export const kf = (t: number, keys: [number, number][]) => {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 0; i < keys.length - 1; i++) if (t <= keys[i + 1][0]) return mv(t, keys[i][0], keys[i + 1][0], keys[i][1], keys[i + 1][1]);
  return keys[keys.length - 1][1];
};

export type CamPreset = "hold" | "push" | "punch_out" | "seek_jerk" | "impact_shake" | "pan" | "pull_back" | "camera_pass";
export type CamOpts = { push?: number; amp?: number; dur?: number; px?: number; dir?: 1 | -1; at?: number };
/**
 * The camera of one shot at local time t (seconds from the shot start), d = shot length.
 * Numbers come from reference/ANIMATION_CURVE_PRESETS.json:
 *  push 4-11 % over the shot | punch_out 1.335 -> 1.0 in 6 frames (video opening only) | seek_jerk 6 % push + 5-14 px shudder (raw)
 *  impact_shake 10-30 px decaying over 0.6-1.6 s (`at` = impact time) | pan 180-650 px | pull_back 1.2 -> 1.0 in 0.25 s | camera_pass 0.28 s whip-in, then light shake.
 * `extra` adds your own offsets (x, y, z multiplier, roll) on top.
 */
export const camPreset = (name: CamPreset, t: number, d: number, o: CamOpts = {}, extra?: Partial<Cam>): Cam => {
  let x = 0, y = 0, z = 1, r = 0;
  const u = clamp01(t / (d || 1));
  const shudder = (amp: number, tt: number) => amp * (Math.sin(tt * 71) * 0.6 + Math.sin(tt * 53 + 1.3) * 0.4);
  switch (name) {
    case "push": z = 1 + (o.push ?? 0.06) * E(u); break;
    case "punch_out": z = 1 + (1.335 - 1) * (1 - E(t / 0.2)) + (o.push ?? 0.03) * E(u); break;
    case "seek_jerk": z = 1 + (o.push ?? 0.06) * E(u); x = shudder(o.amp ?? 9, t); break;
    case "impact_shake": { const at = o.at ?? 0, dur = o.dur ?? 1.0, k = Math.max(0, 1 - (t - at) / dur); if (t >= at) { x = k * k * shudder(o.amp ?? 18, t); y = k * k * (o.amp ?? 18) * Math.cos(t * 53); } z = 1 + (o.push ?? 0.04) * E(u); break; }
    case "pan": x = (o.dir ?? 1) * (o.px ?? 300) * E(u); z = 1 + (o.push ?? 0.02) * E(u); break;
    case "pull_back": z = 1 + 0.2 * (1 - E(t / 0.25)) + (o.push ?? 0.02) * E(u); break;
    case "camera_pass": x = (o.dir ?? 1) * 540 * (1 - E(t / 0.28)); if (t > 0.28) x += shudder(o.amp ?? 6, t); z = 1 + (o.push ?? 0.03) * E(u); break;
    default: break;
  }
  return { x: x + (extra?.x ?? 0), y: y + (extra?.y ?? 0), z: z * (extra?.z ?? 1), r: r + (extra?.r ?? 0), ry: extra?.ry, rx: extra?.rx };
};

/** full-frame card (plate or occluder) */
export const Full: React.FC<{ src: string; cam: Cam; p?: number; s?: number; dx?: number; dy?: number; o?: number; blur?: number; rot?: number; ox?: number; oy?: number; clip?: [number, number] }> =
  ({ src, cam, p = 1, s = 1, dx = 0, dy = 0, o, blur, rot = 0, ox = 0.5, oy = 0.5, clip }) => (
  <Layer cam={cam} p={p} html o={o} blur={blur}>
    <Img src={staticFile("img/" + src)} style={{ position: "absolute", left: (W - W * s) * ox + dx, top: (H - H * s) * oy + dy, width: W * s, height: H * s, objectFit: "cover",
      transform: rot ? `rotate(${rot}deg)` : undefined, transformOrigin: `${ox * 100}% ${oy * 100}%`,
      clipPath: clip ? `inset(0 ${100 - clip[1] * 100}% 0 ${clip[0] * 100}%)` : undefined }} />
  </Layer>
);
/** a split character sprite at its bbox, with idle life; dx/dy/s/rot add motion; sway pivots at the feet */
export const Sprite: React.FC<{ part: [string, number, number, number, number, number]; cam: Cam; t: number; p?: number; dx?: number; dy?: number; s?: number; rot?: number;
  life?: number; ph?: number; o?: number; blur?: number; flipX?: boolean; bob?: number }> =
  ({ part, cam, t, p = 1, dx = 0, dy = 0, s = 1, rot = 0, life = 1, ph = 0, o, blur, flipX, bob = 0 }) => {
  const [src, x0, y0, x1, y1] = part;
  const w = x1 - x0, h = y1 - y0;
  const br = 1 + 0.008 * life * Math.sin((t + ph) * 2.2);
  const sw = life * (Math.sin((t + ph) * 1.05) * 0.55 + Math.sin((t + ph) * 2.6) * 0.18);
  const bb = Math.abs(Math.sin((t + ph) * 6.5)) * bob;
  return (
    <Layer cam={cam} p={p} html o={o} blur={blur}>
      <Img src={staticFile("img/" + src)} style={{ position: "absolute", left: x0 + dx, top: y0 + dy - bb, width: w, height: h,
        transformOrigin: "50% 100%", transform: `rotate(${sw + rot}deg) scale(${(flipX ? -1 : 1) * s}, ${s * br})` }} />
    </Layer>
  );
};
export const parts = (name: string) => PARTSv[name] ?? [];
