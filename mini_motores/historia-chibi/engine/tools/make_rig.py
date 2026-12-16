# Detect the neck pivot of every keyed character (public/img/ch_*.png) for the 2-part puppet rig (src/kit/rig.tsx).
# The chibi cast has big round pure-white heads: the largest roundish near-white blob in the upper 70 % is the head;
# its bottom edge is the neck line. Writes src/rig.json and rig_check.jpg (red line = neck, green dot = pivot).
# Fix any wrong pivot by hand in src/rig.json: {"ch_name": {"neck": 0.42, "cx": 0.5, "top": 0.1}} (fractions of the image).
#   python tools/make_rig.py            (run inside engine/)
import glob, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "libs_py"))  # packages installed inside the motor folder
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
ENG = os.path.dirname(HERE)
out_json = os.path.join(ENG, "src", "rig.json")
rig = json.load(open(out_json)) if os.path.exists(out_json) else {}
tiles = []
for f in sorted(glob.glob(os.path.join(ENG, "public", "img", "ch_*.png"))):
    name = os.path.basename(f)[:-4]
    a = np.array(Image.open(f).convert("RGBA")).astype(int)
    H, W = a.shape[:2]
    r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    white = (al > 200) & (r > 200) & (g > 205) & (b > 205) & ((np.maximum(np.maximum(r, g), b) - np.minimum(np.minimum(r, g), b)) < 40)
    white = ndimage.binary_opening(white, iterations=2)
    lab, n = ndimage.label(white)
    best = None
    for i, sl in enumerate(ndimage.find_objects(lab)):
        area = (lab[sl] == i + 1).sum(); cy = (sl[0].start + sl[0].stop) / 2
        h = sl[0].stop - sl[0].start; w = sl[1].stop - sl[1].start
        if cy < 0.7 * H and 0.6 < h / max(w, 1) < 1.6 and area > 0.015 * H * W and (best is None or area > best[0]):
            best = (area, sl)
    if best is None:
        print("no head found (set it by hand):", name); continue
    sl = best[1]
    if name not in rig:  # never overwrite a hand-fixed pivot
        rig[name] = {"neck": round(sl[0].stop / H, 3), "cx": round((sl[1].start + sl[1].stop) / 2 / W, 3), "top": round(sl[0].start / H, 3)}
    R = rig[name]
    im = Image.open(f).convert("RGBA"); bg = Image.new("RGBA", im.size, (60, 40, 60, 255)); bg.alpha_composite(im); d = ImageDraw.Draw(bg)
    d.line([(0, R["neck"] * H), (W, R["neck"] * H)], fill=(255, 0, 0, 255), width=6)
    d.ellipse([R["cx"] * W - 12, R["neck"] * H - 12, R["cx"] * W + 12, R["neck"] * H + 12], fill=(0, 255, 0, 255))
    tiles.append((name, bg.convert("RGB").resize((160, 287))))
json.dump(rig, open(out_json, "w"), indent=0)
if tiles:
    cols = 9; rows = (len(tiles) + cols - 1) // cols
    o = Image.new("RGB", (cols * 160, rows * 300), "white"); d = ImageDraw.Draw(o)
    for i, (n_, t) in enumerate(tiles):
        o.paste(t, ((i % cols) * 160, (i // cols) * 300 + 13)); d.text(((i % cols) * 160 + 2, (i // cols) * 300), n_[3:22], fill="black")
    o.save(os.path.join(ENG, "rig_check.jpg"))
print(len(rig), "rigged; look at rig_check.jpg")
