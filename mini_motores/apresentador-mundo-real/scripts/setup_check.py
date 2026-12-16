#!/usr/bin/env python3
"""Check (and optionally install) what this engine needs, always inside this folder. Prints a JSON report.
python scripts/setup_check.py            # report only
python scripts/setup_check.py --install  # npm-install the render engine (about 300 MB) and opencv (about 50 MB, into .pylibs)
Run it with PANDORA_PYTHON. Nothing is installed globally and nothing is written outside this folder.
"""
import json, os, platform, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIBS = os.path.join(ROOT, ".pylibs")
sys.path.insert(0, LIBS)
env = dict(os.environ, PYTHONPATH=LIBS + os.pathsep + os.environ.get("PYTHONPATH", ""))


def run(cmd, **k):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=k.pop("timeout", 1800), env=env, **k)
    except Exception:
        return None


def ver(cmd):
    r = run(cmd, timeout=60)
    if r and r.returncode == 0:
        out = (r.stdout or r.stderr).strip()
        return out.splitlines()[0] if out else "ok"
    return None


def has_mod(m):
    r = run([sys.executable, "-c", f"import {m}"], timeout=120)
    return bool(r and r.returncode == 0)


install = "--install" in sys.argv
rep = {"os": platform.platform(), "python": sys.version.split()[0], "pandora_python": os.environ.get("PANDORA_PYTHON"),
       "pandora_codificador": os.environ.get("PANDORA_CODIFICADOR"), "pandora_saida": os.environ.get("PANDORA_SAIDA")}
rep["node"] = ver(["node", "-v"])
rep["ffmpeg"] = ver(["ffmpeg", "-version"])
rep["ffprobe"] = ver(["ffprobe", "-version"])
missing = [pkg for mod, pkg in {"numpy": "numpy", "PIL": "pillow"}.items() if not has_mod(mod)]
rep["python_missing"] = missing  # numpy and Pillow come with PANDORA; if they are missing, stop and tell the person

rep["opencv"] = has_mod("cv2")
if install and not rep["opencv"]:
    # --no-deps: numpy already comes with PANDORA; --target keeps the package inside this folder; --no-cache-dir keeps pip's cache off C:
    r = run([sys.executable, "-m", "pip", "install", "--quiet", "--no-deps", "--no-cache-dir", "--target", LIBS, "opencv-python-headless"])
    rep["pip_install"] = "ok" if r and r.returncode == 0 else (r.stderr[-400:] if r else "failed")
    rep["opencv"] = has_mod("cv2")

nm = os.path.join(ROOT, "template", "node_modules")
rep["template_deps"] = os.path.isdir(os.path.join(nm, "remotion"))
if install and not rep["template_deps"] and rep["node"]:
    r = run(["npm", "install", "--no-audit", "--no-fund"], cwd=os.path.join(ROOT, "template"), shell=(os.name == "nt"))
    rep["npm_install"] = "ok" if r and r.returncode == 0 else (r.stderr[-400:] if r else "failed")
    rep["template_deps"] = os.path.isdir(os.path.join(nm, "remotion"))

fnm = os.path.join(ROOT, "flow-tools", "node_modules", "playwright-core")
rep["flow_tools_deps"] = os.path.isdir(fnm)
if install and not rep["flow_tools_deps"] and rep["node"]:
    run(["npm", "install", "--no-audit", "--no-fund"], cwd=os.path.join(ROOT, "flow-tools"), shell=(os.name == "nt"))
    rep["flow_tools_deps"] = os.path.isdir(fnm)
rep["flow_projects_listed"] = os.path.isfile(os.path.join(ROOT, "flow-tools", "projects.txt"))
rep["ready"] = all([rep["node"], rep["ffmpeg"], rep["ffprobe"], not missing, rep["opencv"], rep["template_deps"], rep["pandora_codificador"]])
hints = []
if not rep["ffmpeg"] or not rep["ffprobe"]:
    hints.append("ffmpeg/ffprobe not on PATH: they should come from PANDORA. Tell the person; do not install another copy.")
if not rep["node"]:
    hints.append("node not on PATH: it should come from PANDORA. Tell the person.")
if not rep["pandora_codificador"]:
    hints.append("PANDORA_CODIFICADOR is not set: render.mjs will refuse to encode. Never fall back to a software encoder.")
if (not rep["opencv"] or not rep["template_deps"]) and not install:
    hints.append("Run: python scripts/setup_check.py --install  (say the sizes to the person first: engine about 300 MB, opencv about 50 MB)")
rep["hints"] = hints
print(json.dumps(rep, indent=2))
