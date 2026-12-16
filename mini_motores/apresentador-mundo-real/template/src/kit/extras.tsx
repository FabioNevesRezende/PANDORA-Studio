import React from "react";
import { Layer, Cam } from "./motion";
import { Cutout, Swap } from "./plates";
import A from "../../public/assets.json";

// Cut-out with its real aspect (from public/assets.json; empty until a project writes it; falls back to 0.56).
const asp = (src: string) => { const m = (A as Record<string, { w: number; h: number }>)[src.replace(/\.png$/, "")]; return m ? m.w / m.h : 0.56; };
export const Fig: React.FC<React.ComponentProps<typeof Cutout>> = (p) => <Cutout {...p} aspect={p.aspect ?? asp(p.src)} />;
export type { Swap, Cam };

// An SVG overlay card at a depth (for doodles, bubbles, water planes) that moves with the camera.
export const Over: React.FC<{ cam: Cam; p?: number; children: React.ReactNode }> = ({ cam, p = 1, children }) => (
  <Layer cam={cam} p={p}>{children}</Layer>
);

// A rising water plane (state change inside a held shot): a dark teal translucent band with a lit surface line.
export const Water: React.FC<{ y: number; t: number; o?: number }> = ({ y, t, o = 0.82 }) => (
  <g>
    <defs>
      <linearGradient id="wg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#5a8f96" stopOpacity="0.35" /><stop offset="0.25" stopColor="#2d6670" stopOpacity="0.75" /><stop offset="1" stopColor="#0d2a31" stopOpacity="0.95" /></linearGradient>
      <filter id="wtex" x="-10%" y="-10%" width="120%" height="120%">
        <feTurbulence type="fractalNoise" baseFrequency="0.012 0.06" numOctaves={3} seed={Math.floor(t * 8) % 50} result="n" />
        <feDisplacementMap in="SourceGraphic" in2="n" scale={26} xChannelSelector="R" yChannelSelector="G" />
      </filter>
    </defs>
    <g filter="url(#wtex)">
      <rect x={-400} y={y} width={1880} height={2400} fill="url(#wg)" opacity={o} />
      {Array.from({ length: 26 }, (_, i) => {
        const yy = y + 6 + i * i * 2.2, ph = t * (1.6 + i * 0.07) + i * 1.7;
        return <path key={i} d={`M-400 ${yy} ${Array.from({ length: 30 }, (_, k) => `Q${-400 + k * 64 + 32} ${yy + Math.sin(ph + k * 0.9) * (3 + i * 0.5)} ${-400 + (k + 1) * 64} ${yy}`).join(" ")}`}
          fill="none" stroke="#bfe6ea" strokeWidth={2 + i * 0.08} opacity={0.5 - i * 0.015} />;
      })}
    </g>
    <path d={`M-400 ${y} ${Array.from({ length: 30 }, (_, k) => `Q${-400 + k * 64 + 32} ${y + Math.sin(t * 2.4 + k) * 7} ${-400 + (k + 1) * 64} ${y}`).join(" ")}`} fill="none" stroke="#e8fbff" strokeWidth={5} opacity={0.7} />
  </g>
);
