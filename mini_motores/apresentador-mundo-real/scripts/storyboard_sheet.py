#!/usr/bin/env python3
"""Assemble rendered storyboard stills (f_<t>.png) into one numbered sheet, 10 per row.
  python scripts/storyboard_sheet.py projects/<slug>/storyboard/frames projects/<slug>/storyboard/frames_60.jpg"""
import glob, os, sys
from PIL import Image, ImageDraw
src, out = sys.argv[1], sys.argv[2]
fs = sorted(glob.glob(os.path.join(src, "f_*.png")), key=lambda f: float(os.path.basename(f)[2:-4]))
W, H, C = 216, 384, 10; R = (len(fs) + C - 1) // C
S = Image.new("RGB", (C * W, R * (H + 18)), "black"); d = ImageDraw.Draw(S)
for i, f in enumerate(fs):
    x, y = (i % C) * W, (i // C) * (H + 18)
    S.paste(Image.open(f).convert("RGB").resize((W, H)), (x, y + 18)); d.text((x + 3, y + 3), f"#{i + 1}  {float(os.path.basename(f)[2:-4]):.1f}s", fill="yellow")
S.save(out); print(len(fs), "frames ->", out)
