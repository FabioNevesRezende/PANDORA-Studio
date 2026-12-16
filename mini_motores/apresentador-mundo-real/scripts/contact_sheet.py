#!/usr/bin/env python3
"""Labelled contact sheet of images on magenta (so missing alpha, green rims and logos are obvious).
  python scripts/contact_sheet.py template/public/img "avatar_*" [--out contact.jpg]"""
import argparse, glob, os
from PIL import Image, ImageDraw
ap = argparse.ArgumentParser(); ap.add_argument("folder"); ap.add_argument("pattern", nargs="?", default="*"); ap.add_argument("--out", default="contact.jpg"); a = ap.parse_args()
fs = sorted(glob.glob(os.path.join(a.folder, a.pattern + ".png")) + glob.glob(os.path.join(a.folder, a.pattern + ".jpg")))
W, H, C = 160, 284, 10; R = max(1, (len(fs) + C - 1) // C)
S = Image.new("RGB", (C * W, R * (H + 16)), (255, 0, 255)); d = ImageDraw.Draw(S)
for i, f in enumerate(fs):
    im = Image.open(f).convert("RGBA").resize((W, H)); bg = Image.new("RGBA", im.size, (255, 0, 255, 255)); bg.alpha_composite(im)
    x, y = (i % C) * W, (i // C) * (H + 16); S.paste(bg.convert("RGB"), (x, y + 16)); d.text((x + 3, y + 2), os.path.basename(f)[:-4][:24], fill="black")
S.save(a.out); print(len(fs), "images ->", a.out)
