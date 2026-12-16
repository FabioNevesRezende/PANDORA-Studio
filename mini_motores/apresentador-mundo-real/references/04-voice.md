# 04 - Voice and word times (all through PANDORA)

1. Narrate: `"$PANDORA_PYTHON" -m pandora mini-voz --texto projects/<id>/script_tts.txt --saida projects/<id>/audio/voice_raw.wav`.
   This is the voice the person chose in PANDORA. Do not use any other voice service.
2. Word times: `"$PANDORA_PYTHON" scripts/transcribe.py projects/<id>/audio/voice_raw.wav --text projects/<id>/script_tts.txt --out projects/<id>/words.json`
   (an adapter over `pandora mini-palavras`; it writes the format the engine reads).
3. Tighten pauses and normalise loudness: `"$PANDORA_PYTHON" scripts/clean_audio.py projects/<id>/audio/voice_raw.wav projects/<id>/words.json --out projects/<id>/audio/voice.wav --words-out projects/<id>/words.clean.json`
   (gaps over 0.35 s are shortened; word times are remapped). From here on use `voice.wav` and `words.clean.json`.
4. Feed the engine: `"$PANDORA_PYTHON" scripts/preparar_render.py projects/<id>` (copies the voice and words into `template/public/` and writes the film length).
5. Captions are built from the word times: ONE word at a time, UPPERCASE, white Montserrat Bold with a heavy black outline, top band (numbers and sizes in `guia/legendas.md`). Numbers as digits.
6. Skits: label each word with its speaker (`"spk"` field) so the storyboard can cut on every line.
