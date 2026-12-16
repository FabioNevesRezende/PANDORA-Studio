#!/usr/bin/env python3
"""Confere o que falta instalar neste motor. So le; nao instala nada. Imprime um JSON.
  <PANDORA_PYTHON> scripts/setup_check.py
Os comandos de instalacao estao em PANDORA.md (secao "Este motor"): tudo instala dentro desta pasta.
"""
import json, os, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "libs_py"))


def ver(cmd):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        return (r.stdout or r.stderr).strip().splitlines()[0] if r.returncode == 0 else None
    except Exception:
        return None


def has_mod(m):
    try:
        __import__(m)
        return True
    except Exception:
        return False


ff = os.environ.get("PANDORA_FFMPEG") or "ffmpeg"
rep = {
    "node": ver(["node", "-v"]),
    "ffmpeg": ver([ff, "-version"]),
    "codificador": os.environ.get("PANDORA_CODIFICADOR"),
    "python_numpy_pillow": has_mod("numpy") and has_mod("PIL"),
    "python_scipy_opencv": has_mod("scipy") and has_mod("cv2"),
    "engine_npm": os.path.isdir(os.path.join(ROOT, "engine", "node_modules", "remotion")),
    "flow_tools_npm": os.path.isdir(os.path.join(ROOT, "flow-tools", "node_modules", "playwright-core")),
    "navegador_flow": os.environ.get("FLOW_BROWSER") or next((p for p in (
        r"C:\Program Files\Google\Chrome\Application\chrome.exe", r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", r"C:\Program Files\Microsoft\Edge\Application\msedge.exe") if os.path.exists(p)), None),
    "caminho_curto": len(ROOT) < 90,
}
faltam = []
if not rep["node"]: faltam.append("Node.js (PANDORA deveria fornecer)")
if not rep["ffmpeg"]: faltam.append("FFmpeg (PANDORA deveria fornecer)")
if not rep["codificador"]: faltam.append("PANDORA_CODIFICADOR nao definido: pare e avise a pessoa")
if not rep["python_numpy_pillow"]: faltam.append("numpy/Pillow no Python do PANDORA")
if not rep["python_scipy_opencv"]: faltam.append("scipy + opencv-python-headless (pip --target libs_py)")
if not rep["engine_npm"]: faltam.append("npm install em engine/")
if not rep["flow_tools_npm"]: faltam.append("npm install em flow-tools/")
if not rep["navegador_flow"]: faltam.append("Chrome ou Edge para o Flow (defina FLOW_BROWSER)")
if not rep["caminho_curto"]: faltam.append("caminho da pasta longo demais (Windows limita a 260 caracteres)")
rep["faltam"] = faltam
rep["pronto"] = not faltam
print(json.dumps(rep, indent=2, ensure_ascii=False))
