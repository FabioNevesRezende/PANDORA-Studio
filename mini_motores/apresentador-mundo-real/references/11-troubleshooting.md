# 11 - Troubleshooting

| symptom | cause | fix |
|---|---|---|
| Flow job "SEND FAIL locator.click timeout" | the tab is hidden or an overlay is open | `multi.mjs` reloads and fronts each tab; run just that job again |
| downloaded image is a different picture than its title | Flow renames tiles late / grabs a stale image | download by media id (`flow-tools/dl_ids.mjs`), check every image on a contact sheet |
| Flow made a full cartoon person or a white-bordered sticker face | prompt too vague | use the exact people prompt in `scripts/flow_jobs.py` (real photograph, ONLY the head, NO white border) |
| Flow returned realistic faces | expression not specified per image | ask for each expression as its own image, mascot wording every time |
| green rims around people | hard key | `scripts/key2.py` (despill + 2 px erode); never use a plain chroma key |
| a sparkle logo in the bottom-right corner | generator watermark | `key2.py` removes it (cut on green, inpainted on plates) |
| `ModuleNotFoundError: cv2` | opencv not installed | `"$PANDORA_PYTHON" scripts/setup_check.py --install` (about 50 MB, into `.pylibs`) |
| host huge in the first frames | box measured on a zooming frame + camera zoom = double scaling | use a fixed box in punch-out shots |
| characters "slide back" | `sin()` path or travel against facing | `Passer` + `public/facing.json` |
| people disappear mid-screen | opacity cut | paths end off-screen or behind an occluder |
| Remotion: "width must be an integer" | fractional --scale | render at 0.5, downscale with ffmpeg |
| Remotion "Target closed" in a long render | browser hiccup (weak PC, low memory) | run again with `--conc 1` or 2; finished segments are skipped |
| render stops with "PANDORA_CODIFICADOR is not set" | the engine was not started by PANDORA | stop and tell the person; never switch to a software encoder |
| `mini-palavras` fails | voice file or text missing | check the paths; do not use another recogniser |
