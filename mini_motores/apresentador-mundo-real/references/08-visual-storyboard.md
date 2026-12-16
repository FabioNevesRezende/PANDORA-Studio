# 08 - The 60-frame visual storyboard, audited before the person sees it (gate 2)

Read `guia/composicao-quadro.md` and `guia/qualidade.md` first.

## 1. Build the frames
Write the shots into `template/src/custom/Film.tsx` as STILL compositions first (plate + layers at their first-frame positions, captions on, no motion yet), using `template/src/kit/*` (see the starter in that file). Then:
```
node template/stills.mjs --out projects/<id>/storyboard/frames --scale 0.5 --t <times from the next command>
"$PANDORA_PYTHON" scripts/storyboard_times.py projects/<id> --n 60
"$PANDORA_PYTHON" scripts/storyboard_sheet.py projects/<id>/storyboard/frames projects/<id>/storyboard/frames_60.jpg
```
(`storyboard_times.py` prints the times; pass them after `--t`.) Frame capture runs in the browser, partly on the processor: say so in one sentence first. Default: one frame per second of the voice-over; the person decides the count.

## 2. Audit before showing anything
`"$PANDORA_PYTHON" scripts/storyboard_audit.py projects/<id>` writes `storyboard/audit_##.jpg` and a table `STORYBOARD_AUDIT.md`. Look at every image and fill one row per frame:
camera distance for the shot role, stack (plate / background life / narrator / subject / occluder), mascot faces, one focal point, caption, issue.
Checklist per frame: one focal point; subject face below the caption band; narrator placed as a witness (or absent when the subject needs the frame); an occluder or frame-edge element;
correct z-order (blanket over legs, people behind railings); no duplicates; no half-cut props; no logo or green rim.

## 3. Fix, regenerate, re-audit
Fix every issue (regenerate the layer, re-place, re-crop), re-render the frames, re-run the audit until the table is clean. Only then tell the person what the audit fixed and ask for approval (**gate 2**), ending your message with the question. Apply their changes the same way.
