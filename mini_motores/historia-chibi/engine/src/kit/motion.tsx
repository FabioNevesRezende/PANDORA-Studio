import React from "react";
import { clamp } from "./ink";

export const W = 1080, H = 1920;
import { curve } from "./curves";
// eases are the measured curves (kit/curves.ts); "in" mirrors the measured ease-out
export const ease = {
  io: (t: number) => curve("io", t),
  out: (t: number) => curve("out", t),
  in: (t: number) => 1 - curve("out", 1 - clamp(t)),
  sine: (t: number) => 0.5 - 0.5 * Math.cos(Math.PI * clamp(t)),
  antic: (t: number) => curve("antic", t),
  dolly: (t: number) => curve("dolly", t),
  snap: (t: number) => curve("snap", t),
};
export const prog = (t: number, a: number, b: number) => clamp((t - a) / (b - a));
// piecewise table lookup with smooth interpolation: keys [[t, v], ...]
export function pw(t: number, keys: [number, number][], e = ease.io): number {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 0; i < keys.length - 1; i++) {
    const [t0, v0] = keys[i], [t1, v1] = keys[i + 1];
    if (t <= t1) return v0 + (v1 - v0) * e((t - t0) / (t1 - t0 || 1));
  }
  return keys[keys.length - 1][1];
}
// pose snap with spring overshoot: 0 before t0, overshoots then settles to 1
export function snap(t: number, t0: number, k = 22, damp = 6.5): number {
  if (t < t0) return 0;
  const x = t - t0;
  return 1 - Math.exp(-damp * x) * Math.cos(k * x);
}
// breathing / idle loop
export const breathe = (t: number, per = 3.2, amp = 1) => Math.sin((t / per) * Math.PI * 2) * amp;
// blink: returns eye openness 0..1, blinking every `per` s for ~0.12 s
export function blink(t: number, per = 2.7, off = 0): number {
  const ph = ((t + off) % per + per) % per;
  if (ph < 0.06) return 1 - ph / 0.06;
  if (ph < 0.13) return (ph - 0.06) / 0.07;
  return 1;
}
// discrete pick by time: returns the value of the last key with t >= key t
export function at<T>(t: number, keys: [number, T][]): T {
  let v = keys[0][1];
  for (const [k, x] of keys) if (t >= k) v = x;
  return v;
}

// TRUE 3D CAMERA. Every Layer is a flat 2D card placed in 3D space at the depth that gives parallax factor p
// (p<1 far, 1 focal plane, >1 near), seen through one perspective camera that pans, dollies and orbits.
// cam: x,y pan at the focal plane (px), z = apparent zoom of the focal plane, r roll, ry yaw, rx pitch (deg).
export type Cam = { x: number; y: number; z: number; r?: number; ry?: number; rx?: number };
export const FOCAL = 2200;
export type Life = { yaw: number; pitch: number; roll: number; dx: number; dy: number; zoom: number };
export const LifeCtx = React.createContext<Life>({ yaw: 0, pitch: 0, roll: 0, dx: 0, dy: 0, zoom: 1 });
export const Layer: React.FC<{ cam: Cam; p?: number; blur?: number; children: React.ReactNode; cx?: number; cy?: number; html?: boolean; o?: number }> = ({ cam, p = 1, blur = 0, children, html, o }) => {
  const L = React.useContext(LifeCtx);
  const F = FOCAL;
  const z = Math.max(0.2, cam.z * L.zoom);
  const zL = F - F / p; // card depth: positive = towards the camera
  let dz = F * (1 - 1 / z); // dolly that makes the focal plane appear z times larger
  if (zL + dz > 0.9 * F) dz = 0.9 * F - zL; // never let a near card pass the lens
  const tf = `perspective(${F}px) rotateX(${(cam.rx ?? 0) + L.pitch}deg) rotateY(${(cam.ry ?? 0) + L.yaw}deg) rotateZ(${(cam.r ?? 0) + L.roll}deg) translate3d(${-cam.x - L.dx}px, ${-cam.y - L.dy}px, ${dz}px) translateZ(${zL}px) scale(${1 / p})`;
  return (
    <div style={{ position: "absolute", left: 0, top: 0, width: W, height: H, transform: tf, transformOrigin: `${W / 2}px ${H / 2}px`, filter: blur > 0.3 ? `blur(${(blur * 1.6).toFixed(1)}px)` : undefined, willChange: "transform", opacity: o }}>
      {html ? children : <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>{children}</svg>}
    </div>
  );
};
// a flat full-frame card with no camera (for shots that are pure 2D effects)
export const Flat: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <div style={{ position: "absolute", left: 0, top: 0, width: W, height: H }}>
    <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>{children}</svg>
  </div>
);
// shared blur defs b1..b12 (layer depth of field)
export const BlurDefs: React.FC = () => (
  <>
    {Array.from({ length: 12 }, (_, i) => (
      <filter key={i} id={`b${i + 1}`} x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation={(i + 1) * 1.6} /></filter>
    ))}
    {Array.from({ length: 10 }, (_, i) => (
      <filter key={"h" + i} id={`mh${i + 1}`} x="-30%" y="-5%" width="160%" height="110%"><feGaussianBlur stdDeviation={`${(i + 1) * 9} 1`} /></filter>
    ))}
    {Array.from({ length: 10 }, (_, i) => (
      <filter key={"v" + i} id={`mv${i + 1}`} x="-5%" y="-30%" width="110%" height="160%"><feGaussianBlur stdDeviation={`1 ${(i + 1) * 9}`} /></filter>
    ))}
  </>
);
