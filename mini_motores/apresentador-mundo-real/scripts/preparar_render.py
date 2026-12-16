#!/usr/bin/env python3
"""Feed the render engine with one video: copies the cleaned voice and its word times into template/public and writes
the composition size/duration. Run after phase 3 (voice + words) and again if the voice changes.
  python scripts/preparar_render.py projects/<slug>            # uses audio/voice.wav + words.clean.json (or words.json)
Writes: template/public/voice.wav, template/public/words_caption.json, template/public/storyboard.json {"meta": {...}}.
"""
import json, os, shutil, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pj = sys.argv[1]
voice = os.path.join(pj, "audio", "voice.wav")
words = next((p for p in (os.path.join(pj, "words.clean.json"), os.path.join(pj, "words.json")) if os.path.exists(p)), None)
if not os.path.exists(voice) or not words:
    sys.exit("missing audio/voice.wav or words.json in " + pj)
pub = os.path.join(ROOT, "template", "public")
shutil.copyfile(voice, os.path.join(pub, "voice.wav"))
w = json.load(open(words, encoding="utf8"))
json.dump(w["words"], open(os.path.join(pub, "words_caption.json"), "w", encoding="utf8"), ensure_ascii=False)
r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", voice], capture_output=True, text=True)
dur = round(float(r.stdout.strip()) + 0.4, 2)  # a short tail after the last word
json.dump({"meta": {"fps": 30, "width": 1080, "height": 1920, "duration": dur, "audio": "voice.wav"}}, open(os.path.join(pub, "storyboard.json"), "w"), indent=1)
print(f"voice.wav, {len(w['words'])} words, duration {dur}s -> template/public")
