# Step 8: Voice and edit (how the tool works)

The style numbers for the edit (cut rhythm, caption size and place, colour code, sound levels) are in
`guia/montagem.md`. This file only says how to run the editor.

## The voice and the word times
- The narration comes from PANDORA: `"$PANDORA_PYTHON" -m pandora mini-voz --texto roteiro.txt --saida voz.wav`.
  No other voice service. Trim any silence at the very start of the file before editing (the voice starts on frame 0).
- The word times come from PANDORA too:
  `"$PANDORA_PYTHON" -m pandora mini-palavras --audio voz.wav --texto roteiro.txt --saida palavras.json`
  (a list of `{"palavra", "inicio", "fim"}` in seconds). The editor reads that file as it is. If you leave `"words"` out of
  `edit.json`, the editor runs the command itself (it needs `"script"`).
- If a phrase of `"at"` is not found, open `palavras.json` and use the words as they were timed.

## edit.json
```json
{
  "voice": "voz.wav", "script": "roteiro.txt", "words": "palavras.json", "out": "short.mp4",
  "scenes": "cenas",
  "shots": [
    {"at": 0, "src": "line01/hook", "start": 8},
    {"at": "o pavio acende", "src": "line02/pov", "start": "creeper#1.swell_start-0.3", "band": "line02/pov"},
    {"at": "nivel dez", "src": "line03/orbit", "start": "xpLevel@big_orb-1.0", "whip": true}
  ],
  "captions": {"style": "minecraft", "keywords": {"creeper": "g", "boom": "r"}},
  "graphics": [{"kind": "text", "text": "3 BLOCOS", "color": "y", "at": "tres blocos", "dur": 1.8}],
  "sounds": [{"at": "nivel dez", "sound": "levelup", "vol": 0.6}]
}
```
Run `"$PANDORA_PYTHON" engine/tools/edit.py edit.json`. It writes the Short and `<out>_cuts.png` (a frame just after
every cut). Every field is explained at the top of `engine/tools/edit.py`.

## What the tool does by itself
- Each shot starts on the phrase named in `"at"`, shows the logged moment named in `"start"`, and lasts until the next shot.
- `whip`, `burst`, `shake`, `punch`, `split`, `speed`, `band` (the real HUD from a first-person camera along the bottom),
  captions, graphics (`text`, `death_screen`, `chat`, `iris`, `flash`) and game sounds (`whoosh`, `pop`, `click`,
  `levelup`, `orb`, `hit`, `explode`) are all in `edit.py`.
- Captions use the game's own font, which has **no accented letters**: they come out without accents ("nao", "voce").
  This is a known limit of the font. The voice is not affected.
- The loudness ends near -14 LUFS automatically.
- Every video file the editor writes is encoded with the encoder in `PANDORA_CODIFICADOR` (the graphics card's encoder
  that PANDORA chose). It never uses a processor-only encoder. Without that variable the editor stops.

## Check before showing
Look at the cuts sheet, then watch the first 2 seconds frame by frame and the whole thing once at full speed.
Then `"$PANDORA_PYTHON" engine/tools/check_smooth.py short.mp4`. The checklist is in `guia/revisao.md`.
