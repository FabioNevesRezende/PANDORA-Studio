#!/usr/bin/env python3
"""Word times through PANDORA (no other speech recogniser is used here).
python scripts/transcribe.py audio/voice.wav --text script_tts.txt --out words.json
Calls `<PANDORA_PYTHON> -m pandora mini-palavras --audio ... --texto ... --saida ...` and rewrites its list
[{"palavra","inicio","fim"}] into the format the rest of the engine reads:
{"duration":s,"language":"pt","model":"pandora","words":[{"w":"word,","s":0.0,"e":0.3}],"segments":[{"s":..,"e":..,"text":..}]}
"""
import argparse, json, os, subprocess, sys, tempfile

ap = argparse.ArgumentParser()
ap.add_argument("audio")
ap.add_argument("--text", required=True, help="the narration text (script_tts.txt); PANDORA aligns it to the audio")
ap.add_argument("--out", default="words.json")
a = ap.parse_args()

py = os.environ.get("PANDORA_PYTHON")
if not py:
    sys.exit("PANDORA_PYTHON is not set: this script only works inside PANDORA. Do not use another speech recogniser.")
tmp = tempfile.mkdtemp(prefix="palavras_", dir=os.path.dirname(os.path.abspath(a.out)) or ".")  # next to the output, never on C:
raw = os.path.join(tmp, "palavras.json")
r = subprocess.run([py, "-m", "pandora", "mini-palavras", "--audio", a.audio, "--texto", a.text, "--saida", raw], capture_output=True, text=True)
if r.returncode != 0 or not os.path.exists(raw):
    sys.exit("mini-palavras failed: " + (r.stderr or r.stdout)[-500:])
lst = json.load(open(raw, encoding="utf8"))
words = [{"w": x["palavra"], "s": round(float(x["inicio"]), 3), "e": round(float(x["fim"]), 3)} for x in lst]
if not words:
    sys.exit("mini-palavras returned no words")
# segments = sentences (a word ending in . ! ? closes one)
segments, cur = [], []
for w in words:
    cur.append(w)
    if w["w"].rstrip("\"')").endswith((".", "!", "?", "…")):
        segments.append({"s": cur[0]["s"], "e": cur[-1]["e"], "text": " ".join(x["w"] for x in cur)}); cur = []
if cur:
    segments.append({"s": cur[0]["s"], "e": cur[-1]["e"], "text": " ".join(x["w"] for x in cur)})
d = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.audio], capture_output=True, text=True)
dur = float(d.stdout.strip()) if d.returncode == 0 and d.stdout.strip() else words[-1]["e"]
json.dump({"duration": round(dur, 3), "language": "pt", "model": "pandora", "words": words, "segments": segments}, open(a.out, "w", encoding="utf8"), indent=1, ensure_ascii=False)
for f in os.listdir(tmp): os.remove(os.path.join(tmp, f))
os.rmdir(tmp)
print(f"{len(words)} words, {dur:.1f}s audio -> {a.out}")
