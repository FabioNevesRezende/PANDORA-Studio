import React from "react";
import { Img, staticFile } from "remotion";
import { Layer, Cam, W, H } from "./motion";
import { refPop } from "./curves";

// Scene helpers shared by every film: props, falling particles, bubbles, smoke, glare, swinging objects, clouds,
// lightning bolt, verdict marks and a year card. Import what a shot needs: import { Prop, Black, pop } from "../kit/extras".
export const pop = (t: number, t0: number, _k = 0, _d = 0) => refPop(t, t0);
export const Black: React.FC<{ c?: string }> = ({ c = "#000" }) => <div style={{ position: "absolute", inset: 0, background: c }} />;
export const Prop: React.FC<{ cam: Cam; p?: number; src: string; x: number; y: number; w: number; asp?: number; s?: number; r?: number; o?: number; blur?: number; flip?: boolean; filter?: string }> = ({ cam, p = 1, src, x, y, w, asp = 1376 / 768, s = 1, r = 0, o = 1, blur = 0, flip, filter }) => (
  <Layer cam={cam} p={p} blur={blur} html o={o}>
    <Img src={staticFile("img/" + src)} style={{ position: "absolute", left: x - w / 2, top: y - (w * asp) / 2, width: w, transform: `rotate(${r}deg) scale(${flip ? -s : s}, ${s})`, transformOrigin: "50% 50%", filter }} />
  </Layer>
);
// falling particles (powder, drops, rain) from a source
export const Fall: React.FC<{ cam: Cam; T: number; x: number; y: number; n?: number; len?: number; c?: string; r?: number; spread?: number; speed?: number; p?: number; on?: boolean }> = ({ cam, T, x, y, n = 14, len = 260, c = "#ffffff", r = 6, spread = 60, speed = 1.6, p = 1, on = true }) => !on ? null : (
  <Layer cam={cam} p={p}>
    {Array.from({ length: n }, (_, i) => {
      const ph = ((T * speed + i / n) % 1);
      const rr = Math.sin(i * 91.7) * 0.5 + 0.5;
      return <circle key={i} cx={x + (rr - 0.5) * spread + Math.sin(T * 6 + i) * 6} cy={y + ph * len} r={r * (0.6 + rr)} fill={c} stroke="#2a2a30" strokeWidth={r > 5 ? 2 : 0} opacity={1 - ph} />;
    })}
  </Layer>
);
// rising bubbles (a potion, a drink)
export const Bubbles: React.FC<{ cam: Cam; T: number; x: number; y: number; w?: number; n?: number; c?: string; p?: number; h?: number }> = ({ cam, T, x, y, w = 160, n = 10, c = "#d39bff", p = 1, h = 220 }) => (
  <Layer cam={cam} p={p}>
    {Array.from({ length: n }, (_, i) => {
      const ph = ((T * 0.8 + i / n) % 1), rr = Math.sin(i * 37.1) * 0.5 + 0.5;
      return <circle key={i} cx={x + (rr - 0.5) * w + Math.sin(T * 3 + i) * 8} cy={y - ph * h} r={6 + rr * 12} fill="none" stroke={c} strokeWidth={4} opacity={Math.sin(Math.PI * ph)} />;
    })}
  </Layer>
);
// smoke puffs drifting up (src = the cloud drawing you generated)
export const Smoke: React.FC<{ cam: Cam; T: number; x: number; y: number; n?: number; s?: number; p?: number; t0?: number; src?: string }> = ({ cam, T, x, y, n = 4, s = 1, p = 1, t0 = -99, src = "pr_fumaca.png" }) => (
  <>{Array.from({ length: n }, (_, i) => {
    const ph = ((T * 0.35 + i / n) % 1);
    if (T < t0) return null;
    return <Prop key={i} cam={cam} p={p} src={src} x={x + Math.sin(T * 1.3 + i * 2) * 60 * s} y={y - ph * 380 * s} w={260 * s * (0.6 + ph)} o={Math.sin(Math.PI * ph) * 0.85} r={ph * 40 - 20} />;
  })}</>
);
// glass reflection streak sliding across a window
export const Glare: React.FC<{ T: number; x0?: number; y?: number; w?: number }> = ({ T, x0 = -400, y = 0, w = 1400 }) => {
  const u = ((T * 0.25) % 1.6);
  return <div style={{ position: "absolute", left: x0 + u * w, top: y - 300, width: 120, height: 1600, transform: "rotate(28deg)", background: "linear-gradient(90deg, rgba(255,255,255,0), rgba(255,255,255,0.32), rgba(255,255,255,0))", pointerEvents: "none" }} />;
};

// a hanging prop that swings from its top (chandelier, pans)
export const Swing: React.FC<{ cam: Cam; T: number; src: string; x: number; y: number; w: number; p?: number; amp?: number; blur?: number; ph?: number }> = ({ cam, T, src, x, y, w, p = 0.7, amp = 3, blur = 0, ph = 0 }) => (
  <Layer cam={cam} p={p} blur={blur} html>
    <Img src={staticFile("img/" + src)} style={{ position: "absolute", left: x - w / 2, top: y, width: w, transformOrigin: "50% 0%", transform: `rotate(${Math.sin(T * 1.6 + ph) * amp}deg)` }} />
  </Layer>
);
// slow drifting cartoon clouds
export const Clouds: React.FC<{ cam: Cam; T: number; p?: number; y?: number; o?: number }> = ({ cam, T, p = 0.4, y = 120, o = 1 }) => (
  <Layer cam={cam} p={p}>
    {[0, 1, 2].map((i) => {
      const x = ((i * 520 + T * (18 + i * 7)) % 1700) - 300, yy = y + i * 110;
      return <g key={i} transform={`translate(${x} ${yy})`} opacity={o}><ellipse cx={0} cy={0} rx={130} ry={46} fill="#ffffff" stroke="#2a2a30" strokeWidth={6} /><ellipse cx={-60} cy={-25} rx={70} ry={50} fill="#ffffff" stroke="#2a2a30" strokeWidth={6} /><ellipse cx={50} cy={-35} rx={80} ry={58} fill="#ffffff" stroke="#2a2a30" strokeWidth={6} /><ellipse cx={0} cy={8} rx={150} ry={40} fill="#ffffff" /></g>;
    })}
  </Layer>
);
// extra lightning strike overlay (jagged bolt) visible for 0.14 s
export const Bolt: React.FC<{ T: number; t0: number; x: number; flip?: boolean }> = ({ T, t0, x, flip }) => {
  const u = T - t0; if (u < 0 || u > 0.14) return null;
  const d = "M0,0 L60,260 L10,280 L90,560 L30,580 L140,900";
  return <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0 }}><g transform={`translate(${x} -40) scale(${flip ? -1 : 1},1)`} opacity={1 - u / 0.14}><path d={d} fill="none" stroke="#b56bff" strokeWidth={34} strokeLinejoin="round" /><path d={d} fill="none" stroke="#ffffff" strokeWidth={12} strokeLinejoin="round" /></g></svg>;
};

// big drawn check / cross marks (verdict devices)
export const Mark: React.FC<{ cam: Cam; T: number; t0: number; x: number; y: number; kind: "check" | "cross"; s?: number; p?: number; t1?: number }> = ({ cam, T, t0, x, y, kind, s = 1, p = 1.1, t1 = 99 }) => {
  if (T < t0 || T > t1) return null;
  const u = pop(T, t0, 18, 8);
  const d = kind === "check" ? "M-120,0 L-40,90 L140,-110" : "M-110,-110 L110,110 M110,-110 L-110,110";
  return <Layer cam={cam} p={p}><g transform={`translate(${x} ${y}) scale(${u * s}) rotate(${(1 - u) * -20})`}><path d={d} fill="none" stroke="#2a2a30" strokeWidth={62} strokeLinecap="round" strokeLinejoin="round" /><path d={d} fill="none" stroke={kind === "check" ? "#43d63a" : "#e2231a"} strokeWidth={38} strokeLinecap="round" strokeLinejoin="round" /></g></Layer>;
};
// year card (date stamp popping on screen)
export const YearCard: React.FC<{ cam: Cam; T: number; t0: number; x: number; y: number; text: string; p?: number }> = ({ cam, T, t0, x, y, text, p = 1.15 }) => {
  if (T < t0) return null;
  const u = pop(T, t0, 16, 7);
  return <Layer cam={cam} p={p} html><div style={{ position: "absolute", left: x - 230, top: y - 70, width: 460, height: 140, transform: `scale(${u}) rotate(${-4 + Math.sin(T * 2) * 1.5}deg)`, background: "#f3e4c4", border: "9px solid #2a2a30", borderRadius: 18, boxShadow: "0 10px 0 #2a2a30", display: "flex", alignItems: "center", justifyContent: "center", fontFamily: "Rubik", fontWeight: 900, fontSize: 84, color: "#3a2416" }}>{text}</div></Layer>;
};
