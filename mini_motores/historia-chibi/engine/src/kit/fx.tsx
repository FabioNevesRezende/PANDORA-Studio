import React from "react";
import { Layer, Cam, W, H } from "./motion";

// Secondary-motion library: every setup gets 2-4 of these so something is always alive (dust in the light,
// candle flicker, steam, impact puffs, speed lines, sweat drops, god rays). No shimmer, no flashes.
const rnd = (i: number, n: number) => { const v = Math.sin(i * 12.9898 + n * 78.233) * 43758.5453; return v - Math.floor(v); };

export const Dust: React.FC<{ cam: Cam; T: number; p?: number; n?: number; c?: string; o?: number; size?: number; blur?: number }> = ({ cam, T, p = 0.8, n = 26, c = "#fff3d6", o = 0.55, size = 3, blur = 0 }) => (
  <Layer cam={cam} p={p} blur={blur}>
    {Array.from({ length: n }, (_, i) => {
      const sp = 10 + rnd(i, 1) * 26;
      const x = ((rnd(i, 2) * 1300 + T * sp * (rnd(i, 3) < 0.5 ? 1 : -1)) % 1300 + 1300) % 1300 - 110;
      const y = ((rnd(i, 4) * 2100 - T * sp * 0.7) % 2100 + 2100) % 2100 - 90 + Math.sin(T * (0.7 + rnd(i, 5)) + i) * 16;
      return <circle key={i} cx={x} cy={y} r={size * (0.6 + rnd(i, 6) * 1.2)} fill={c} opacity={o * (0.45 + 0.55 * (0.5 + 0.5 * Math.sin(T * 1.6 + i)))} />;
    })}
  </Layer>
);

// warm candle light: a flickering radial glow (place over each flame)
export const CandleGlow: React.FC<{ cam: Cam; T: number; p?: number; pts: [number, number][]; r?: number; c?: string; o?: number }> = ({ cam, T, p = 0.6, pts, r = 150, c = "255,190,90", o = 0.55 }) => (
  <Layer cam={cam} p={p} html>
    {pts.map(([x, y], i) => {
      const f = 0.8 + 0.12 * Math.sin(T * 13 + i * 2.1) + 0.08 * Math.sin(T * 29 + i);
      return <div key={i} style={{ position: "absolute", left: x - r, top: y - r, width: 2 * r, height: 2 * r, borderRadius: "50%", background: `radial-gradient(circle, rgba(${c},${o * f}) 0%, rgba(${c},${0.25 * o * f}) 35%, rgba(${c},0) 70%)`, mixBlendMode: "screen", transform: `scale(${0.95 + 0.08 * f})` }} />;
    })}
  </Layer>
);

// steam wisps rising from a point
export const Steam: React.FC<{ cam: Cam; T: number; p?: number; x: number; y: number; w?: number; n?: number; o?: number }> = ({ cam, T, p = 1, x, y, w = 160, n = 7, o = 0.35 }) => (
  <Layer cam={cam} p={p} blur={2.5}>
    {Array.from({ length: n }, (_, i) => {
      const ph = ((T * 0.45 + i / n) % 1);
      const xx = x + (rnd(i, 1) - 0.5) * w + Math.sin(T * 2 + i) * 22 * ph;
      const yy = y - ph * 320;
      return <ellipse key={i} cx={xx} cy={yy} rx={22 + ph * 50} ry={30 + ph * 60} fill="#ffffff" opacity={o * Math.sin(Math.PI * ph)} />;
    })}
  </Layer>
);

// impact puff: cartoon dust cloud ring expanding from a point at time t0
export const Puff: React.FC<{ cam: Cam; T: number; t0: number; x: number; y: number; s?: number; p?: number; c?: string }> = ({ cam, T, t0, x, y, s = 1, p = 1, c = "#efe6d8" }) => {
  const u = (T - t0) / 0.55;
  if (u < 0 || u > 1) return null;
  return (
    <Layer cam={cam} p={p}>
      {Array.from({ length: 9 }, (_, i) => {
        const a = (i / 9) * Math.PI * 2 + 0.3;
        const d = (40 + 220 * Math.pow(u, 0.6)) * s;
        return <circle key={i} cx={x + Math.cos(a) * d} cy={y + Math.sin(a) * d * 0.45} r={(60 - 40 * u) * s} fill={c} stroke="#2a2a30" strokeWidth={5} opacity={1 - u} />;
      })}
    </Layer>
  );
};

// speed / impact lines bursting around a centre (emphasis lines)
export const Burst: React.FC<{ cam: Cam; T: number; t0: number; x: number; y: number; r0?: number; r1?: number; n?: number; dur?: number; c?: string; p?: number }> = ({ cam, T, t0, x, y, r0 = 260, r1 = 520, n = 14, dur = 0.4, c = "#ffffff", p = 1 }) => {
  const u = (T - t0) / dur;
  if (u < 0 || u > 1) return null;
  return (
    <Layer cam={cam} p={p}>
      {Array.from({ length: n }, (_, i) => {
        const a = (i / n) * Math.PI * 2 + rnd(i, 3) * 0.3;
        const a0 = r0 + (r1 - r0) * u, a1 = a0 + 90 * (1 - u);
        return <line key={i} x1={x + Math.cos(a) * a0} y1={y + Math.sin(a) * a0} x2={x + Math.cos(a) * a1} y2={y + Math.sin(a) * a1} stroke={c} strokeWidth={10 * (1 - u) + 2} strokeLinecap="round" opacity={1 - u} />;
      })}
    </Layer>
  );
};

// a sweat drop that pops off a head and falls
export const Sweat: React.FC<{ cam: Cam; T: number; t0: number; x: number; y: number; p?: number; s?: number }> = ({ cam, T, t0, x, y, p = 1, s = 1 }) => {
  const u = T - t0;
  if (u < 0 || u > 1.1) return null;
  const yy = y + 180 * u * u * s, xx = x + 30 * u * s;
  const sc = u < 0.12 ? u / 0.12 : 1;
  return (
    <Layer cam={cam} p={p}>
      <g transform={`translate(${xx} ${yy}) scale(${sc * s})`} opacity={u > 0.85 ? (1.1 - u) / 0.25 : 1}>
        <path d="M0,-38 C14,-14 22,0 22,12 A22,22 0 0 1 -22,12 C-22,0 -14,-14 0,-38 Z" fill="#bfe6ff" stroke="#2a2a30" strokeWidth={5} />
        <ellipse cx={-7} cy={8} rx={5} ry={9} fill="#ffffff" />
      </g>
    </Layer>
  );
};

// soft god rays rotating slowly from a point (for spotlights / beams)
export const Rays: React.FC<{ cam: Cam; T: number; x: number; y: number; n?: number; o?: number; c?: string; p?: number; spread?: number; down?: boolean }> = ({ cam, T, x, y, n = 7, o = 0.18, c = "255,250,235", p = 0.7, spread = 50, down = true }) => (
  <Layer cam={cam} p={p} html>
    {Array.from({ length: n }, (_, i) => {
      const a = (down ? 90 : -90) + (i - (n - 1) / 2) * (spread / n) + Math.sin(T * 0.4 + i) * 3;
      return <div key={i} style={{ position: "absolute", left: x, top: y, width: 2400, height: 70 + 50 * rnd(i, 2), transformOrigin: "0 50%", transform: `rotate(${a}deg)`, background: `linear-gradient(90deg, rgba(${c},${o * (0.6 + 0.4 * Math.sin(T * 1.3 + i * 1.7))}) 0%, rgba(${c},0) 85%)`, mixBlendMode: "screen", filter: "blur(10px)" }} />;
    })}
  </Layer>
);

// camera shake helper (decaying)
// impact nudge: a single smooth recoil (~2 oscillations), not a buzzing shake
export const shake = (T: number, t0: number, amp = 18, dur = 0.5) => {
  const u = T - t0;
  if (u < 0 || u > dur) return { x: 0, y: 0 };
  const k = Math.pow(1 - u / dur, 2) * 0.6;
  return { x: Math.sin(u * 26) * amp * k, y: Math.sin(u * 21 + 1) * amp * k * 0.6 };
};
// a flat full-screen vignette for depth focus
export const Vig: React.FC<{ o?: number }> = ({ o = 0.35 }) => (
  <div style={{ position: "absolute", left: 0, top: 0, width: W, height: H, background: `radial-gradient(ellipse 80% 65% at 50% 46%, rgba(0,0,0,0) 55%, rgba(20,8,10,${o}) 100%)`, pointerEvents: "none" }} />
);
