#!/usr/bin/env python3
"""QA sheets: frames every 1/fps s of a draft (and optionally a reference row above), timestamped, one sheet per chunk.
  python scripts/qa_sheets.py out/preview_480.mp4 [--fps 4] [--chunk 6] [--ref reference.mp4] [--out qa]"""
import argparse, os, subprocess
import numpy as np
from PIL import Image, ImageDraw
ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("--fps", type=float, default=4); ap.add_argument("--chunk", type=float, default=6)
ap.add_argument("--ref"); ap.add_argument("--out", default="qa"); a = ap.parse_args()
W, H = 120, 213
def grab(v):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", v, "-vf", f"fps={a.fps},scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
B = grab(a.video); A = grab(a.ref) if a.ref else None
n = len(B) if A is None else min(len(A), len(B)); per = int(a.chunk * a.fps); rows = 1 if A is None else 2
os.makedirs(a.out, exist_ok=True)
for s in range(0, n, per):
    k = min(per, n - s); S = Image.new("RGB", (per * W, rows * H + 14), "black"); d = ImageDraw.Draw(S)
    for i in range(k):
        if A is not None: S.paste(Image.fromarray(A[s + i]), (i * W, 14))
        S.paste(Image.fromarray(B[s + i]), (i * W, 14 + (rows - 1) * H)); d.text((i * W + 2, 1), f"{(s + i) / a.fps:.2f}", fill="yellow")
    S.save(os.path.join(a.out, f"cmp_{s / a.fps:05.1f}.jpg"))
print("sheets:", (n + per - 1) // per, "->", a.out, "(open every one)")
