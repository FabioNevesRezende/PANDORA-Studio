#!/usr/bin/env python3
"""Humanised silence clean-up + loudness normalisation, using the word timestamps.
python scripts/clean_audio.py narration.mp3 project/words.json --out project/audio_clean.wav --words-out project/words.clean.json
- pauses longer than --max-pause are shortened to --target-pause (sentence ends keep --sentence-pause), never cut to zero
- cuts happen only inside gaps between words, with 10 ms fades, so no word is clipped
- leading silence -> 0.20 s, trailing -> 0.70 s
- loudness: integrated -14 LUFS, true peak -1.5 dB (YouTube-friendly; voice stays first)
Writes the cleaned audio, remapped word times (words.clean.json) and cuts.json (what was removed).
"""
import argparse, json, subprocess, sys

ap = argparse.ArgumentParser()
ap.add_argument("audio")
ap.add_argument("words")
ap.add_argument("--out", default="audio_clean.wav")
ap.add_argument("--words-out", default="words.clean.json")
ap.add_argument("--max-pause", type=float, default=0.70)
ap.add_argument("--target-pause", type=float, default=0.38)
ap.add_argument("--sentence-pause", type=float, default=0.55)
ap.add_argument("--no-loudnorm", action="store_true")
a = ap.parse_args()
d = json.load(open(a.words, encoding="utf8"))
W, total = d["words"], d["duration"]
if not W:
    sys.exit("no words in transcript")

keep, cuts = [], []
seg_start = max(0.0, W[0]["s"] - 0.20)
for i in range(len(W) - 1):
    gap = W[i + 1]["s"] - W[i]["e"]
    end_sentence = W[i]["w"].rstrip('"\')').endswith((".", "!", "?", "…"))
    target = a.sentence_pause if end_sentence else a.target_pause
    if gap > max(a.max_pause, target + 0.15):
        cut_a, cut_b = W[i]["e"] + target / 2, W[i + 1]["s"] - target / 2
        if cut_b - cut_a > 0.05:
            keep.append((seg_start, cut_a))
            cuts.append({"from": round(cut_a, 3), "to": round(cut_b, 3), "removed": round(cut_b - cut_a, 3)})
            seg_start = cut_b
keep.append((seg_start, min(total, W[-1]["e"] + 0.70)))

# build ffmpeg filter graph
parts, labels = [], []
for k, (s, e) in enumerate(keep):
    parts.append(f"[0:a]atrim=start={s:.4f}:end={e:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.010,afade=t=out:st={max(0, e - s - 0.010):.4f}:d=0.010[a{k}]")
    labels.append(f"[a{k}]")
graph = ";".join(parts) + ";" + "".join(labels) + f"concat=n={len(keep)}:v=0:a=1[cat]"
last = "[cat]"
if not a.no_loudnorm:
    import re
    m = subprocess.run(["ffmpeg", "-hide_banner", "-i", a.audio, "-filter_complex", graph + ";[cat]loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json[o]", "-map", "[o]", "-f", "null", "-"], capture_output=True, text=True)
    j = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", m.stderr, re.S)
    if j:      # two-pass, linear: hits -14 LUFS accurately without pumping
        d2 = json.loads(j.group(0))
        ln = f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={d2['input_i']}:measured_TP={d2['input_tp']}:measured_LRA={d2['input_lra']}:measured_thresh={d2['input_thresh']}:offset={d2['target_offset']}:linear=true"
    else:
        ln = "loudnorm=I=-14:TP=-1.5:LRA=11"
    graph += f";[cat]{ln}[out]"
    last = "[out]"
r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", a.audio, "-filter_complex", graph, "-map", last, "-ar", "48000", a.out], capture_output=True, text=True)
if r.returncode != 0:
    sys.exit("ffmpeg failed: " + r.stderr[-600:])

# remap word times
offs, acc = [], 0.0
for s, e in keep:
    offs.append((s, e, acc))
    acc += e - s


def remap(t):
    for s, e, o in offs:
        if s - 1e-6 <= t <= e + 1e-6:
            return o + (t - s)
    return None


nw = []
for w in W:
    s, e = remap(w["s"]), remap(w["e"])
    if s is None or e is None:
        continue
    nw.append({"w": w["w"], "s": round(s, 3), "e": round(e, 3)})
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.out], capture_output=True, text=True).stdout.strip())
json.dump({"duration": round(dur, 3), "language": d.get("language"), "words": nw, "source_duration": total}, open(a.words_out, "w", encoding="utf8"), indent=1, ensure_ascii=False)
json.dump({"cuts": cuts, "removed_total": round(sum(c["removed"] for c in cuts), 2)}, open(a.out.rsplit(".", 1)[0] + ".cuts.json", "w"), indent=1)
print(f"{total:.1f}s -> {dur:.1f}s, {len(cuts)} pauses shortened ({sum(c['removed'] for c in cuts):.1f}s removed), {len(nw)}/{len(W)} words remapped")
