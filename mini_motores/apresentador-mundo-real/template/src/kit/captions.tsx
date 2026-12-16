import React from "react";
import words from "../../public/words_caption.json";

// Narrated caption (numbers in guia/legendas.md): ONE spoken word at a time, UPPERCASE, white Montserrat bold,
// cap height ~60 px at 1080 wide, centred x 540, cap band y 254-314 (centre ~284), heavy dark outline + soft shadow,
// swaps on each word onset with a 1-2 frame pop. Numbers stay digits, punctuation stays ("POR QUE?").
type Wd = { w: string; s: number; e: number };
const WS: Wd[] = Array.isArray(words) ? (words as Wd[]) : (((words as any).words ?? []) as Wd[]);
const clean = (w: string) => w.replace(/[.,!;:"]+$/g, "").replace(/^["]+/, "").toUpperCase();

export const Captions: React.FC<{ t: number; y?: number }> = ({ t, y = 284 }) => {
  let k = -1;
  for (let i = 0; i < WS.length; i++) if (t >= WS[i].s - 0.001) k = i; else break;
  if (k < 0) return null;
  const w = WS[k];
  const next = WS[k + 1];
  // hold the last word through short gaps (< 0.6 s): the caption never blanks between words
  if (!(t < w.e + 0.6 || (next && t < next.s))) return null;
  const since = t - w.s;
  const pop = since < 0.07 ? 1.06 - (since / 0.07) * 0.06 : 1;
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: y - 52, display: "flex", justifyContent: "center", pointerEvents: "none" }}>
      <div style={{ fontFamily: "Montserrat", fontWeight: 700, fontSize: 84, letterSpacing: 0.5, color: "#fff", lineHeight: 1,
        transform: `scale(${pop})`, WebkitTextStroke: "22px #000", paintOrder: "stroke fill", WebkitTextStrokeColor: "#000",
        filter: "drop-shadow(0 2px 3px rgba(0,0,0,.6))" }}>
        {clean(w.w)}
      </div>
    </div>
  );
};
