# 01 - /setup: tools, Google Flow access, and the narrator avatar

Run once per person (run again any time to change the avatar). Ask the questions in ONE chat message, then do the rest yourself. Speak Portuguese, no commands in the messages (PANDORA.md).

## 1. Tools
`"$PANDORA_PYTHON" scripts/setup_check.py` reports ffmpeg/ffprobe, numpy and Pillow (they come with PANDORA), opencv, Node,
`template/node_modules`, `flow-tools/node_modules` and whether `PANDORA_CODIFICADOR` is set. First run only, after saying the
sizes in one sentence ("vou instalar o motor de animação, uns 300 MB, e uma biblioteca de imagem, uns 50 MB, tudo dentro da pasta do motor"):
`"$PANDORA_PYTHON" scripts/setup_check.py --install`. It installs `template/node_modules` (Remotion, about 300 MB), `flow-tools/node_modules`
(playwright-core, about 10 MB) and opencv into `.pylibs/` (about 50 MB). Nothing global, nothing on C:. Never download anything else silently.
There is no speech recogniser to install: word times come from PANDORA (`scripts/transcribe.py`).

## 2. Google Flow (free image generation)
1. `node flow-tools/launch.mjs` opens Chrome/Edge with a separate profile (`.flow-profile/` inside this folder) and a DevTools port (9333).
2. Tell the person: "Entre na sua conta Google nessa janela, abra https://flow.google.com e crie ou abra um projeto. Me avise quando estiver vendo o projeto." Never type their password; wait for their answer (end your message with the question).
3. `node flow-tools/new_projects.mjs 4` opens more project tabs for parallel generation and writes their ids into `flow-tools/projects.txt`
   (the first open project is included). More tabs = faster batches (one job per tab per round). On a weak PC prefer 3-4 tabs.
4. Only still images are ever generated. Never use any Flow video or clip function (it spends the person's credits).

## 3. The narrator avatar (ask exactly this, in one message)
"Seu vídeo tem um apresentador que vive dentro de cada cena. Como você quer o seu?
 A) Meu próprio vídeo: eu gravo na frente de uma tela verde (te passo a lista de poses).
 B) Um avatar de IA: me diga 1) a roupa, 2) o rosto (um vazio preto liso, uma máscara, um rosto de desenho de mascote ou outra coisa), 3) corpo/idade/estilo.
 C) Sem apresentador."

### A) Own footage
Give the person `references/avatar_pose_list.md` (13 poses, each 3-5 s, full body, evenly lit green screen, camera at chest height,
1080x1920 or larger). Key with `"$PANDORA_PYTHON" scripts/key2.py key <frame.png> <out.png>` (soft key, despill, 2 px erode, generator-logo removal).
For moving poses, extract frames at 30 fps with ffmpeg and key every frame into `avatar/poses/<pose>/f_####.png`.

### B) AI avatar (generated in Flow)
1. Write `avatar/AVATAR.md`: one paragraph that is used WORD FOR WORD in every prompt (outfit, face treatment, build, shoes).
2. Generate the master turnaround (front, 3/4, side, back) on flat green #00FF00, then the 13 standard poses
   (`references/avatar_pose_list.md`) in parallel: `"$PANDORA_PYTHON" scripts/flow_jobs.py avatar avatar/AVATAR.md` then
   `node flow-tools/multi.mjs flow-tools/jobs_avatar_r1.json` (one command per round file).
3. Key and split every pose: `"$PANDORA_PYTHON" scripts/ingest_layers.py avatar` -> `template/public/img/avatar_<pose>.png` and `template/public/parts.json`.
4. Show the person one contact sheet of all poses (`"$PANDORA_PYTHON" scripts/contact_sheet.py template/public/img "avatar_*"`) and
   regenerate any pose they reject. Save their approval in `avatar/approval.json`. Describe the sheet in simple words in the chat and ask which poses to redo.

### C) No narrator
Set `"narrator": "none"` in `config/channel.json`. The storyboard then never places a host.

## 4. Save the settings
Copy `config/channel.example.json` to `config/channel.json` and fill in the narrator type. The voice always comes from PANDORA
(`voice.source` stays `pandora`). Write `projects/README.md` explaining that every video lives in `projects/<video id>/`.
