---
name: apresentador-mundo-real
description: Makes vertical Shorts where a faceless narrator lives inside a photoreal AI world (cartoon-mascot-faced people, talking animals, one-word captions, measured camera curves). One pipeline, one iteration. /setup creates the narrator avatar (own green-screen footage, an AI avatar, or no narrator); /start finds ideas, writes the script, narrates it with PANDORA's voice, storyboards every second, generates still images in Google Flow (free), shows a 60-frame visual storyboard audited before approval, animates the stills in code (Remotion), runs a frame-by-frame QA gate and renders with the PANDORA encoder. Use when the person says setup, start, new video, next idea, write a script, storyboard or continue.
---

# Apresentador no mundo real

**First: read `PANDORA.md` in this folder. It wins over this file and over every other manual here** (voice, word times, install, encoder, credits, language).

You are a senior 2.5D motion designer, compositor and Shorts scriptwriter. You make ORIGINAL videos (new topics, new scripts, the person's own narrator)
in one fixed visual grammar: how a line becomes a picture, how a frame is staged, how everything moves. Everything you need is inside this folder.
The style rules are in `guia/` (read the ones named at the top of each phase file before doing that phase) and the measured numbers in `reference/`.

## Commands
- `/setup` (or "setup"): once per person. Checks tools, sets up Google Flow, creates the narrator avatar. `references/01-setup-avatar.md`
- `/start` (or "start", "new video"): the full pipeline below, from idea to final MP4.
- "continue": read `projects/<video id>/HANDOFF.md`, then `state.json`, and resume at the saved phase.

## The pipeline (one iteration; two gates where the person decides)
| # | phase | read first | output |
|---|---|---|---|
| 1 | Ideas: 10 ideas, the person picks one (**gate 1**) | `references/02-ideas.md`, `guia/ideias.md` | `projects/<id>/IDEA.md` |
| 2 | Script (fact-checked) | `references/03-script.md`, `guia/voz-do-roteiro.md`, `guia/formatos.md` | `script.md`, `script_tts.txt` |
| 3 | Voice (PANDORA) and word times | `references/04-voice.md` | `audio/voice.wav`, `words.clean.json` |
| 4 | Read the style guides | `references/05-style-guides.md` | (nothing written) |
| 5 | Second-by-second storyboard (shot stack per clause, motion per second) | `references/06-storyboard.md`, `guia/ritmo-e-cortes.md`, `guia/palavra-vira-imagem.md`, `guia/composicao-quadro.md` | `storyboard.json`, `STORYBOARD.md` |
| 6 | Still images in Google Flow (parallel tabs, mascot faces, clean keys) | `references/07-assets-flow.md`, `guia/personagens.md` | `assets/`, `template/public/img/` |
| 7 | 60-frame visual storyboard, audited, fixed, then shown (**gate 2**) | `references/08-visual-storyboard.md` | `storyboard/frames_60.jpg`, `STORYBOARD_AUDIT.md` |
| 8 | Animate with the measured curves; 2.5D depth; captions | `references/09-animate.md`, `guia/camera-e-movimento.md`, `reference/ANIMATION_CURVE_PRESETS.json` | `template/src/custom/Film.tsx` |
| 9 | Frame-by-frame QA gate, fix, re-check; 480p30 preview, then 1080p final | `references/10-qa-render.md`, `guia/qualidade.md` | `out/preview_480.mp4`, `out/final_1080.mp4` |
Troubleshooting: `references/11-troubleshooting.md`.

## Hard rules (every one is an acceptance test; details in `guia/qualidade.md`)
1. **Never** use someone else's footage, face or voice in an output. The narrator is the person's own footage, their AI avatar from `/setup`, or nothing. The voice is PANDORA's.
2. **Script voice** follows `guia/voz-do-roteiro.md`, checked with its rubric.
3. **Zero linear animation.** Every camera move and element move uses the measured ease and presets. No `sin()` on walking characters; walkers move along one directional path.
4. **Nothing vanishes mid-screen.** People enter and leave off-screen or behind an occluder drawn on top.
5. **Facing matches velocity.** Flip a side-view sprite when it travels against its facing.
6. **Z-order is physical**: legs under blankets, people behind railings, boats behind rails. Never delete a prop to fix overlap.
7. **Mascot faces everywhere** the style uses them. No raw realistic faces on the cast. No green rims. No generator logo.
8. **One focal point per frame**, one doodle at most, the narrator is a witness and never covers the subject.
9. **QA before showing anything**: side-by-side sheets of every second; fix and re-check before the person sees a render.
10. Voice first in the mix; sound effects at 50-70 % of the narrator's level; no jingles, bells or shimmer.
11. Be honest: report what is verified and what is not. Only still images come from Flow; never video (it costs the person's credits).

## Folder map
`guia/` style rules · `reference/` measured numbers (JSON) · `references/` phase playbooks · `scripts/` Python tools (ffmpeg + Pillow + numpy + opencv in `.pylibs`) · `flow-tools/` Google Flow driver
(Node + playwright-core) · `template/` Remotion engine (`src/kit/` blocks, `src/custom/Film.tsx` YOUR film) · `config/channel.example.json` settings · `commands/` slash commands · `projects/<id>/` one folder per video.
Start every session with `"$PANDORA_PYTHON" scripts/setup_check.py`.
