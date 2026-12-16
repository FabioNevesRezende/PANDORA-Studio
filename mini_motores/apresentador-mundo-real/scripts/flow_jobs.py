#!/usr/bin/env python3
"""Build Google Flow job files for flow-tools/multi.mjs (one job per project tab per round).
  python scripts/flow_jobs.py avatar avatar/AVATAR.md            -> flow-tools/jobs_avatar_r*.json (13 poses + turnaround)
  python scripts/flow_jobs.py storyboard projects/<slug>         -> projects/<slug>/flow/jobs_r*.json (from storyboard.json)
Each job: {"project": tab id, "frame": attached reference image or null, "msgFile", "n", "prefix", "outDir"}."""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G = "Isolated on a flat pure green #00FF00 background, 9:16."
FACE = ("ONLY the head is replaced by a flat 2D cartoon face drawing with NO white border: a big flat tan face in one flat colour, "
        "a very thick black outline, flat drawn hair, white eyes with tiny black pupils, {expr}, simple meme comic style")
POSES = {"talk_mic_1": "standing, holding a small black microphone at the mouth, free hand low", "talk_mic_2": "standing, microphone at the mouth, free hand gesturing",
         "cling_rail": "waist-up, leaning over and gripping a wooden railing with both hands, looking up at the camera", "film_phone": "standing side-on facing left, holding a smartphone up with both hands as if filming",
         "lurk_edge": "peeking in from the right edge, half of the body visible", "doorway": "standing in a doorway, microphone at the mouth", "stand_bg": "standing still, arms at the sides",
         "tiny_far": "standing on a small platform far from the camera, small in the frame", "point_up": "standing, pointing up with one arm", "point_side": "pointing to the left with one arm outstretched",
         "shrug": "shrugging with both palms up", "sit": "sitting on a wooden crate", "run": "running to the right, side view, mid-stride"}
def projects():
    p = os.path.join(ROOT, "flow-tools", "projects.txt")
    ids = [l.strip() for l in open(p) if l.strip()] if os.path.exists(p) else []
    if not ids: sys.exit("run node flow-tools/new_projects.mjs first (it writes flow-tools/projects.txt)")
    return ids
def write(jobs, outdir, stem):
    ids = projects(); os.makedirs(outdir, exist_ok=True); files = []
    for r in range(0, len(jobs), len(ids)):
        chunk = jobs[r:r + len(ids)]
        for k, j in enumerate(chunk): j["project"] = ids[k]
        f = os.path.join(outdir, f"{stem}_r{r // len(ids) + 1}.json"); json.dump(chunk, open(f, "w"), indent=1); files.append(f)
    print(len(jobs), "jobs ->", ", ".join(files))
def msg(imgs, attached):
    head = ("The attached image is a reference frame from a vertical 9:16 video. Use it for camera angle, framing, scale, style and lighting. " if attached else "") + \
           f"Generate exactly {len(imgs)} images now, without asking questions, no text, captions or logos in any image:\n"
    return head + "".join(f"{k + 1}. {d}\n" for k, d in enumerate(imgs))
mode, src = sys.argv[1], sys.argv[2]
if mode == "avatar":
    desc = open(src, encoding="utf8").read().strip(); out = os.path.join(ROOT, "avatar", "flow"); os.makedirs(out, exist_ok=True); jobs = []
    turn = [f"{desc}. Full body, {v} view. {G}" for v in ("front", "three-quarter", "side", "back")]
    groups = [("turnaround", turn)] + [(p, [f"{desc}. {d}. Full body unless stated. {G}"]) for p, d in POSES.items()]
    for name, imgs in groups:
        mf = os.path.join(out, f"msg_{name}.txt"); open(mf, "w", encoding="utf8").write(msg(imgs, False))
        jobs.append({"frame": None, "msgFile": mf, "n": len(imgs), "prefix": f"avatar_{name}", "outDir": os.path.join(out, "out")})
    write(jobs, os.path.join(ROOT, "flow-tools"), "jobs_avatar")
elif mode == "storyboard":
    sb = json.load(open(os.path.join(src, "storyboard.json"), encoding="utf8")); out = os.path.join(src, "flow"); os.makedirs(out, exist_ok=True)
    avatar = open(os.path.join(ROOT, "avatar", "AVATAR.md"), encoding="utf8").read().strip() if os.path.exists(os.path.join(ROOT, "avatar", "AVATAR.md")) else ""
    jobs = []
    for shot in sb["shots"]:
        imgs = [f"PLATE: Photorealistic cinematic still: {shot['plate']['prompt']}. No people."]
        for L in shot.get("layers", []):
            if L["role"] == "narrator": continue  # narrator poses come from the avatar set
            if L.get("prompt"):
                face = FACE.format(expr=L.get("face", "neutral expression")) if L.get("mascot", True) else ""
                imgs.append(f"A real photograph of {L['prompt']}; {face}. {G}" if face else f"{L['prompt']}. {G}")
        for i in range(0, len(imgs), 5):
            mf = os.path.join(out, f"msg_{shot['id']}_{i // 5}.txt"); part = imgs[i:i + 5]
            open(mf, "w", encoding="utf8").write(msg(part, bool(shot.get("attach"))))
            jobs.append({"frame": shot.get("attach"), "msgFile": mf, "n": len(part), "prefix": f"{shot['id']}_{i // 5}", "outDir": os.path.join(src, "assets", "flow")})
    write(jobs, out, "jobs")
else:
    sys.exit("mode must be avatar or storyboard")
