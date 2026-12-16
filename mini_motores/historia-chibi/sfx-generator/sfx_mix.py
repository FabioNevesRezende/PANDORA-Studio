"""Mix the narration with sound effects from a cue list, voice first.

  python sfx_mix.py --voice voice.wav --cues cues.json --sfx sfx --out mix.wav [--bed ambience_day_1.wav]

cues.json: [{"t": 0.45, "sfx": "gunshot_1", "level": 0.65}, {"t": 0.75, "sfx": "whoosh_2"}, ...]
  t      = seconds where the effect should PEAK (the picture event frame)
  level  = loudness relative to the narrator's peak level, 0.5-0.7 (house rule: effects sit at 50-70 % of the voice)
The ambience bed loops under the whole film at about 12 % of the voice. The result is loudness-normalised to -15 LUFS.
Needs: numpy and ffmpeg on PATH.
"""
import argparse, json, os, subprocess, wave
import numpy as np

SR = 48000


def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def save(path, x):
    y = (np.clip(x, -1, 1) * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(y.tobytes())


ap = argparse.ArgumentParser()
ap.add_argument("--voice", required=True)
ap.add_argument("--cues", required=True)
ap.add_argument("--sfx", default="sfx")
ap.add_argument("--bed")
ap.add_argument("--out", default="mix.wav")
a = ap.parse_args()

voice = load(a.voice)
vpk = np.percentile(np.abs(voice), 99.5) or 0.3
mix = voice.copy()
for c in json.load(open(a.cues, encoding="utf-8")):
    s = load(os.path.join(a.sfx, c["sfx"] + ".wav"))
    peak_at = int(np.argmax(np.abs(s)))
    i = int(c["t"] * SR) - peak_at
    lvl = float(c.get("level", 0.6))
    lvl = min(0.7, max(0.5, lvl))
    s = s / (np.max(np.abs(s)) or 1) * vpk * lvl
    a0, b0 = max(0, i), min(len(mix), i + len(s))
    if b0 > a0:
        mix[a0:b0] += s[a0 - i:b0 - i]
if a.bed:
    bed = load(a.bed)
    reps = int(np.ceil(len(mix) / len(bed)))
    bed = np.tile(bed, reps)[: len(mix)]
    mix += bed / (np.max(np.abs(bed)) or 1) * vpk * 0.12
tmp = a.out + ".tmp.wav"
save(tmp, mix / max(1.0, np.max(np.abs(mix))))
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", tmp, "-af", "loudnorm=I=-15:TP=-1:LRA=7", "-ar", str(SR), a.out], check=True)
os.remove(tmp)
print("wrote", a.out)
