import React from "react";
import { Img, staticFile } from "remotion";
import { Layer, Cam } from "./motion";
import rigData from "../rig.json";
import { curve } from "./curves";

// 2-part puppet for a flat character drawing: the image is split at the detected neck line (src/rig.json) into a
// body card and a head card; the head nods/tilts around the neck, the body breathes and sways around the feet,
// and every pose swap squashes and stretches (anticipation -> overshoot -> settle). Gives drawn-looking acting
// from a single still, like limited animation between 2-4 drawings per setup.
const RIG = rigData as Record<string, { neck: number; cx: number; top: number }>;
export type Swap = [number, string];
export type HeadKey = [number, number]; // [time, extra head angle in degrees]

const lerpKeys = (t: number, keys: HeadKey[]) => {
  if (!keys.length) return 0;
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 0; i < keys.length - 1; i++) {
    const [t0, v0] = keys[i], [t1, v1] = keys[i + 1];
    if (t <= t1) { const u = (t - t0) / (t1 - t0 || 1); const e = u < 0.5 ? 2 * u * u : 1 - Math.pow(-2 * u + 2, 2) / 2; return v0 + (v1 - v0) * e; }
  }
  return keys[keys.length - 1][1];
};

export const Puppet: React.FC<{
  t: number; cam: Cam; p?: number; blur?: number; src: string; swaps?: Swap[]; x: number; y: number; h: number; aspect?: number;
  breathe?: number; sway?: number; nod?: number; head?: HeadKey[]; bob?: number; dx?: number; dy?: number; rot?: number; flip?: boolean;
  tint?: string; o?: number; ph?: number; squash?: number; rigOff?: boolean; clip?: string;
}> = (q) => {
  const { t, cam, p = 1, blur = 0, x, y, h, aspect = 768 / 1376, breathe = 1, sway = 1, nod = 1, bob = 0, dx = 0, dy = 0, rot = 0, flip, tint, o, ph = 0, squash = 1 } = q;
  let src = q.src, since = 99, prevSrc = q.src;
  for (const [ts, s] of q.swaps ?? []) if (t >= ts) { prevSrc = src; src = s; since = t - ts; }
  const w = h * aspect;
  // squash & stretch on a pose change (and a tiny anticipation dip 2 frames before)
  // squash & stretch follows the measured pop curve: compress on the change, overshoot, settle by 0.4 s
  const pc = since < 0.55 ? curve("pop", since / 0.55) : 1;
  const sq = since < 0.55 ? (pc - 1) * 0.55 * squash - (since < 0.05 ? 0.035 * squash : 0) : 0;
  const nextSwap = (q.swaps ?? []).find(([ts]) => ts > t);
  const ant = nextSwap && nextSwap[0] - t < 0.06 ? -0.025 * squash : 0;
  const sy = 1 + 0.018 * breathe * Math.sin((t + ph) * 2.4) + sq + ant;
  const sx = 1 - (sq + ant) * 0.6;
  const sw = sway * (Math.sin((t + ph) * 1.1) * 1.1 + Math.sin((t + ph) * 1.9) * 0.25);
  const by = -Math.abs(Math.sin((t + ph) * 5.4)) * bob;
  const R = RIG[src.replace(/\.png$/, "")];
  const headA = nod * (Math.sin((t + ph) * 1.5) * 2.2 + Math.sin((t + ph) * 2.3) * 0.5) + lerpKeys(t, q.head ?? []) + (since < 0.55 ? -40 * squash * (pc - 1) : 0);
  const fade = since < 0.2 && prevSrc !== src ? curve("io", since / 0.2) : 1;
  const card = (s: string, op: number) => {
    const r = RIG[s.replace(/\.png$/, "")];
    const img = { position: "absolute" as const, left: 0, top: 0, width: w, height: h, filter: tint };
    if (!r || q.rigOff) return <Img src={staticFile("img/" + s)} style={{ ...img, opacity: op }} />;
    const ny = r.neck * h, nx = r.cx * w;
    return (
      <div style={{ position: "absolute", left: 0, top: 0, width: w, height: h, opacity: op }}>
        <Img src={staticFile("img/" + s)} style={{ ...img, clipPath: `inset(${ny - 4}px 0 0 0)` }} />
        <div style={{ position: "absolute", left: 0, top: 0, width: w, height: h, transform: `rotate(${headA}deg)`, transformOrigin: `${nx}px ${ny}px` }}>
          <Img src={staticFile("img/" + s)} style={{ ...img, clipPath: `inset(0 0 ${h - ny - 10}px 0)` }} />
        </div>
      </div>
    );
  };
  const tf = `translate(${x + dx}px, ${y + dy + by}px) rotate(${sw + rot}deg) scale(${(flip ? -1 : 1) * sx}, ${sy})`;
  return (
    <Layer cam={cam} p={p} blur={blur} html o={o}>
      <div style={{ position: "absolute", left: 0, top: 0, width: w, height: h, transform: `${tf} translate(${-w / 2}px, ${-h}px)`, transformOrigin: "0 0", clipPath: q.clip }}>
        {fade < 1 ? card(prevSrc, 1 - fade) : null}
        {card(src, fade)}
      </div>
    </Layer>
  );
};
export const hasRig = (s: string) => !!RIG[s.replace(/\.png$/, "")];
