# Clean green key + generator-sparkle removal for Flow images. (needs opencv: see scripts/setup_check.py, it lives in ../.pylibs)
#   python key2.py key   src dst [--size 1080x1920]   -> RGBA, soft alpha, 2px edge erode, green spill removed, sparkle deleted
#   python key2.py plate src dst [--size 1080x1920]   -> RGB, sparkle inpainted
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".pylibs"))
import numpy as np, cv2
from PIL import Image
mode, src, dst = sys.argv[1:4]
size = (1080, 1920)
if "--size" in sys.argv:
    w, h = sys.argv[sys.argv.index("--size") + 1].split("x"); size = (int(w), int(h))
im = np.asarray(Image.open(src).convert("RGB")).astype(np.float32)
H, W = im.shape[:2]
# the generator's sparkle watermark: centre ~ (0.833 W, 0.906 H), radius ~ 0.04 W
wm = np.zeros((H, W), np.uint8)
cv2.ellipse(wm, (int(0.833 * W), int(0.906 * H)), (int(0.045 * W), int(0.032 * H)), 0, 0, 360, 255, -1)
if mode == "plate":
    out = cv2.inpaint(im.astype(np.uint8), wm, 9, cv2.INPAINT_TELEA)
    Image.fromarray(out).resize(size, Image.LANCZOS).save(dst)
    sys.exit(0)
r, g, b = im[..., 0], im[..., 1], im[..., 2]
gd = g - np.maximum(r, b)                       # green dominance
a = 1.0 - np.clip((gd - 18.0) / 55.0, 0, 1)     # soft alpha: strong green -> 0
# sparkle: on green -> cut away; over a character -> paint it out of the RGB, keep the alpha
ring = cv2.dilate(wm, np.ones((25, 25), np.uint8)) - wm
ringgreen = float((gd[ring > 0] > 40).mean()) if (ring > 0).any() else 1.0
if ringgreen > 0.6:
    a[wm > 0] = 0
else:
    im = cv2.inpaint(im.astype(np.uint8), wm, 9, cv2.INPAINT_TELEA).astype(np.float32)
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
a8 = (a * 255).astype(np.uint8)
a8 = cv2.erode(a8, np.ones((3, 3), np.uint8), iterations=1)   # pull the edge in ~1-2 px (kills the green rim)
a8 = cv2.GaussianBlur(a8, (3, 3), 0)
# keep only real objects: drop specks < 400 px
n, lab, st, _ = cv2.connectedComponentsWithStats((a8 > 40).astype(np.uint8), 8)
keep = np.zeros_like(a8, bool)
for c in range(1, n):
    if st[c, cv2.CC_STAT_AREA] >= 400: keep |= lab == c
a8 = np.where(keep, a8, 0).astype(np.uint8)
# despill: green never brighter than the mean of red and blue near edges / everywhere slightly
lim = (r + b) / 2 * 1.04 + 6
g2 = np.where(g > lim, lim, g)
rgb = np.stack([r, g2, b], -1).clip(0, 255).astype(np.uint8)
out = np.dstack([rgb, a8])
Image.fromarray(out, "RGBA").resize(size, Image.LANCZOS).save(dst)
