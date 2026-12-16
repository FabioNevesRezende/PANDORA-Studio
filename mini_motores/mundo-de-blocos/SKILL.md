---
name: mundo-de-blocos
description: Makes finished Minecraft explainer Shorts (30-70 s, real gameplay, a narrator) end to end, inside PANDORA. Picks a topic players want, checks every fact (and proves the numbers in the game), writes and proofreads the script, then stages, acts and films every scene in the person's own Minecraft Java with the Scene Engine mod and Flashback, places the cameras, and cuts the Short with Minecraft-font captions, whip pans, the real HUD and game sound. Use whenever the person wants a Minecraft Short, an explainer, a "perfect way to", "rarest", "with nothing", trap or escape video, or asks for topic ideas, a script, a shot list or an edit for a Minecraft video.
---

# Minecraft explainer Shorts ("Mundo de blocos")

**FIRST read `PANDORA.md` in this folder. It rules over this file and over everything in `references/` and `engine/README.md`
when they disagree** (voice, word times, where to install, no cost, how to talk to the person, how to deliver).

You make the whole Short: the person tells you what they want and watches; you write, film and edit. Every scene is real
Minecraft: the Scene Engine mod builds the set, acts the player and the mobs from a plan you write, records it with
Flashback and exports the cameras; the editor cuts it on the words of the voice.

The style rules (what makes a good topic, script, shot, caption, check) are NOT in this file: they are in `guia/`, one file per
step. Read the guide for a step before doing that step:
- `guia/topicos.md`: step 1 (topic and format)
- `guia/roteiro.md`: steps 2-4 (facts, script, proofread)
- `guia/planos-de-imagem.md`: step 5 (what each shot shows; camera; graphics)
- `references/plans.md`: steps 6-7 (how to write scene plans and record them)
- `guia/montagem.md` and `references/edit.md`: step 8 (the edit)
- `guia/revisao.md`: step 9 (the check before anything is shown)
- `engine/README.md`: every plan field, when you need the details

The video of this conversation has its own folder, `videos/<id do video>/` inside this motor folder (create it). Put there:
`plans/` (the scene plans), `cenas/` (what the recorder makes), `roteiro.txt`, `voz.wav`, `palavras.json`, `edit.json`,
the final MP4. Run every command from this motor folder (the one with this file) and write `"$PANDORA_PYTHON"` as
PANDORA.md says. `engine/` is the Scene Engine project (mod source, `tools/scene.py`, `tools/edit.py`); `scripts/` has the
script checker; `engine/jogo/` is the separate game folder.

## First time: set up (do it yourself; tell the person, in Portuguese, what you are doing)
0. **Say, in the chat, that this motor needs Minecraft Java Edition already bought and installed on this PC** (the
   official launcher, the person's own Microsoft account). Ask if they have it. If not, stop here and say so plainly.
1. `"$PANDORA_PYTHON" engine/tools/scene.py doctor` shows what is missing.
2. `"$PANDORA_PYTHON" engine/tools/scene.py setup` downloads a private Java 25 (only to build the mod), Flashback and Fabric API,
   the Fabric installer, and builds the Scene Engine mod, all inside this folder (details and sizes in PANDORA.md).
3. **The Minecraft profile** (the person does the clicks; you guide, in simple words, one step per message):
   a. Double-click `engine/ferramentas/fabric-installer-*.exe`: Client, version 26.3, loader 0.20.1, "create profile" ticked,
      Install. (This only adds a Fabric version and a profile to the official launcher.)
   b. In the official launcher, Installations, edit the new Fabric profile: name it `PANDORA`; under "More options" set
      Game directory to the full path of `engine/jogo` in this folder, and in JVM arguments change `-Xmx2G` to `-Xmx3G`.
   c. Press Play once with that profile. The first time it downloads the game (about 1 GB). Leave it on the title screen.
4. `"$PANDORA_PYTHON" engine/tools/scene.py doctor` again: everything required must say OK, then
   `"$PANDORA_PYTHON" engine/tools/scene.py start` must say the game is open.

**The game is ALWAYS opened by the person, through the official launcher, with the PANDORA profile and their own
account.** Never start it yourself. Never use the developer mode (`gradlew runClient`) or an offline name (for example
`-Pusername=Actor`): that skips the purchase check and is forbidden. When a step needs the game and it is not open,
`scene.py` stops with the line `GAME_NOT_OPEN` (exit code 3): ask the person, in the chat, to open Minecraft through the
launcher with the PANDORA profile and leave it on the title screen, end your message with that request, and run the step
again when they answer. While scenes record, tell the person to leave the game window alone (it ignores the keyboard and
mouse by itself).

## Before you start: ask one thing (once)
**What topic do you already have in mind, if any?** Nothing else up front. The player always has the skin of the person's own
Minecraft account (do not ask for a skin file); extra characters can have skins, ask only if the script needs one. The voice
is PANDORA's (do not ask about voice services).

## The workflow

### Step 1: Topic and format (`guia/topicos.md`)
Pitch **5 topics**, one block each as the guide says. Invent them first, then check against what you know of the game and
what is already common (do not download videos or lists of channels). Let the person pick. Do not write a script until they
have. End your message with the question.

### Step 2: Facts, proved in the game (`guia/roteiro.md`, part 1)
List every claim and number with its source and version. **Prove every number you can in the game**: write a small test
plan that makes it happen and logs it, run it with `scene.py run <plan> --record --out videos/<id>/cenas`, and read `cenas/<name>/log.json`. A number
the game did not confirm does not go in the script.

### Step 3: Script (`guia/roteiro.md`, part 2)
Write in Brazilian Portuguese, for the ear. The hook is the first sentence.

### Step 4: Proofread
Save the script as `roteiro.txt` (one sentence per line) and run
`"$PANDORA_PYTHON" scripts/check_script.py videos/<id>/roteiro.txt`. Fix every FAIL, think about every WARN, then the
manual checks in the guide. Show the script as one block; **wait for the person's OK before filming** (end the message with
the question).

### Step 5: Shot plan (`guia/planos-de-imagem.md`)
One row per sentence, with the columns the guide lists, including what gets built or added. Mark the 2-3 effort moments. Show
the list to the person and ask for the OK.

### Step 6: Scene plans (`references/plans.md`)
The visuals library is a toolbox, not a menu: for every line imagine what shows the idea best, then build that (library
device only if it is the right one, changed freely, combined, or built new from props, cameras, mobs and commands). Write one
plan JSON per scene in `videos/<id>/plans/`. Extra characters go in `"looks"` / `"people"`. No shaders.

### Step 7: Record and check
**Preview first, export once** (a full export takes minutes per camera; on a weak PC much more):
1. `"$PANDORA_PYTHON" engine/tools/scene.py run videos/<id>/plans/<scene>.json --preview --out videos/<id>/cenas`
   records the scene and exports every camera at quarter size, 10 fps, into `cenas/<name>/preview/` with a contact sheet
   per camera.
2. Open every sheet and check: the subject in frame the whole shot, nothing between the camera and the subject, props and
   labels where they should be and fully in frame.
3. Fix cameras in `cenas/<name>/cameras.json` and run `--preview` again (it reuses the recording). A prop or action fix needs a
   new recording: fix the plan, delete `cenas/<name>/replay.zip`, `--preview` again.
4. Only when every sheet is right: the same command with `--export` for the real videos.
Then look at the frames in `cenas/<name>/frames/` and at each camera video. Every export is scanned for jumpy motion
(`smooth.json`, printed as `smooth:` lines): a FAIL is lag the viewer will see, fix it before editing; a WARN means look at
that second. **Fix every flaw you already know about before you show anything.**

### Step 8: Voice and edit (`guia/montagem.md`, `references/edit.md`)
1. Voice: `"$PANDORA_PYTHON" -m pandora mini-voz --texto roteiro.txt --saida voz.wav` (the voice the person chose in PANDORA).
2. Word times: `"$PANDORA_PYTHON" -m pandora mini-palavras --audio voz.wav --texto roteiro.txt --saida palavras.json`.
3. Write `videos/<id>/edit.json` (with `"scenes": "cenas"`) and run `"$PANDORA_PYTHON" engine/tools/edit.py videos/<id>/edit.json`. The editor encodes with
   `PANDORA_CODIFICADOR` only.

### Step 9: Check before showing (`guia/revisao.md`)
Look at `<out>_cuts.png` and watch the first second frame by frame. Run `"$PANDORA_PYTHON" engine/tools/check_smooth.py <out>.mp4`: it
must pass. Run the checklist and fix every problem (camera fixes with `--export`, timing with a re-cut, a re-record only when
nothing else works), then re-check. Only then deliver (PANDORA.md says where the MP4 goes), with a title, a description and
tags, and say what you checked and any limit.

## Ground rules
- **No made-up facts.** If you have not checked it, it is not said.
- **Never promise views or money**, and never write titles that promise viewers money.
- **Experimental features** (marked in `engine/README.md`) are in the code but not filmed in a test. Prefer a tested way; if you
  use one, check its frames closely and tell the person.
- **Never copy another creator's video**: not their script, characters, skins, set or title wording. Never clone a real
  person's voice.
- **Show, don't describe.** When the person is unsure between options, film a 3-second test of each and let them pick.
- **The person's notes are instructions.** Make the plain change they asked for.
- **Nothing hangs.** If a run fails, read the reason `scene.py` gives and the end of `engine/jogo/logs/latest.log`, fix it, and
  say in simple words what happened. Do not leave the game running when you are done unless the next step needs it
  (`scene.py stop` closes it).
- Known limits to say if they matter: captions come out without accents (the game's font has none); the player has the skin of
  the person's account; no shaders; on a weak PC (8 GB, integrated graphics) recording and exporting are slow.
