import React from "react";
import { snap, prog, ease } from "./motion";

// Marker doodles (guia/composicao-quadro.md): a red "?", "Zz", music notes, a white speech bubble. One at a time.
// All pop in on a spring (~0.2 s overshoot) and wobble gently while held.
const popK = (t: number, at: number) => (t < at ? 0 : Math.min(1.08, snap(t, at, 24, 8)));

export const Question: React.FC<{ t: number; at: number; x: number; y: number; s?: number; until?: number }> = ({ t, at, x, y, s = 1, until = 1e9 }) => {
  if (t < at || t > until) return null;
  const k = popK(t, at), r = Math.sin(t * 3.1) * 6;
  return (
    <g transform={`translate(${x} ${y}) rotate(${r}) scale(${k * s})`}>
      <path d="M-26 -38 C-26 -78 34 -82 34 -44 C34 -20 4 -14 2 10" fill="none" stroke="#e0201c" strokeWidth={15} strokeLinecap="round" />
      <circle cx={2} cy={40} r={9} fill="#e0201c" />
    </g>
  );
};

export const Zz: React.FC<{ t: number; at: number; x: number; y: number; s?: number }> = ({ t, at, x, y, s = 1 }) => {
  if (t < at) return null;
  const zs = [0, 1, 2].map((i) => {
    const ph = ((t - at) * 0.9 + i / 3) % 1;
    const sc = 0.5 + ph * 0.8, o = Math.sin(Math.PI * ph);
    return <text key={i} x={ph * 60} y={-ph * 120} fontFamily="Montserrat" fontWeight={800} fontSize={58 * sc} fill="#fff" opacity={o}
      stroke="#1a1a1a" strokeWidth={3} paintOrder="stroke">Z</text>;
  });
  return <g transform={`translate(${x} ${y}) scale(${s})`}>{zs}</g>;
};

export const Notes: React.FC<{ t: number; at: number; x: number; y: number; s?: number }> = ({ t, at, x, y, s = 1 }) => {
  if (t < at) return null;
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      {[0, 1, 2, 3].map((i) => {
        const ph = ((t - at) * 0.55 + i / 4) % 1;
        const nx = i * 70 - 100 + Math.sin(ph * 6 + i) * 18, ny = -ph * 220;
        return (
          <g key={i} transform={`translate(${nx} ${ny})`} opacity={Math.sin(Math.PI * ph)}>
            <ellipse cx={0} cy={0} rx={13} ry={9} fill="#fff" transform="rotate(-20)" />
            <line x1={11} y1={-3} x2={11} y2={-46} stroke="#fff" strokeWidth={4} />
            {i % 2 === 0 && <path d="M11 -46 Q30 -40 30 -24" fill="none" stroke="#fff" strokeWidth={4} />}
          </g>
        );
      })}
    </g>
  );
};

// White rounded speech bubble with a tail, small black text (reference: officer "Evacuate to the top deck").
export const Bubble: React.FC<{ t: number; at: number; x: number; y: number; text: string; w?: number; tail?: "l" | "r" }> = ({ t, at, x, y, text, w = 250, tail = "l" }) => {
  if (t < at) return null;
  const k = popK(t, at);
  const lines = text.split("\n");
  const h = 40 + lines.length * 34;
  const tx = tail === "l" ? -w / 2 + 40 : w / 2 - 40;
  return (
    <g transform={`translate(${x} ${y}) scale(${k})`}>
      <path d={`M${tx - 14} ${h / 2 - 4} L${tx - 30} ${h / 2 + 34} L${tx + 14} ${h / 2 - 4}`} fill="#f4f4f2" stroke="#222" strokeWidth={3} />
      <rect x={-w / 2} y={-h / 2} width={w} height={h} rx={h / 2.2} fill="#f4f4f2" stroke="#222" strokeWidth={3} />
      {lines.map((l, i) => (
        <text key={i} x={0} y={-h / 2 + 44 + i * 34} textAnchor="middle" fontFamily="Montserrat" fontWeight={600} fontSize={27} fill="#111">{l}</text>
      ))}
    </g>
  );
};

// camera shake offset (px) decaying after an impact
export const shake = (t: number, at: number, amp = 18, dur = 0.5): [number, number] => {
  const u = prog(t, at, at + dur);
  if (t < at || u >= 1) return [0, 0];
  const a = amp * (1 - ease.out(u));
  return [Math.sin(t * 71) * a, Math.cos(t * 53) * a * 0.7];
};
