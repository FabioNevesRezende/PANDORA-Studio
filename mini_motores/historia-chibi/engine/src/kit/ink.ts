// Ink kit: every line in the film is a filled, variable-width polygon (never an SVG stroke).
// Catmull-Rom smoothing, pressure swell, tapered ends, slight wobble; fixed seeds so parts redraw identically.
export type P = [number, number];

export const INK = "#170b08"; // warm sepia-black
export const RED = "#6a1d10"; // finest strokes: dark red, slightly see-through

export function hash(s: string): number {
  let h = 2166136261;
  for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); }
  return h >>> 0;
}
export function rng(seed: number | string) {
  let a = (typeof seed === "string" ? hash(seed) : seed) >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
// smooth 1D value noise (deterministic) for wobble
export function noise1(x: number, seed = 0): number {
  const i = Math.floor(x), f = x - i;
  const h = (n: number) => { const s = Math.sin((n + seed * 131.7) * 127.1) * 43758.5453; return s - Math.floor(s); };
  const u = f * f * (3 - 2 * f);
  return (h(i) * (1 - u) + h(i + 1) * u) * 2 - 1;
}

function cr(a: number, b: number, c: number, d: number, t: number) {
  const t2 = t * t, t3 = t2 * t;
  return 0.5 * (2 * b + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t2 + (-a + 3 * b - 3 * c + d) * t3);
}
export function linear(pts: P[], closed = false, per = 6): P[] {
  const n = pts.length, out: P[] = [];
  const segs = closed ? n : n - 1;
  for (let i = 0; i < segs; i++) { const a = pts[i], b = pts[(i + 1) % n]; for (let k = 0; k < per; k++) out.push([a[0] + (b[0] - a[0]) * k / per, a[1] + (b[1] - a[1]) * k / per]); }
  if (!closed) out.push(pts[n - 1]);
  return out;
}
export let SHARP = false;
export function smooth(pts: P[], closed = false, per = 6): P[] {
  if (SHARP) return linear(pts, closed, per);
  const n = pts.length;
  if (n < 3) return pts.slice();
  const out: P[] = [];
  const g = (i: number): P => closed ? pts[(i + n) % n] : pts[Math.max(0, Math.min(n - 1, i))];
  const segs = closed ? n : n - 1;
  for (let i = 0; i < segs; i++) {
    const p0 = g(i - 1), p1 = g(i), p2 = g(i + 1), p3 = g(i + 2);
    for (let k = 0; k < per; k++) {
      const t = k / per;
      out.push([cr(p0[0], p1[0], p2[0], p3[0], t), cr(p0[1], p1[1], p2[1], p3[1], t)]);
    }
  }
  if (!closed) out.push(pts[n - 1]);
  return out;
}
const f1 = (v: number) => Math.round(v * 10) / 10;
export function polyD(pts: P[], close = true): string {
  if (!pts.length) return "";
  let d = `M${f1(pts[0][0])} ${f1(pts[0][1])}`;
  for (let i = 1; i < pts.length; i++) d += `L${f1(pts[i][0])} ${f1(pts[i][1])}`;
  return close ? d + "Z" : d;
}

export type StrokeOpt = { raw?: boolean; w?: number; taper?: [number, number]; seed?: number | string; wob?: number; closed?: boolean; per?: number; press?: number };
// returns a filled polygon path for a pen stroke through pts
export function strokeD(pts: P[], o: StrokeOpt = {}): string {
  const w = o.w ?? 3, wob = o.wob ?? 0.6, closed = !!o.closed;
  const [ta, tb] = o.taper ?? [0.22, 0.3];
  const press = o.press ?? 0.45;
  const sd = typeof o.seed === "string" ? hash(o.seed) % 997 : (o.seed ?? 1);
  const s = o.raw ? pts.slice() : smooth(pts, closed, o.per ?? 6);
  if (closed) s.push(s[0]);
  const n = s.length;
  if (n < 2) return "";
  // arc length
  const L: number[] = [0];
  for (let i = 1; i < n; i++) L.push(L[i - 1] + Math.hypot(s[i][0] - s[i - 1][0], s[i][1] - s[i - 1][1]));
  const tot = L[n - 1] || 1;
  const left: P[] = [], right: P[] = [];
  for (let i = 0; i < n; i++) {
    const a = s[Math.max(0, i - 1)], b = s[Math.min(n - 1, i + 1)];
    let dx = b[0] - a[0], dy = b[1] - a[1];
    const dl = Math.hypot(dx, dy) || 1; dx /= dl; dy /= dl;
    const u = L[i] / tot;
    let pw = 1 - press + press * Math.sin(Math.PI * u);
    if (!closed) {
      const e = Math.min(ta > 0 ? u / ta : 1, tb > 0 ? (1 - u) / tb : 1, 1);
      pw *= Math.pow(Math.max(0, e), 0.65) * 0.92 + 0.08;
    } else pw = 0.75 + 0.25 * (0.5 + 0.5 * noise1(L[i] / 40, sd + 3));
    const hw = (w / 2) * pw * (1 + 0.28 * noise1(L[i] / 23, sd));
    const jx = wob * noise1(L[i] / 31, sd + 7), jy = wob * noise1(L[i] / 29, sd + 11);
    const x = s[i][0] + jx, y = s[i][1] + jy;
    left.push([x - dy * hw, y + dx * hw]);
    right.push([x + dy * hw, y - dx * hw]);
  }
  return polyD(left.concat(right.reverse()));
}

// closed, slightly hand-cut fill outline
export function blobD(pts: P[], o: { seed?: number | string; jit?: number; per?: number; raw?: boolean } = {}): string {
  const sd = typeof o.seed === "string" ? hash(o.seed) % 997 : (o.seed ?? 1);
  const jit = o.jit ?? 0.8;
  const s = o.raw ? pts.slice() : smooth(pts, true, o.per ?? 6);
  let acc = 0;
  const out = s.map((p, i) => {
    if (i) acc += Math.hypot(p[0] - s[i - 1][0], p[1] - s[i - 1][1]);
    return [p[0] + jit * noise1(acc / 17, sd), p[1] + jit * noise1(acc / 19, sd + 5)] as P;
  });
  return polyD(out);
}

// geometry helpers
export const ell = (cx: number, cy: number, rx: number, ry: number, n = 16, rot = 0): P[] => {
  const o: P[] = [];
  const c = Math.cos(rot), s = Math.sin(rot);
  for (let i = 0; i < n; i++) { const a = (i / n) * Math.PI * 2; const x = Math.cos(a) * rx, y = Math.sin(a) * ry; o.push([cx + x * c - y * s, cy + x * s + y * c]); }
  return o;
};
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const clamp = (v: number, a = 0, b = 1) => Math.max(a, Math.min(b, v));
export const tr = (pts: P[], dx: number, dy: number, sc = 1): P[] => pts.map(([x, y]) => [x * sc + dx, y * sc + dy]);
export const mirrorX = (pts: P[], cx: number): P[] => pts.map(([x, y]) => [2 * cx - x, y] as P);
