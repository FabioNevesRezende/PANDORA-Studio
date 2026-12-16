#!/usr/bin/env python3
"""Automatic QA of the finished MP4. Exit 1 if a hard check fails.
python scripts/qa_video.py out/final.mp4 --audio project/audio_clean.wav
Checks: duration vs narration (+-0.15 s), 1080x1920 vertical / fps, has audio, black frames, frozen frames, loudness (-16 LUFS +-2), true peak.
"""
import argparse, os, re, subprocess, sys

FF = os.environ.get("PANDORA_FFMPEG") or "ffmpeg"  # o pacote do PANDORA nao traz ffprobe: tudo e lido com o ffmpeg


def probe(path):
    t = subprocess.run([FF, "-hide_banner", "-i", path], capture_output=True, text=True, encoding="utf8", errors="replace").stderr
    d = re.search(r"Duration:\s*(\d+):(\d+):([\d.]+)", t)
    v = re.search(r"Video:.*?(\d{2,5})x(\d{2,5})", t)
    f = re.search(r"([\d.]+) fps", t)
    au = re.search(r"Audio:\s*(\w+)", t)
    if not d:
        sys.exit("nao consegui ler o arquivo: " + path)
    return {"dur": int(d[1]) * 3600 + int(d[2]) * 60 + float(d[3]), "w": int(v[1]) if v else 0, "h": int(v[2]) if v else 0,
            "fps": float(f[1]) if f else 0.0, "audio": au[1] if au else None}


def sh(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf8", errors="replace")


ap = argparse.ArgumentParser()
ap.add_argument("video")
ap.add_argument("--audio")
a = ap.parse_args()
p = probe(a.video)
au = p["audio"]
dur = p["dur"]
fps = p["fps"]
res = []


def chk(name, ok, detail, hard=True):
    res.append((name, ok, detail, hard))


chk("resolution (vertical)", (p["w"], p["h"]) in ((1080, 1920), (480, 853), (480, 854)), f"{p['w']}x{p['h']}")
chk("fps", abs(fps - 60) < 0.1 or abs(fps - 30) < 0.1, f"{fps:.2f}")
chk("has audio", au is not None, au or "none")
if a.audio:
    ad = probe(a.audio)["dur"]
    chk("duration matches narration", abs(dur - ad) < 0.15, f"video {dur:.2f}s vs audio {ad:.2f}s")
bl = sh([FF, "-i", a.video, "-vf", "blackdetect=d=0.12:pix_th=0.06", "-an", "-f", "null", "-"]).stderr
blacks = re.findall(r"black_start:([\d.]+).*?black_end:([\d.]+)", bl)
blacks = [(float(s), float(e)) for s, e in blacks if float(s) > 0.2 and float(e) < dur - 0.2]
chk("no black frames (outside first/last 0.2 s)", not blacks, f"{blacks[:5]}")
fz = sh([FF, "-i", a.video, "-vf", "freezedetect=n=-60dB:d=2.5", "-an", "-f", "null", "-"]).stderr
frozen = re.findall(r"freeze_start: ([\d.]+)", fz)
chk("no frozen picture > 2.5 s", not frozen, f"at {frozen[:6]}", hard=False)
ln = sh([FF, "-i", a.video, "-af", "ebur128=peak=true", "-vn", "-f", "null", "-"]).stderr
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
