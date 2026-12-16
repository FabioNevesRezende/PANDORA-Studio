#!/usr/bin/env python3
"""Validate projects/<slug>/storyboard.json against the style rules before any asset is generated.
  python scripts/validate_storyboard.py projects/<slug>/storyboard.json"""
import json, sys
sb = json.load(open(sys.argv[1], encoding="utf8")); shots = sb.get("shots", []); err = []; warn = []
PRESETS = {"push", "punch_out", "seek_jerk", "impact_shake", "pan", "pull_back", "camera_pass", "measured"}
if not shots: err.append("no shots")
dur = max((s["t1"] for s in shots), default=0)
for i, s in enumerate(shots):
    for k in ("id", "t0", "t1", "words", "why", "plate", "camera"):
        if k not in s: err.append(f"{s.get('id', i)}: missing {k}")
    if i and abs(s["t0"] - shots[i - 1]["t1"]) > 0.02: err.append(f"{s['id']}: gap/overlap with previous shot")
    d = s["t1"] - s["t0"]
    if d > 6.5: err.append(f"{s['id']}: {d:.1f}s held shot (max 6.5 s, guia/ritmo-e-cortes.md R5b)")
    if d > 3 and not s.get("events"): warn.append(f"{s['id']}: over 3 s with no inner update")
    if s.get("camera", {}).get("preset") not in PRESETS: err.append(f"{s['id']}: camera preset must be one of {sorted(PRESETS)}")
    subj = [L for L in s.get("layers", []) if L.get("role") == "subject"]
    if len(subj) > 2: warn.append(f"{s['id']}: {len(subj)} subjects (one focal point per frame)")
    if isinstance(s.get("doodle"), list) and len(s["doodle"]) > 1: err.append(f"{s['id']}: more than one doodle")
    for L in s.get("layers", []):
        if L.get("walk") and "facing" not in L: err.append(f"{s['id']}: walker {L.get('name')} has no facing")
fmt = sb.get("format", "narrated"); per = dur / max(1, len(shots))
if fmt == "narrated" and not 1.8 <= per <= 3.4: warn.append(f"narrated shot budget: {per:.2f} s per shot (guia/ritmo-e-cortes.md: about 2.5)")
if fmt == "skit" and not 1.2 <= per <= 2.4: warn.append(f"skit shot budget: {per:.2f} s per shot (guia/ritmo-e-cortes.md: 1.5-2.0)")
for w in warn: print("WARN", w)
for e in err: print("FAIL", e)
print("OK" if not err else f"{len(err)} errors"); sys.exit(1 if err else 0)
