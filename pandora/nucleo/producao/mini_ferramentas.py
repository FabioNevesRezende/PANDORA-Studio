# PANDORA (versão gratuita) - Copyright (C) 2026 Suavi
# SPDX-License-Identifier: LicenseRef-PANDORA-Gratuito
"""As duas ferramentas que os motores do Mini Painel chamam (prometidas no PANDORA.md de cada motor):

- pandora mini-voz --texto roteiro.txt --saida voz.wav: narra com a voz que a pessoa escolheu no PANDORA (a mesma etapa
  Voz dos vídeos longos, num projeto descartável), já normalizada.
- pandora mini-palavras --audio voz.wav [--texto roteiro.txt] --saida palavras.json: o tempo de cada palavra
  ([{"palavra", "inicio", "fim"}] em segundos), pelo reconhecimento do PANDORA (placa, ou nuvem/processador no modo PC fraco).
"""
from __future__ import annotations

import json
import shutil
import tempfile
from pathlib import Path

from ..util import duracao_midia, gravar_json, ler_json, run_ffmpeg


def voz(texto_arq: Path, saida: Path) -> dict:
    from ..projeto import Projeto
    from ..voz.narracao import etapa_voz
    texto = texto_arq.read_text(encoding="utf-8").strip()
    if not texto:
        raise SystemExit(f"{texto_arq} está vazio.")
    saida.parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix="_voz_pandora_", dir=saida.parent))
    try:
        gravar_json(tmp / "projeto.json", {"entrada": {"titulo": "Mini Painel", "idioma": "pt"}, "etapas": {}, "avisos": [], "custos": []})
        p = Projeto(tmp)
        gravar_json(p.caminho("roteiro.json"), {"texto": texto})
        etapa_voz(p)
        wav = tmp / "audio" / "narracao.wav"
        if saida.suffix.lower() == ".wav":
            shutil.copy2(wav, saida)
        else:
            run_ffmpeg(["-i", str(wav), str(saida)])
        info = ler_json(tmp / "audio" / "voz.json", {}) or {}
        return {"arquivo": str(saida), "duracao": info.get("duracao"), "voz": info.get("voz_nome") or info.get("provedor"),
                "avisos": [a.get("mensagem") for a in p.m.get("avisos") or []]}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def palavras(audio: Path, saida: Path, texto_arq: Path | None = None) -> dict:
    from ..voz.tempos import alinhar, crescentes, dentro_do_audio, reconhecer
    saida.parent.mkdir(parents=True, exist_ok=True)
    bruto = saida.with_name(saida.stem + "_reconhecido.json")
    try:
        lista = reconhecer(audio, bruto, "pt")
    finally:
        bruto.unlink(missing_ok=True)
    dur = duracao_midia(audio)
    if texto_arq:  # com o roteiro, cada palavra escrita ganha o tempo (a grafia do roteiro, não a do reconhecimento)
        lista = crescentes(dentro_do_audio(alinhar(texto_arq.read_text(encoding="utf-8"), lista, dur, "pt"), dur))
    out = [{"palavra": w["t"], "inicio": round(float(w["ini"]), 3), "fim": round(float(w["fim"]), 3)} for w in lista if w]
    gravar_json(saida, out)
    return {"arquivo": str(saida), "palavras": len(out), "duracao": dur}


def registrar(sub) -> None:
    v = sub.add_parser("mini-voz", help="Mini Painel: narra um texto com a voz escolhida no PANDORA")
    v.add_argument("--texto", required=True, type=Path)
    v.add_argument("--saida", required=True, type=Path)
    pl = sub.add_parser("mini-palavras", help="Mini Painel: o tempo de cada palavra de um áudio narrado")
    pl.add_argument("--audio", required=True, type=Path)
    pl.add_argument("--saida", required=True, type=Path)
    pl.add_argument("--texto", type=Path)


def rodar(a) -> int | None:
    if a.cmd == "mini-voz":
        print(json.dumps(voz(a.texto, a.saida), ensure_ascii=False))
        return 0
    if a.cmd == "mini-palavras":
        print(json.dumps(palavras(a.audio, a.saida, a.texto), ensure_ascii=False))
        return 0
    return None
