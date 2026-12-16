# Split every keyed full-frame cast layer (template/public/img/*_cast.png) into separate character sprites,
# so each person can move on their own (idle sway/breath, walks, entrances). Writes img/parts/<name>_<k>.png and
# public/parts.json {name: [[file, x0, y0, x1, y1, area], ...]} sorted left -> right. Pieces closer than ~6 px merge.
import glob, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".pylibs"))
import numpy as np, cv2
from PIL import Image
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(P, "template", "public", "img"); OUTD = os.path.join(IMG, "parts"); os.makedirs(OUTD, exist_ok=True)
pats = sys.argv[1:] or ["s??_cast.png", "s??_var.png", "v??_*.png", "h??_*.png"]
meta = json.load(open(os.path.join(P, "template", "public", "parts.json"))) if os.path.exists(os.path.join(P, "template", "public", "parts.json")) else {}
for pat in pats:
    for f in sorted(glob.glob(os.path.join(IMG, pat))):
        name = os.path.basename(f)[:-4]
        im = np.asarray(Image.open(f).convert("RGBA"))
        a = im[..., 3]
        m = cv2.dilate((a > 30).astype(np.uint8), np.ones((7, 7), np.uint8))
        n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
        parts = []
        for c in range(1, n):
            x, y, w, h, area = st[c]
            if area < 2500: continue
            sub = im[y:y + h, x:x + w].copy()
            sub[..., 3] = np.where(lab[y:y + h, x:x + w] == c, sub[..., 3], 0)
            parts.append((int(x), int(y), int(x + w), int(y + h), int(area), sub))
        parts.sort(key=lambda p: p[0])
        meta[name] = []
        for k, (x0, y0, x1, y1, area, sub) in enumerate(parts):
            fn = f"{name}_{k}.png"
            Image.fromarray(sub, "RGBA").save(os.path.join(OUTD, fn))
            meta[name].append([f"parts/{fn}", x0, y0, x1, y1, area])
        print(name, len(parts), "parts")
json.dump(meta, open(os.path.join(P, "template", "public", "parts.json"), "w"))
