# 09 - Animate

Read `guia/camera-e-movimento.md`, `reference/ANIMATION_CURVE_PRESETS.json` and the starter in `template/src/custom/Film.tsx`.

## Building blocks
- `template/src/kit/refkit.tsx`: `E(u)` the measured ease (21-point table); `mv()` / `kf()` move values on it; `camPreset(name, t, d, opts)` the camera presets
  (`push` 4-11 %, `punch_out` 1.335 -> 1.0 in 6 frames and only at the video opening, `seek_jerk` 6 % push + 5-14 px shudder, `impact_shake` 10-30 px decaying over 0.6-1.6 s, `pan` 180-650 px, `pull_back` 1.2 -> 1.0 in 0.25 s as a transition, `camera_pass` 0.28 s whip-in then handheld shake);
  `Full` plate/occluder cards with depth (`p` < 1 = farther, parallax for free) and blur (depth of field); `Sprite` people with idle life (breath, sway around the feet, own phase).
- `template/src/kit/cena.tsx`: `All` (every piece of a layer), `At` (place a layer in a box `[centre x, top, height]`), `Host` (the narrator), `Passer` (walkers: one directional path on the ease, auto-flip by facing from `public/facing.json`, start and end off-screen or behind an occluder drawn on top; no opacity cuts, no oscillation).
- `template/src/kit/doodles.tsx`: question mark, Zz, music notes, speech bubble, `shake`. `template/src/kit/extras.tsx`: a water plane and an overlay card. `template/src/kit/plates.tsx`: plates and cut-outs.

## Rules
1. Every shot: a camera move from the presets (pass `life: 0` in Film.tsx so the engine adds no second push), life on every standing character, one world motion where the storyboard asks for it, events on their trigger words.
2. Shakes carry over a cut when the action does.
3. State changes on the word (eyes open, faces turn terrified, expression change then head tilt 0.4 s later).
4. Hard cuts only between shots; pull-back and camera-pass are camera moves.
5. Captions come from `words_caption.json` automatically (`kit/captions.tsx`).
6. Draft (tell the person it takes a while and uses the processor to draw the frames; the video itself is encoded by the graphics card):
   `node template/render.mjs --scale 0.5 --seg 10 --conc 2 --out out/draft_540.mp4` then
   `ffmpeg -i out/draft_540.mp4 -vf scale=480:852 -c:v $PANDORA_CODIFICADOR out/preview_480.mp4` (fractional `--scale` values other than 0.5 fail in Remotion; always the PANDORA encoder, never a software one).
   On a weak PC keep `--conc` at 2.
