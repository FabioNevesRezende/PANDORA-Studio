# 06 - Second-by-second storyboard

Read `guia/ritmo-e-cortes.md`, `guia/palavra-vira-imagem.md`, `guia/composicao-quadro.md` and `guia/formatos.md` before writing a single shot.

## 1. Shots (cuts)
Split `words.clean.json` into clauses. A clause is a shot when it changes place, time or main actor; pivot words cut on their onset; lists are held
shots with state changes; skits cut on every speaker line (rules and numbers in `guia/ritmo-e-cortes.md`). Check the shot budget before going on.

## 2. For every shot, brainstorm in this order (write the answers; they are the evidence)
1. Who is "you" here? 2. Where are we, literally (one plate)? 3. What is the verb (the one action)? 4. What does the viewer know that "you" does not (a cutaway)?
5. Where is the narrator (witness placement from the pose list, or none)? 6. What moves in the world? 7. Which word fires each event (0 to +0.2 s)?
8. Which camera move tells the emotion (`guia/camera-e-movimento.md`)?
Write three candidate pictures per shot, choose by the representation order in `guia/palavra-vira-imagem.md` and say in one line why the other two lost.

## 3. The stack and the motion, per shot
`projects/<id>/storyboard.json` (validated by `"$PANDORA_PYTHON" scripts/validate_storyboard.py projects/<id>/storyboard.json`):
```
{"format":"narrated","shots":[
 {"id":"s05","t0":7.80,"t1":10.67,"words":"acordando com um estrondo...","why":"...",
  "plate":{"prompt":"...","blur":1.4,"depth":0.92},
  "layers":[{"name":"homem_deitado","role":"subject","z":3,"pose":"lying","face":"sleepy"},
            {"name":"homem_sentado","role":"subject","z":3,"from":0.35},
            {"name":"cobertor","role":"occluder","z":5},
            {"name":"narrator:film_phone","role":"narrator","z":2,"box":[985,560,720],"blur":0.6}],
  "doodle":{"kind":"question","at":0.85},
  "camera":{"preset":"seek_jerk","push":0.06,"shake":[14,1.0]},
  "events":[{"t":0.35,"what":"senta","curve":"ease"}]}]}
```
Valid camera presets: push, punch_out, seek_jerk, impact_shake, pan, pull_back, camera_pass, measured (use `measured` only if you have your own curve).

## 4. Per second
Fill `STORYBOARD.md` with one row per SECOND (not per shot): `second | caption word(s) | picture | what moves this second | camera | sound`.
Every second must have something moving (camera, character life, world motion). If two seconds in a row only have breathing, add a world motion or an inner update.

## 5. Asset list
From the storyboard, write `assets/ASSET_LIST.md`: every plate (no people) and every layer (on green, mascot face, separate person per layer, side-view walkers with their facing).
Never plan a group image you will need to animate person by person.
