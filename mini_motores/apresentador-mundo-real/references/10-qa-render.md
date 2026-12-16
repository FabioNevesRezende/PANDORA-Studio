# 10 - The QA gate, then render

The person must never be the first one to find a mistake. Read `guia/qualidade.md`, run this after every draft.

## 1. Sheets of every second
`"$PANDORA_PYTHON" scripts/qa_sheets.py out/preview_480.mp4 --fps 4` -> `qa/cmp_###.jpg` (draft frames every 0.25 s). Open EVERY sheet.
For fixes, before/after proof grids at 0.2 s: `"$PANDORA_PYTHON" scripts/proof3.py <before.mp4> <after.mp4> <t0> <t1> 0.2 <name>`.

## 2. The checklist (write `qa/QA.md`, one line per item with PASS/FAIL and the second)
The list in `guia/qualidade.md` (no vanishing/pop-in/flicker, no moonwalking, no loops, z-order, no duplicates or half-cut props, mascot faces everywhere,
no green rims or logo, camera distance and blur per shot role, something moves in every second, impacts shake, captions on the right word, the ending).
Fix, re-render only the changed segments (delete their `.ok` files in `out/segs`), re-check. Repeat until all PASS.

## 3. Deliver
Preview: 480x852 30 fps. After the person approves: `node template/render.mjs --scale 1 --seg 10 --conc 2 --out out/final_1080.mp4` (1080x1920 30 fps, encoded with `PANDORA_CODIFICADOR`).
Optional sound effects: `"$PANDORA_PYTHON" scripts/mix.py --video out/final_1080.mp4 --voice projects/<id>/audio/voice.wav --cues projects/<id>/sfx_cues.json --out out/final_mix.mp4` keeps the voice first and the effects at 50-70 % of the voice level (copies the picture, no new encode); deliver `final_mix.mp4` then. Run `"$PANDORA_PYTHON" scripts/qa_video.py <the file to deliver> --audio projects/<id>/audio/voice.wav` (all commands run from the motor folder).
Copy the final MP4 to the path in `PANDORA_SAIDA` and tell the person it is done (PANDORA.md). Update `HANDOFF.md` and `state.json` at every milestone.
