# Turn downloaded Flow images into engine assets.
#   python tools/ingest.py <folder> name1,name2,... [--start 1] [--out public/img]
# Files are taken in order (sorted file names) and saved as <name>.png:
# names starting with ch_ are characters on green -> keyed to transparent; anything else is a background plate
# (the generator's small corner watermark is painted out).
import argparse, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument("folder")
ap.add_argument("names")
ap.add_argument("--start", type=int, default=1)
ap.add_argument("--out", default=os.path.join(HERE, "..", "public", "img"))
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
files = sorted(f for f in os.listdir(a.folder) if f.lower().endswith((".png", ".jpg", ".jpeg", ".webp")))
names = [n.strip() for n in a.names.split(",") if n.strip()]
for i, n in enumerate(names):
    k = i + a.start - 1
    if k >= len(files):
        print("missing file for", n); continue
    src = os.path.join(a.folder, files[k])
    mode = "key" if n.startswith("ch_") else "plate"
    subprocess.run([sys.executable, os.path.join(HERE, "key_green.py"), mode, src, os.path.join(a.out, n + ".png")], check=True)
    print(mode, files[k], "->", n)
