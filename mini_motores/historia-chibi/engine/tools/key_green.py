# Chroma-key the flat #00FF00 backgrounds of generated cutouts to transparent PNGs, with despill and soft edges;
# also paints out the generator's sparkle watermark in the bottom-right corner of plates.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "libs_py"))  # packages installed inside the motor folder
import numpy as np
from PIL import Image, ImageFilter
def key(src, dst):
    im = np.asarray(Image.open(src).convert("RGB")).astype(np.float32)
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    gdom = g - np.maximum(r, b)                 # how much greener than the other channels
    a = np.clip(1 - (gdom - 40) / 80, 0, 1)      # >120 green dominance = fully transparent
    a = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))).astype(np.float32) / 255
    g2 = np.minimum(g, np.maximum(r, b) + 10)    # despill
    out = np.dstack([r, g2, b, a * 255]).clip(0, 255).astype(np.uint8)
    Image.fromarray(out, "RGBA").save(dst)
def plate(src, dst):
    # paint out the generator's sparkle / "AI" badge: detect small bright-or-odd marks in the bottom-right corner
    # (difference from a heavy median of the corner) and inpaint them from their surroundings.
    import cv2
    im = cv2.cvtColor(np.asarray(Image.open(src).convert("RGB")), cv2.COLOR_RGB2BGR)
    h, w = im.shape[:2]
    x0, y0 = int(w * 0.76), int(h * 0.85)
    corner = im[y0:, x0:]
    med = cv2.medianBlur(corner, 31)
    diff = np.abs(corner.astype(np.int16) - med.astype(np.int16)).max(axis=2)
    m = (diff > 16).astype(np.uint8) * 255
    m = cv2.dilate(m, np.ones((13, 13), np.uint8))
    mask = np.zeros((h, w), np.uint8); mask[y0:, x0:] = m
    # Flow's marks sit at fixed relative spots: the sparkle (~0.83 w, 0.905 h) and the 'AI' badge (~0.925 w, 0.965 h)
    cv2.circle(mask, (int(w * 0.831), int(h * 0.9055)), int(w * 0.05), 255, -1)
    cv2.ellipse(mask, (int(w * 0.926), int(h * 0.965)), (int(w * 0.055), int(h * 0.022)), 0, 0, 360, 255, -1)
    out = cv2.inpaint(im, mask, 9, cv2.INPAINT_TELEA)
    Image.fromarray(cv2.cvtColor(out, cv2.COLOR_BGR2RGB)).save(dst)
if __name__ == "__main__":
    mode, src, dst = sys.argv[1:4]
    os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True)  # engine/public/img nao vem na pasta
    (key if mode == "key" else plate)(src, dst)
