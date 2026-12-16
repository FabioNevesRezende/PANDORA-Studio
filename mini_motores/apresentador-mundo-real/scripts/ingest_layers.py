#!/usr/bin/env python3
"""Ingest Flow downloads into the engine: plates inpainted (logo removed), layers keyed (soft key, despill, erode, logo cut),
multi-person layers split into sprites, parts.json updated.
  python scripts/ingest_layers.py avatar            (avatar/flow/out/avatar_<pose>_NN.png -> img/avatar_<pose>[_k].png)
  python scripts/ingest_layers.py projects/<slug>   (assets/flow/<shot>_<n>_NN.png; the image Flow returns for a PLATE line is
                                                     the least-green one of its job; the rest are layers in prompt order)"""
import glob, os, subprocess, sys
import numpy as np
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(ROOT, "template", "public", "img"); os.makedirs(IMG, exist_ok=True)
K = os.path.join(ROOT, "scripts", "key2.py")
def green(f):
    a = np.asarray(Image.open(f).convert("RGB").resize((96, 170))).astype(int)
    return float(((a[..., 1] > 180) & (a[..., 0] < 120) & (a[..., 2] < 120)).mean())
def run(mode, src, dst): subprocess.run([sys.executable, K, mode, src, dst], check=True)
target = sys.argv[1]
if target == "avatar":
    fs = sorted(glob.glob(os.path.join(ROOT, "avatar", "flow", "out", "avatar_*.png")))
    groups = {}
    for f in fs: groups.setdefault(os.path.basename(f).rsplit("_", 1)[0], []).append(f)
    for g, lst in groups.items():
        for k, f in enumerate(lst):
            run("key", f, os.path.join(IMG, f"{g}.png" if len(lst) == 1 else f"{g}_{k + 1}.png"))
    patterns = ["avatar_*.png"]
else:
    fs = sorted(glob.glob(os.path.join(target, "assets", "flow", "*.png")))
    jobs = {}
    for f in fs: jobs.setdefault(os.path.basename(f).rsplit("_", 1)[0], []).append(f)
    for job, lst in jobs.items():
        shot, part = job.rsplit("_", 1)
        order = sorted(lst, key=green) if part == "0" else lst
        if part == "0":
            run("plate", order[0], os.path.join(IMG, f"{shot}_plate.png")); layers = order[1:]
        else:
            layers = order
        for k, f in enumerate(layers):
            run("key", f, os.path.join(IMG, f"{shot}_L{int(part) * 5 + k + 1}.png"))
    patterns = ["s*_L*.png"]
subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "split_cast.py")] + patterns, check=True)
print("ingested; now LOOK: python scripts/contact_sheet.py template/public/img \"*\"")
