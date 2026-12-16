#!/usr/bin/env python3
"""Voice-first mix: the voice-over at -14 LUFS, sound effects from sfx_cues.json placed on their times at 50-70 % of the
voice level (default 0.6), then muxed onto the silent render.
  python scripts/mix.py --video out/final_silent.mp4 --voice audio/voice.wav --cues sfx_cues.json --out out/final_1080.mp4
sfx_cues.json: [{"t": 6.0, "file": "sfx/shake.wav", "gain": 0.6}, ...]  (CC0 or your own sounds; no jingles, bells or shimmer)"""
import argparse, json, subprocess
ap = argparse.ArgumentParser(); ap.add_argument("--video", required=True); ap.add_argument("--voice", required=True); ap.add_argument("--cues"); ap.add_argument("--out", required=True)
a = ap.parse_args()
cues = json.load(open(a.cues)) if a.cues else []
inputs = ["-i", a.video, "-i", a.voice]; flt = ["[1:a]loudnorm=I=-14:TP=-1.5:LRA=7[v]"]; mixin = ["[v]"]
for k, c in enumerate(cues):
    g = min(0.7, max(0.5, float(c.get("gain", 0.6))))
    inputs += ["-i", c["file"]]; flt.append(f"[{k + 2}:a]volume={g},adelay={int(c['t'] * 1000)}|{int(c['t'] * 1000)}[s{k}]"); mixin.append(f"[s{k}]")
flt.append("".join(mixin) + f"amix=inputs={len(mixin)}:normalize=0:duration=first[m]")
subprocess.run(["ffmpeg", "-y", "-v", "error"] + inputs + ["-filter_complex", ";".join(flt), "-map", "0:v", "-map", "[m]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", a.out], check=True)
print("wrote", a.out)
