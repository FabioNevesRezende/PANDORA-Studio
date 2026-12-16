#!/usr/bin/env python3
"""Automatic QA of the finished MP4. Exit 1 if a hard check fails.
python scripts/qa_video.py out/final_1080.mp4 --audio projects/<id>/audio/voice.wav
Checks: duration vs narration (+-0.15 s), 1080x1920 / fps, has audio, black frames, frozen frames, loudness (-18 to -13 LUFS), true peak.
"""
import argparse, json, re, subprocess, sys


def sh(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf8", errors="replace")


ap = argparse.ArgumentParser()
ap.add_argument("video")
ap.add_argument("--audio")
a = ap.parse_args()
p = json.loads(sh(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", a.video]).stdout)
v = next(s for s in p["streams"] if s["codec_type"] == "video")
au = next((s for s in p["streams"] if s["codec_type"] == "audio"), None)
dur = float(p["format"]["duration"])
num, den = v["r_frame_rate"].split("/")
fps = float(num) / float(den)
res = []


def chk(name, ok, detail, hard=True):
    res.append((name, ok, detail, hard))


chk("resolution", (v["width"], v["height"]) == (1080, 1920), f"{v['width']}x{v['height']}")
chk("fps", abs(fps - 60) < 0.1 or abs(fps - 30) < 0.1, f"{fps:.2f}")
chk("has audio", au is not None, au["codec_name"] if au else "none")
if a.audio:
    ad = float(sh(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.audio]).stdout.strip())
    chk("duration matches narration", abs(dur - ad) < 0.15, f"video {dur:.2f}s vs audio {ad:.2f}s")
bl = sh(["ffmpeg", "-i", a.video, "-vf", "blackdetect=d=0.12:pix_th=0.06", "-an", "-f", "null", "-"]).stderr
blacks = re.findall(r"black_start:([\d.]+).*?black_end:([\d.]+)", bl)
blacks = [(float(s), float(e)) for s, e in blacks if float(s) > 0.2 and float(e) < dur - 0.2]
chk("no black frames (outside first/last 0.2 s)", not blacks, f"{blacks[:5]}")
fz = sh(["ffmpeg", "-i", a.video, "-vf", "freezedetect=n=-60dB:d=2.5", "-an", "-f", "null", "-"]).stderr
frozen = re.findall(r"freeze_start: ([\d.]+)", fz)
chk("no frozen picture > 2.5 s", not frozen, f"at {frozen[:6]}", hard=False)
ln = sh(["ffmpeg", "-i", a.video, "-af", "ebur128=peak=true", "-vn", "-f", "null", "-"]).stderr
lufs = re.findall(r"I:\s+(-?[\d.]+) LUFS", ln)
tp = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", ln)
if lufs:
    chk("loudness", -18 <= float(lufs[-1]) <= -13, f"{lufs[-1]} LUFS")
if tp:
    chk("true peak", float(tp[-1]) <= -0.9, f"{tp[-1]} dBFS")
bad = 0
for n, ok, d, hard in res:
    print(("PASS " if ok else ("FAIL " if hard else "WARN ")) + f"{n}: {d}")
    bad += (not ok) and hard
sys.exit(1 if bad else 0)
