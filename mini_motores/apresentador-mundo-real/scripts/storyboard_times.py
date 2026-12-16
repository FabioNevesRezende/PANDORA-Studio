#!/usr/bin/env python3
"""Times for the visual storyboard frames: N evenly spaced seconds across the voice-over, each nudged 0.3 s after its
shot's start so no frame lands on a cut.  python scripts/storyboard_times.py projects/<slug> --n 60"""
import argparse, json, os
ap = argparse.ArgumentParser(); ap.add_argument("project"); ap.add_argument("--n", type=int, default=60); a = ap.parse_args()
sb = json.load(open(os.path.join(a.project, "storyboard.json"), encoding="utf8"))
dur = max(s["t1"] for s in sb["shots"]); ts = []
for i in range(a.n):
    t = (i + 0.5) * dur / a.n
    for s in sb["shots"]:
        if s["t0"] <= t < s["t1"] and t - s["t0"] < 0.3: t = min(s["t1"] - 0.05, s["t0"] + 0.3)
    ts.append(f"{t:.2f}")
print(" ".join(ts))
