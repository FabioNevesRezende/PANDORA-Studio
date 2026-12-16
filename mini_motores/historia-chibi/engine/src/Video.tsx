import React from "react";
import { AbsoluteFill, Audio, useCurrentFrame, useVideoConfig, staticFile } from "remotion";
import { CameraMotionBlur } from "@remotion/motion-blur";
import { BlurDefs, W, H, LifeCtx, Life } from "./kit/motion";
import { Captions } from "./kit/captions";
import { SHOTS, Shot } from "./shots";
import storyboard from "../public/storyboard.json";
import grade from "./grade.json";
import wordsJ from "../public/words.json";
import emphJ from "../public/emphasis.json";
// camera punch-in on every emphasised (red/big) keyword: 4.5 % in 3 frames, settles in 0.3 s
const WJ: { w: string; s: number }[] = Array.isArray(wordsJ) ? (wordsJ as any) : (wordsJ as any).words;
const PUNCH = Object.entries(emphJ as Record<string, string>).filter(([, k]) => k !== "small").map(([i]) => WJ[+i]?.s).filter((x) => x !== undefined).sort((a, b) => a - b) as number[];
const punch = (T: number) => { let v = 0; for (const p of PUNCH) { const u = T - p; if (u >= 0 && u < 0.45) v = Math.max(v, (u < 0.05 ? u / 0.05 : Math.exp(-(u - 0.05) * 9)) * 0.045); } return v; };
const GR = grade as Record<string, number[]>;

const fontCss = `@font-face{font-family:Rubik;src:url(${staticFile("fonts/Rubik.ttf")}) format("truetype");font-weight:300 900;}`;

// Camera life (measured numbers in medidas/): mostly locked, a slow push of 2-5 % per setup and a tiny float
// (motion energy median 1.7 per second). Shots add their own tilts/tracks on top.
// global framing: a little wider than a close-up
const FRAME = 0.9;
const MB = Number((storyboard as any).meta.motionBlurSamples ?? 4);
const life = (s: Shot, T: number): Life => {
  const t = T - s.t0, d = s.t1 - s.t0, u = Math.min(1, Math.max(0, t / d));
  const k = s.id.charCodeAt(2) * 0.7 + s.id.charCodeAt(1);
  return {
    zoom: FRAME * (1.0 + (s.push ?? 0.06) * (0.5 - 0.5 * Math.cos(Math.PI * u))),
    yaw: (s.id.charCodeAt(2) % 2 ? 1 : -1) * (-2.2 + 4.4 * u) + Math.sin(t * 0.8 + k) * 0.6,
    pitch: Math.sin(t * 0.6 + k) * 1.1 + 0.4,
    roll: Math.sin(t * 0.5 + k) * 0.35,
    dx: Math.sin(t * 0.7 + k) * 7,
    dy: Math.cos(t * 0.55 + k) * 6,
  };
};
const Stage: React.FC<{ s: Shot; T: number; style?: React.CSSProperties }> = ({ s, T, style }) => (
  <div style={{ position: "absolute", left: 0, top: 0, width: W, height: H, overflow: "hidden", background: "#000", ...style, filter: [style?.filter, GR[s.id] ? `url(#g_${s.id})` : ""].filter(Boolean).join(" ") || undefined }}>
    <LifeCtx.Provider value={life(s, T)}>
      <s.C t={T - s.t0} T={T} d={s.t1 - s.t0} />
    </LifeCtx.Provider>
  </div>
);

// The picture is its own component so CameraMotionBlur can render it at sub-frame times (true motion blur,
// 180-degree shutter): it gives the soft smear between frames that hand-drawn motion has.
const Scene: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const T = frame / fps;
  const i = Math.max(0, SHOTS.findIndex((s) => T >= s.t0 && T < s.t1));
  const cur = SHOTS[i];
  const prev = SHOTS[i - 1];
  const tin = T - cur.t0;
  let content: React.ReactNode = <Stage key="n" s={cur} T={T} />;
  // smear cut (measured at 7.90 s): ~0.1 s of horizontally smeared frames that blend the two shots
  const next = SHOTS[i + 1];
  const SM = 0.05;
  if (next && next.inT === "smear" && cur.t1 - T < SM) {
    const u = 1 - (cur.t1 - T) / SM;
    content = <><Stage key="n" s={cur} T={T} style={{ filter: `url(#mh${Math.max(1, Math.round(8 * u))})`, transform: `translateX(${-40 * u}px)` }} /><Stage key="x" s={next} T={T} style={{ filter: "url(#mh8)", opacity: 0.5 * u }} /></>;
  }
  if (prev && cur.inT === "smear" && tin < SM) {
    const u = tin / SM;
    content = <><Stage key="p" s={prev} T={T} style={{ filter: "url(#mh8)", opacity: 1 - u }} /><Stage key="n" s={cur} T={T} style={{ filter: `url(#mh${Math.max(1, Math.round(8 * (1 - u)))})`, opacity: 0.5 + 0.5 * u }} /></>;
  }
  // radial swirl (measured 15.53-15.90 s, 0.6 s, near-linear): the old shot spins out with rotational blur,
  // the new one spins in; stacked rotated copies fake the rotational blur.
  if (prev && cur.inT === "swirl" && tin < (cur.inD ?? 0.3)) {
    const u = tin / (cur.inD ?? 0.3);
    const ang = 160 * (1 - u), n = 6;
    content = (
      <>
        {Array.from({ length: n }, (_, k) => (
          <Stage key={"s" + k} s={cur} T={T} style={{ transform: `rotate(${ang * (k / n) - 20 * (1 - u)}deg) scale(${1 + 0.55 * (1 - u)})`, opacity: k === 0 ? 1 : 0.35 * Math.min(1, (1 - u) * 2.5), filter: `blur(${(1 - u) * 6}px)` }} />
        ))}
      </>
    );
  }
  if (next && next.inT === "swirl" && cur.t1 - T < (next.outD ?? 0.3)) {
    const u = 1 - (cur.t1 - T) / (next.outD ?? 0.3);
    const ang = 160 * u, n = 6;
    content = (
      <>
        {Array.from({ length: n }, (_, k) => (
          <Stage key={"o" + k} s={cur} T={T} style={{ transform: `rotate(${ang * (k / n)}deg) scale(${1 + 0.5 * u * u})`, opacity: k === 0 ? 1 : 0.35 * Math.min(1, u * 2.5), filter: `blur(${u * 6}px)` }} />
        ))}
      </>
    );
  }
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <div style={{ position: "absolute", left: 0, top: 0, width: W, height: H, overflow: "hidden", filter: "url(#soft) brightness(1.04) contrast(1.08) saturate(1.38)", transform: `scale(${1 + punch(T)})`, transformOrigin: "50% 45%" }}>
        {content}
      </div>
    </AbsoluteFill>
  );
};

export const Video: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const T = frame / fps;
  const i = Math.max(0, SHOTS.findIndex((s) => T >= s.t0 && T < s.t1));
  const capY = SHOTS[i].capY ?? 1344;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <style>{fontCss}</style>
      <svg width={0} height={0} style={{ position: "absolute" }}>
        <defs><BlurDefs /><filter id="soft" x="0" y="0" width="100%" height="100%" colorInterpolationFilters="sRGB"><feGaussianBlur in="SourceGraphic" stdDeviation="0.7" result="s" /><feGaussianBlur in="s" stdDeviation="16" result="w" /><feComposite in="s" in2="w" operator="arithmetic" k2="0.88" k3="0.14" /></filter>{Object.entries(GR).map(([id, [r, g, b]]) => (<filter key={id} id={`g_${id}`} x="0" y="0" width="100%" height="100%" colorInterpolationFilters="sRGB"><feColorMatrix type="matrix" values={`${r} 0 0 0 0  0 ${g} 0 0 0  0 0 ${b} 0 0  0 0 0 1 0`} /></filter>))}</defs>
      </svg>
      <CameraMotionBlur shutterAngle={180} samples={MB}>
        <Scene />
      </CameraMotionBlur>
      <Captions t={T} y={capY} />
      {(storyboard as any).meta.audio && !(storyboard as any).meta.muted ? <Audio src={staticFile((storyboard as any).meta.audio)} /> : null}
    </AbsoluteFill>
  );
};
