import React from "react";
import words from "../../public/words.json";
import emph from "../../public/emphasis.json";

// Caption track (numbers in guia/legenda.md):
// Rubik ExtraBold caps, white, thin dark stroke + soft shadow, cap height about 42 px at 1080 w (font-size 60).
// Words appear ON their onset and accumulate into a page; a page clears at punctuation or when it would pass
// about 19 characters on one line (it may wrap to a second line). One keyword per sentence is red + 1.35x + a
// short shake; some filler words are drawn tiny (0.55x). Emphasis is authored in public/emphasis.json by word index.
type Wd = { w: string; s: number; e: number };
const WS: Wd[] = Array.isArray(words) ? (words as Wd[]) : (((words as any).words ?? []) as Wd[]);
const EM = emph as Record<string, "red" | "big" | "small" | "redbig">;
const MAXC = 19;

type Page = { idx: number[]; s: number; e: number };
export const PAGES: Page[] = (() => {
  const out: Page[] = [];
  let cur: number[] = [], len = 0;
  const flush = () => { if (cur.length) out.push({ idx: cur, s: WS[cur[0]].s, e: WS[cur[cur.length - 1]].e }); cur = []; len = 0; };
  WS.forEach((w, i) => {
    const L = w.w.length + 1;
    if (cur.length && len + L > MAXC * 1.6) flush();
    cur.push(i); len += L;
    if (/[.,?!;:]$/.test(w.w)) flush();
  });
  flush();
  for (let k = 0; k < out.length - 1; k++) out[k].e = out[k + 1].s;
  out[out.length - 1].e += 0.4;
  return out;
})();

const clean = (w: string) => w.replace(/[.,?!;:"]/g, "").toUpperCase();

export const Captions: React.FC<{ t: number; y: number }> = ({ t, y }) => {
  const pg = PAGES.find((p) => t >= p.s - 0.03 && t < p.e);
  if (!pg) return null;
  return (
    <div style={{ position: "absolute", left: 150, right: 150, top: y, display: "flex", flexWrap: "wrap", justifyContent: "center", alignItems: "baseline", columnGap: 14, rowGap: 0, pointerEvents: "none", transform: "translateY(-50%)" }}>
      {pg.idx.map((i) => {
        const w = WS[i];
        if (t < w.s - 0.03) return null;
        const kind = EM[String(i)];
        const red = kind === "red" || kind === "redbig";
        const sc = kind === "small" ? 0.55 : kind === "big" || kind === "redbig" ? 1.35 : red ? 1.25 : 1;
        const age = t - w.s;
        const shake = red && age < 0.25 ? Math.sin(age * 90) * 5 * (1 - age / 0.25) : 0;
        const pop = age < 0.07 ? 0.85 + 0.15 * (age / 0.07) : 1;
        return (
          <span key={i} style={{ fontFamily: "Rubik", fontWeight: 800, fontSize: 60 * sc, lineHeight: 1.05, letterSpacing: -0.5, color: red ? "#e2231a" : "#ffffff", WebkitTextStroke: `${red ? 5 : 6}px #15161c`, paintOrder: "stroke fill", textShadow: "0 3px 4px rgba(0,0,0,0.55)", display: "inline-block", transform: `translateX(${shake}px) scale(${pop})` }}>
            {clean(w.w)}
          </span>
        );
      })}
    </div>
  );
};
