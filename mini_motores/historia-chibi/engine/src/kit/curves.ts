import C from "../curves.json";

// Measured motion curves (60 fps measurements, see medidas/curves.json; same data as src/curves.json)
// and stored as 33-sample lookup tables. Every ease and pop in the replica goes through these, so timing,
// overshoot and settle match the measured motion instead of generic cubic easings.
//   pop   : 0.55 s, fast rise, ~11 % overshoot at 0.22 s, settled by 0.4 s (2nd ruler + "+1")
//   io    : slow-in / slow-out camera tilt (pedestal reveal, 0.43 s)
//   out   : ease-out slide, long soft landing (kitchen doors, 0.93 s)
//   antic : ~6 % anticipation dip then ease-in (window tilt)
//   dolly : small dip then steady push (table dolly)
//   snap  : 0.13 s snap with 8 % overshoot drifting back (opening zoom)
//   grow / step : held, drawn-on-twos growth (flask, tombstone)
type Lut = { lut: number[]; dur: number };
const T = C as unknown as Record<string, Lut>;
const clamp = (x: number) => (x < 0 ? 0 : x > 1 ? 1 : x);
export const curve = (name: string, u: number): number => {
  const L = T[name]?.lut;
  if (!L) return clamp(u);
  const x = clamp(u) * (L.length - 1), i = Math.floor(x), f = x - i;
  return i >= L.length - 1 ? L[L.length - 1] : L[i] + (L[i + 1] - L[i]) * f;
};
export const curveDur = (name: string) => T[name]?.dur ?? 0.5;
// pop-in driven by the measured curve; `dur` stretches it (default = measured 0.55 s)
export const refPop = (t: number, t0: number, dur = 0.55) => (t < t0 ? 0 : t - t0 >= dur ? 1 : curve("pop", (t - t0) / dur));
