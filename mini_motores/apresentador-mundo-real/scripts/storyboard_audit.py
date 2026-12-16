#!/usr/bin/env python3
"""Audit sheet for the visual storyboard: one labelled image per frame (storyboard/audit_##.jpg) and a table to fill
(STORYBOARD_AUDIT.md) with the checklist of guia/qualidade.md. Look at every image before filling its row.
  python scripts/storyboard_audit.py projects/<slug>"""
import glob, json, os, sys
from PIL import Image, ImageDraw
pj = sys.argv[1]; sb = json.load(open(os.path.join(pj, "storyboard.json"), encoding="utf8"))
fr = sorted(glob.glob(os.path.join(pj, "storyboard", "frames", "f_*.png")), key=lambda f: float(os.path.basename(f)[2:-4]))
W, H = 360, 640
rows = ["| # | t | shot | camera distance | stack (plate/life/narrator/subject/occluder) | mascot faces | one focal point | caption | issue |", "|---|---|---|---|---|---|---|---|---|"]
for i, f in enumerate(fr):
    t = float(os.path.basename(f)[2:-4]); shot = next((s for s in sb["shots"] if s["t0"] <= t < s["t1"]), sb["shots"][-1])
    S = Image.new("RGB", (W, H + 20), "black"); S.paste(Image.open(f).convert("RGB").resize((W, H)), (0, 20))
    ImageDraw.Draw(S).text((4, 3), f"#{i + 1} {t:.1f}s {shot['id']}", fill="yellow")
    S.save(os.path.join(pj, "storyboard", f"audit_{i + 1:02d}.jpg")); rows.append(f"| {i + 1} | {t:.1f} | {shot['id']} |  |  |  |  |  |  |")
p = os.path.join(pj, "STORYBOARD_AUDIT.md")
if not os.path.exists(p): open(p, "w", encoding="utf8").write("# Storyboard audit (fill every cell after LOOKING at audit_##.jpg)\n\n" + "\n".join(rows) + "\n")
print(len(fr), "audit images; fill", p)
