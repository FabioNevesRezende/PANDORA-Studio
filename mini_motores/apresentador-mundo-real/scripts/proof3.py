# rows: before / after, every step s over [t0,t1] -> proof/<name>.jpg (proof grid for a fix)
# python scripts/proof3.py <before.mp4> <after.mp4> <t0> <t1> <step> <name>
import os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
before, after, t0, t1, step, name = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), sys.argv[6]
os.makedirs("proof", exist_ok=True)
W, H = 135, 240
def fr(v, t):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.4f}", "-i", v, "-frames:v", "1", "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return Image.frombytes("RGB", (W, H), raw) if len(raw) == W * H * 3 else Image.new("RGB", (W, H))
ts = list(np.arange(t0, t1 + 1e-6, step)); cols = min(16, len(ts)); rows = (len(ts) + cols - 1) // cols
S = Image.new("RGB", (cols * W, rows * (2 * H + 14)), "black"); d = ImageDraw.Draw(S)
for i, t in enumerate(ts):
    x, y = (i % cols) * W, (i // cols) * (2 * H + 14)
    for k, v in enumerate([before, after]): S.paste(fr(v, t), (x, y + 14 + k * H))
    d.text((x + 2, y + 1), f"{t:.1f}", fill="yellow")
S.save(f"proof/{name}.jpg"); print(name, len(ts))
