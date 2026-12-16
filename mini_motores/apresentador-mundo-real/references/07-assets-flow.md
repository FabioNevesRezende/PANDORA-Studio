# 07 - Generating every asset in Google Flow (still images only, parallel, clean)

Read `guia/personagens.md` first. Prerequisite: `/setup` done (signed-in Flow window on port 9333, tabs listed in `flow-tools/projects.txt`).
Only images. Never ask Flow for video: it spends the person's credits.

## 1. Prompts
`"$PANDORA_PYTHON" scripts/flow_jobs.py storyboard projects/<id>` turns `assets/ASSET_LIST.md` + `storyboard.json` into jobs (one job per shot: a plate + its layers, up to 5 images per job). Prompt rules:
- Plates: "Photorealistic cinematic still: <place, period, light>. No people." Plates are quieter than the subject.
- People: "A real photograph of <body, clothes, pose>; ONLY the head is replaced by a flat 2D cartoon face drawing with NO white border ... Isolated on a flat pure green #00FF00 background." (the exact wording is in `scripts/flow_jobs.py`; the look of the face is in `guia/personagens.md`. Without "NO white border" Flow draws stickers.)
- Expressions are separate images (neutral / shocked / terrified / sleepy / eyes closed) so faces can change on the word.
- Walkers: say the walking direction ("walking to the left") and record the facing in `template/public/facing.json` as `{"<layer name>": -1|0|1}` (-1 left, +1 right, 0 camera).
- Narrator: paste `avatar/AVATAR.md` word for word plus the pose from the pose list.
- Attach your own approved plate as the reference when layers must match its camera.

## 2. Run (parallel)
`node flow-tools/multi.mjs projects/<id>/flow/jobs_r1.json` (one job per project tab; a round of several jobs takes a few minutes; run rounds back to back, one file per round). Flow images cost 0 credits. If a tab fails to send, run only that job again.
Say in one chat sentence how long it will take before starting.

## 3. Ingest
`"$PANDORA_PYTHON" scripts/ingest_layers.py projects/<id>` keys every layer with `scripts/key2.py` (soft key, despill, 2 px erode, the generator's sparkle logo removed: cut on green, inpainted on plates), splits multi-person layers into separate sprites (`scripts/split_cast.py`), writes `template/public/img/` and `template/public/parts.json`.

## 4. Check before going on
`"$PANDORA_PYTHON" scripts/contact_sheet.py template/public/img "*"` and LOOK at the sheet: wrong picture for its name (Flow sometimes returns tiles out of order: match by content, not by title), realistic faces, white sticker borders, cut-off heads, duplicates, logos, green rims. Regenerate failures now, not after animating.
