#!/usr/bin/env python3
"""Converte o que o PANDORA devolve (mini-palavras) para o formato que o motor le, e acerta o storyboard.json.

  <PANDORA_PYTHON> scripts/palavras_pandora.py projetos/<id>/palavras.json --voz projetos/<id>/voz.wav [--fps 30] [--mb 1]

Entrada : [{"palavra": "...", "inicio": 0.12, "fim": 0.40}, ...]   (segundos)
Saida   : engine/public/words.json  = [{"w": "...", "s": 0.12, "e": 0.40}, ...]
          engine/public/voice.wav   = copia da voz
          engine/public/storyboard.json -> meta.audio, meta.duration (voz + 0.7 s), meta.fps, meta.motionBlurSamples
So le e grava arquivos desta pasta. Nao baixa nada.
"""
import argparse, json, os, shutil, sys, wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUB = os.path.join(ROOT, "engine", "public")

ap = argparse.ArgumentParser()
ap.add_argument("palavras")
ap.add_argument("--voz", required=True, help="voz.wav gerado por mini-voz")
ap.add_argument("--fps", type=int, default=30, help="30 e o padrao (PC fraco); 60 so como opcao")
ap.add_argument("--mb", type=int, default=1, help="amostras de desfoque de movimento: 1 (padrao) ou 4 (mestre em PC forte)")
a = ap.parse_args()

src = json.load(open(a.palavras, encoding="utf8"))
if isinstance(src, dict):
    src = src.get("palavras") or src.get("words") or []
out, ant = [], 0.0
for i, w in enumerate(src):
    try:
        s, e, t = float(w["inicio"]), float(w["fim"]), str(w["palavra"]).strip()
    except (KeyError, TypeError, ValueError):
        sys.exit(f"palavra {i}: faltam campos palavra/inicio/fim")
    if not t:
        continue
    if s < ant - 1e-6 or e < s:
        sys.exit(f"palavra {i} ({t}): tempos fora de ordem ({s}-{e}, anterior terminou em {ant})")
    out.append({"w": t, "s": round(s, 3), "e": round(e, 3)})
    ant = e
if not out:
    sys.exit("nenhuma palavra no arquivo")

with wave.open(a.voz, "rb") as wf:
    voz_s = wf.getnframes() / float(wf.getframerate())
if out[-1]["e"] > voz_s + 0.5:
    sys.exit(f"a ultima palavra termina em {out[-1]['e']} s mas a voz tem {voz_s:.2f} s: arquivos de videos diferentes?")

os.makedirs(PUB, exist_ok=True)
json.dump(out, open(os.path.join(PUB, "words.json"), "w", encoding="utf8"), ensure_ascii=False)
shutil.copyfile(a.voz, os.path.join(PUB, "voice.wav"))
sbp = os.path.join(PUB, "storyboard.json")
sb = json.load(open(sbp, encoding="utf8"))
sb["meta"].update({"audio": "voice.wav", "muted": False, "fps": a.fps, "motionBlurSamples": a.mb, "duration": round(voz_s + 0.7, 3)})
json.dump(sb, open(sbp, "w", encoding="utf8"))

pausas = [(out[i]["w"], round(out[i + 1]["s"] - out[i]["e"], 2)) for i in range(len(out) - 1) if out[i + 1]["s"] - out[i]["e"] > 0.35]
palavras_min = len(out) / (voz_s / 60.0)
print(f"{len(out)} palavras, voz de {voz_s:.2f} s ({palavras_min:.0f} palavras por minuto), filme de {voz_s + 0.7:.2f} s a {a.fps} fps")
if pausas:
    print(f"{len(pausas)} pausas maiores que 0,35 s (o guia pede nenhuma); as 5 maiores:", sorted(pausas, key=lambda x: -x[1])[:5])
print("Agora escreva engine/public/emphasis.json (indice da palavra -> red | big | small | redbig) e o filme em engine/src/shots/film.tsx.")
