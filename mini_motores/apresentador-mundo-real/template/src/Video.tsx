import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig, staticFile } from "remotion";
import { BlurDefs, W, H, LifeCtx, Life } from "./kit/motion";
import { Captions } from "./kit/captions";
import { SHOTS, Shot } from "./shots";

const fontCss = `@font-face{font-family:Montserrat;src:url(${staticFile("fonts/Montserrat.ttf")}) format("truetype");font-weight:100 900;}`;

// Camera life (see guia/camera-e-movimento.md): by default every shot keeps pushing in a little on the measured ease, with a small float;
// the parallax between the plate and the cut-outs comes from the depth cards (kit/motion Layer).
// A shot that sets its own camera (camPreset) passes life: 0 and this base layer stays still.
const life = (s: Shot, T: number): Life => {
  const t = T - s.t0, d = s.t1 - s.t0, u = Math.min(1, Math.max(0, t / d));
  const k = s.id.charCodeAt(s.id.length - 1) * 0.7 + s.id.length;
  const push = s.life ?? 1;
  return {
    zoom: 1 + push * 0.075 * (0.5 - 0.5 * Math.cos(Math.PI * u)),
    yaw: push * Math.sin(t * 0.7 + k) * 0.8,
    pitch: push * Math.sin(t * 0.5 + k) * 0.6,
    roll: push * Math.sin(t * 0.45 + k) * 0.25,
    dx: push * Math.sin(t * 0.8 + k) * 9,
    dy: push * Math.cos(t * 0.65 + k) * 7,
  };
};

const Stage: React.FC<{ s: Shot; T: number; style?: React.CSSProperties }> = ({ s, T, style }) => (
  <div style={{ position: "absolute", left: 0, top: 0, width: W, height: H, overflow: "hidden", ...style }}>
    <LifeCtx.Provider value={life(s, T)}>
      <s.C t={T - s.t0} T={T} d={s.t1 - s.t0} />
    </LifeCtx.Provider>
  </div>
);

export const Video: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const T = frame / fps;
  const f = SHOTS.findIndex((s) => T >= s.t0 && T < s.t1);
  const i = f >= 0 ? f : (T >= SHOTS[SHOTS.length - 1].t1 ? SHOTS.length - 1 : 0); // the tail after the last shot holds the last shot
  const cur = SHOTS[i];
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <style>{fontCss}</style>
      <svg width={0} height={0} style={{ position: "absolute" }}><defs><BlurDefs /></defs></svg>
      {/* hard cuts only: the style uses no editor transitions */}
      <Stage key={cur.id} s={cur} T={T} />
      {/* light vignette */}
      <div style={{ position: "absolute", inset: 0, background: "radial-gradient(ellipse 80% 65% at 50% 50%, rgba(0,0,0,0) 60%, rgba(0,0,0,.32) 100%)", pointerEvents: "none" }} />
      <Captions t={T} />
    </AbsoluteFill>
  );
};
