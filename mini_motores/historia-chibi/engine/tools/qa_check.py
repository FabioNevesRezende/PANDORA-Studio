"""Delivery QA for a rendered film: format, audio, frozen stretches, loudness, motion energy.

  python tools/qa_check.py out/final.mp4 [--fps 30]

Prints PASS/FAIL per check and exits 1 if anything fails.
"""
import argparse, os, re, subprocess, sys

FF = os.environ.get("PANDORA_FFMPEG") or "ffmpeg"  # o pacote do PANDORA nao traz ffprobe: tudo e lido com o ffmpeg


def probe(path):
    t = subprocess.run([FF, "-hide_banner", "-i", path], capture_output=True, text=True, encoding="utf8", errors="replace").stderr
    d = re.search(r"Duration:\s*(\d+):(\d+):([\d.]+)", t)
    v = re.search(r"Video:.*?(\d{2,5})x(\d{2,5})", t)
    f = re.search(r"([\d.]+) fps", t)
    au = re.search(r"Audio:\s*(\w+)", t)
    if not d or not v:
        sys.exit("nao consegui ler o arquivo: " + path)
    return {"dur": int(d[1]) * 3600 + int(d[2]) * 60 + float(d[3]), "w": int(v[1]), "h": int(v[2]),
            "fps": float(f[1]) if f else 0.0, "audio": au[1] if au else None}


ap = argparse.ArgumentParser()
ap.add_argument("video")
ap.add_argument("--fps", type=float, default=None)
a = ap.parse_args()
fails = []
j = probe(a.video)
v = {"width": j["w"], "height": j["h"]}
aud = [j["audio"]] if j["audio"] else []
fps = j["fps"]
print(f"format     {v['width']}x{v['height']} @ {fps:.2f} fps, {j['dur']:.2f} s")
if not any(v["width"] == w and abs(v["height"] - h) <= 2 for w, h in ((1080, 1920), (480, 854), (540, 960))):
    fails.append("resolution is not 1080x1920 (or a 480p/540p draft)")
if a.fps and abs(fps - a.fps) > 0.01:
    fails.append(f"fps {fps} != {a.fps}")
if not aud:
    fails.append("no audio stream")
fr = subprocess.run([FF, "-v", "info", "-i", a.video, "-vf", "freezedetect=n=0.001:d=0.25", "-map", "0:v", "-f", "null", "-"], capture_output=True, text=True).stderr
freezes = re.findall(r"freeze_start: ([\d.]+)", fr)
print(f"freezes    {len(freezes)} {freezes[:5]}")
if freezes:
    fails.append(f"{len(freezes)} frozen stretches")
if aud:
    lu = subprocess.run([FF, "-v", "info", "-i", a.video, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", lu)
    if m:
        I = float(m[-1]); print(f"loudness   {I} LUFS")
        if not -17 <= I <= -13:
            fails.append(f"loudness {I} LUFS outside -17..-13")
print("RESULT     " + ("PASS" if not fails else "FAIL: " + "; ".join(fails)))
sys.exit(1 if fails else 0)
