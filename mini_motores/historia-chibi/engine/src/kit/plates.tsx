import React from "react";
import { Img, staticFile } from "remotion";
import { Layer, Cam, W, H, snap } from "./motion";

// A generated background painting as a depth card (covers the frame with margin so camera moves never show an edge).
export const Plate: React.FC<{ src: string; cam: Cam; p?: number; blur?: number; margin?: number; x?: number; y?: number; o?: number }> = ({ src, cam, p = 0.5, blur = 0, margin = 1.32, x = 0, y = 0, o }) => {
  const w = W * margin, h = H * margin;
  return (
    <Layer cam={cam} p={p} blur={blur} html o={o}>
      <Img src={staticFile("img/" + src)} style={{ position: "absolute", left: (W - w) / 2 + x, top: (H - h) / 2 + y, width: w, height: h, objectFit: "cover" }} />
    </Layer>
  );
};
// A keyed character cut-out, anchored at its feet (x,y = bottom centre in frame px, h = drawn height).
// Idle life: breathing (scaleY), bob, sway around the feet. Pose swaps: [time, src] pairs; each swap pops in on a spring.
export type Swap = [number, string];
export const Cutout: React.FC<{ t: number; cam: Cam; p?: number; blur?: number; src: string; swaps?: Swap[]; x: number; y: number; h: number; aspect?: number; breathe?: number; sway?: number; bob?: number; dx?: number; dy?: number; rot?: number; flip?: boolean; tint?: string; o?: number; ph?: number; fade?: number }> = (q) => {
  const { t, cam, p = 1, blur = 0, x, y, h, aspect = 768 / 1376, breathe = 1, sway = 1, bob = 0, dx = 0, dy = 0, rot = 0, flip, tint, o, ph = 0 } = q;
  let src = q.src, since = 99, prevSrc = q.src;
  for (const [ts, s] of q.swaps ?? []) if (t >= ts) { prevSrc = src; src = s; since = t - ts; }
  const BL = 0.16; // pose swaps cross-blend over 3 frames (drawn swaps never jump the whole figure)
  const pop = since < 0.5 ? 1 + 0.04 * (1 - snap(since, 0, 26, 9)) : 1;
  const br = 1 + 0.02 * breathe * Math.sin((t + ph) * 2.3);
  const sw = sway * (Math.sin((t + ph) * 1.1) * 0.8 + Math.sin((t + ph) * 2.7) * 0.25);
  const w = h * aspect;
  const tf = `translate(${x + dx}px, ${y + dy - Math.abs(Math.sin((t + ph) * 5.4)) * bob}px) rotate(${sw + rot}deg) scale(${(flip ? -1 : 1) * pop}, ${br * pop})`;
  return (
    <Layer cam={cam} p={p} blur={blur} html o={o}>
      <div style={{ position: "absolute", left: 0, top: 0, width: w, height: h, transform: `${tf} translate(${-w / 2}px, ${-h}px)`, transformOrigin: "0 0", ...(q.fade ? { WebkitMaskImage: `linear-gradient(to bottom, black ${100 - q.fade}%, transparent 100%)`, maskImage: `linear-gradient(to bottom, black ${100 - q.fade}%, transparent 100%)` } : {}) }}>
        {since < BL && prevSrc !== src ? <Img src={staticFile("img/" + prevSrc)} style={{ position: "absolute", left: 0, top: 0, width: w, height: h, filter: tint, opacity: 1 - since / BL }} /> : null}
        <Img src={staticFile("img/" + src)} style={{ position: "absolute", left: 0, top: 0, width: w, height: h, filter: tint, opacity: since < BL && prevSrc !== src ? since / BL : 1 }} />
      </div>
    </Layer>
  );
};
