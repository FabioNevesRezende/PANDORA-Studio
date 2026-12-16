import React from "react";
import type { Shot, ShotProps } from "../shots";
import { pw, ease } from "../kit/motion";
import { refPop } from "../kit/curves";
import { Plate } from "../kit/plates";
import { Puppet } from "../kit/rig";
import { Dust, Burst, Puff, Sweat, Rays, shake, Vig } from "../kit/fx";
import { Prop, Black, Fall, Mark } from "../kit/extras";

// WORKED EXAMPLE (18 s, 6 setups). Story, characters and words are invented for this engine:
// a miller fools an emperor who demands all the bread. The narration is in public/words.json.
// Every image name below is a file the AI generates in Flow into public/img/ (see exemplo/prompts.txt):
//   plates  bg_*   (empty rooms)            characters ch_* (green background, keyed)
//   props   pr_*   (single objects, keyed)  foreground fg_* (big blurred object at the frame edge)
// How a setup is built (copy this pattern for every storyboard row):
//   1. cam = camera keys with pw() + ease.* (measured curves), t = seconds since the shot started, T = film clock
//   2. a depth stack from far to near: Plate p 0.5, set dressing 0.5-0.9, Puppet p 1, Prop/foreground p 1.4-1.8 (blur)
//   3. events fire ON the word onset (convert: shot time = word start - shot t0); pops use refPop
//   4. 2-4 secondary effects (Dust, Burst, Puff, Sweat, Rays, shake) so something is always alive

// ---- E01 "Um moleiro tinha um problema enorme."  (0.00 - 2.45) hook: subject in action at frame 1
const E01: React.FC<ShotProps> = ({ t, T }) => {
  const cam = { x: pw(t, [[0, 50], [0.45, 0]], ease.out), y: 0, z: pw(t, [[0, 1.22], [0.45, 1.0], [2.45, 1.05]], ease.out), ry: pw(t, [[0, -4], [2.45, 2]]) };
  return (<>
    <Plate src="bg_moinho.png" cam={cam} p={0.5} margin={1.35} />
    <Dust cam={cam} T={T} p={0.9} n={18} />
    <Puppet t={t} cam={cam} src="ch_moleiro_preocupado.png" x={540} y={2060} h={1700} breathe={1.2} sway={0.5} nod={1.6} head={[[0, 0], [0.6, 4], [1.7, -6]]} />
    <Sweat cam={cam} T={T} t0={1.7} x={640} y={760} />
    <Burst cam={cam} T={T} t0={1.7} x={540} y={900} r0={260} r1={460} n={12} dur={0.4} />
    <Prop cam={cam} p={1.6} blur={5} src="fg_trigo.png" x={900} y={1880} w={720} />
  </>);
};

// ---- E02 "O imperador exigia todo o pão do reino, todos os dias."  (2.45 - 6.10) hero reveal + a beat inside the setup
const E02: React.FC<ShotProps> = ({ t, T }) => {
  const sh = shake(T, 5.2, 14);
  const cam = { x: sh.x, y: pw(t, [[2.2, 0], [2.7, -70]], ease.io) + sh.y, z: pw(t, [[0, 1.0], [3.65, 1.08]], ease.out), ry: pw(t, [[0, 3], [3.65, -2]]) };
  const rise = pw(t, [[0, 2520], [0.5, 2080]], ease.out); // rises from the bottom edge
  const pao = refPop(t, 1.7); // "pao" starts at 4.15 = 1.70 into the shot
  return (<>
    <Plate src="bg_trono.png" cam={cam} p={0.5} />
    <Rays cam={cam} T={T} x={540} y={-200} n={6} o={0.14} p={0.6} spread={30} />
    <Puppet t={t} cam={cam} src="ch_imperador_bravo.png" x={540} y={rise} h={1800} breathe={1.1} sway={0.4} nod={1.4} head={[[0, 0], [1.2, -5], [2.7, 6]]} />
    {pao > 0 ? <Prop cam={cam} asp={1} src="pr_pao.png" x={820} y={1250 - 60 * (1 - pao)} w={330} s={pao} r={-12 + Math.sin(T * 6) * 2} /> : null}
    <Burst cam={cam} T={T} t0={2.75} x={540} y={800} r0={240} r1={440} n={10} dur={0.35} />
    <Puff cam={cam} T={T} t0={0.5} x={540} y={1900} s={0.9} />
    <Vig o={0.3} />
  </>);
};

// ---- E03 "Mas o moleiro teve uma ideia."  (6.10 - 8.30) the pivot: reaction + the only soft transition (swirl)
const E03: React.FC<ShotProps> = ({ t, T }) => {
  const cam = { x: 0, y: 0, z: pw(t, [[0, 1.0], [1.35, 1.04], [2.2, 1.14]], ease.io), ry: pw(t, [[0, -2], [2.2, 2]]) };
  return (<>
    <Plate src="bg_moinho.png" cam={cam} p={0.5} />
    <Rays cam={cam} T={T} x={540} y={-200} n={5} o={0.12} p={0.6} spread={26} />
    <Puppet t={t} cam={cam} src="ch_moleiro_preocupado.png" swaps={[[1.35, "ch_moleiro_piscando.png"]]} x={540} y={2060} h={1750} breathe={1.2} sway={0.5} nod={1.8} head={[[0, 0], [1.3, 0], [1.5, -8]]} />
    <Burst cam={cam} T={T} t0={1.35} x={540} y={820} r0={240} r1={430} n={12} dur={0.4} c="#ffe27a" />
    <Dust cam={cam} T={T} p={0.9} n={14} />
  </>);
};

// ---- E04 "Encheu cem sacos de farinha com areia."  (8.30 - 11.00) quantity: stack the items one per beat on a black void
// "cem" starts at 8.85 = 0.55 into the shot; the last item lands with the word "farinha" (9.70 = 1.40)
const SACOS: [number, number, number, number][] = [ // [pop time in the shot, x, y, rotation]
  [0.55, 270, 1420, -8], [0.70, 810, 1420, 7], [0.85, 540, 1300, 0], [1.00, 380, 1130, -5], [1.15, 700, 1130, 6], [1.30, 540, 960, 2],
];
const E04: React.FC<ShotProps> = ({ t, T }) => {
  const cam = { x: 0, y: 0, z: pw(t, [[0, 1.0], [2.7, 1.16]], ease.out) };
  return (<>
    <Black c="#0b0a0d" />
    <Rays cam={cam} T={T} x={540} y={-200} n={6} o={0.14} p={0.6} spread={30} />
    {SACOS.map(([t0, x, y, r], i) => t >= t0 ? <Prop key={i} cam={cam} asp={1} src="pr_saco.png" x={x} y={y - 80 * (1 - refPop(t, t0))} w={380} s={refPop(t, t0)} r={r} /> : null)}
    <Fall cam={cam} T={T} x={540} y={300} n={14} len={900} r={7} spread={620} speed={1.4} c="#d8b46a" on={t > 2.05} />
    <Burst cam={cam} T={T} t0={2.05} x={540} y={1100} r0={300} r1={520} n={12} dur={0.4} />
  </>);
};

// ---- E05 "O imperador mordeu o pão e quebrou três dentes."  (11.00 - 14.60) 3.6 s: pose swap at "quebrou", biggest change on the last word
const E05: React.FC<ShotProps> = ({ t, T }) => {
  const sh = shake(T, 12.8, 18);
  const sh2 = shake(T, 13.7, 26, 0.6);
  const cam = { x: sh.x + sh2.x, y: sh.y + sh2.y, z: pw(t, [[0, 1.0], [1.8, 1.08], [2.7, 1.2]], ease.dolly) };
  const dente = refPop(t, 2.7); // "dentes" starts at 13.70 = 2.70 into the shot
  return (<>
    <Plate src="bg_trono.png" cam={cam} p={0.5} />
    <Puppet t={t} cam={cam} src="ch_imperador_mordendo.png" swaps={[[1.8, "ch_imperador_dente.png"]]} x={540} y={2080} h={1800} breathe={1} sway={0.4} nod={1.2} head={[[0, 0], [1.7, 3], [1.9, -9]]} />
    <Burst cam={cam} T={T} t0={1.8} x={540} y={900} r0={240} r1={440} n={10} dur={0.35} />
    {dente > 0 ? <Prop cam={cam} asp={1} src="pr_dente.png" x={760 + 120 * dente} y={1180 - 380 * Math.sin(Math.PI * Math.min(1, (t - 2.7) / 0.9))} w={260} s={dente} r={(t - 2.7) * 420} /> : null}
    <Puff cam={cam} T={T} t0={2.7} x={540} y={1050} s={0.8} />
    <Burst cam={cam} T={T} t0={2.7} x={540} y={900} r0={280} r1={520} n={14} dur={0.45} c="#ffe27a" />
    <Vig o={0.3} />
  </>);
};

// ---- E06 "Moral da história: nunca confie num moleiro."  (14.60 - 18.50) end: one-line joke, verdict mark on the last word
const E06: React.FC<ShotProps> = ({ t, T }) => {
  const cam = { x: pw(t, [[0, 30], [0.4, 0]], ease.out), y: 0, z: pw(t, [[0, 1.0], [3.9, 1.07]], ease.out), ry: pw(t, [[0, 2], [3.9, -2]]) };
  return (<>
    <Plate src="bg_moinho.png" cam={cam} p={0.5} />
    <Puppet t={t} cam={cam} src="ch_moleiro_piscando.png" x={540} y={2060} h={1750} breathe={1.2} sway={0.5} nod={1.6} head={[[0, 0], [2.3, -6]]} />
    <Mark cam={cam} T={T} t0={16.9} x={820} y={760} kind="check" s={1.1} />
    <Burst cam={cam} T={T} t0={16.9} x={820} y={760} r0={200} r1={380} n={12} dur={0.4} c="#43d63a" />
    <Dust cam={cam} T={T} p={0.9} n={14} />
  </>);
};

// id (3+ letters: the camera life uses its characters), start/end on the narration clock, shot, transition, caption height.
// Cuts land about 0.1 s before the first word of the sentence. "swirl" only where the story pivots.
export const SHOTS: Shot[] = [
  { id: "e01", t0: 0, t1: 2.45, C: E01, capY: 900, push: 0.02 },
  { id: "e02", t0: 2.45, t1: 6.1, C: E02, capY: 1400 },
  { id: "e03", t0: 6.1, t1: 8.3, C: E03, inT: "swirl", inD: 0.3, outD: 0.3, capY: 1340 },
  { id: "e04", t0: 8.3, t1: 11.0, C: E04, capY: 1600 },
  { id: "e05", t0: 11.0, t1: 14.6, C: E05, capY: 1500 },
  { id: "e06", t0: 14.6, t1: 18.5, C: E06, capY: 1400 },
];
