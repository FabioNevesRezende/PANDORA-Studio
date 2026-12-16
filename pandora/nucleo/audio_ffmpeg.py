# PANDORA (versão gratuita) - Copyright (C) 2026 Suavi
# SPDX-License-Identifier: LicenseRef-PANDORA-Gratuito
"""Normalização da narração pelo FFmpeg, só no modo PC fraco: volume, pico e pausas sem subir o PyTorch (a RAM é a que falta)."""
from __future__ import annotations

import re
import subprocess
import wave
from pathlib import Path

from . import pc_fraco
from .util import duracao_midia, ffmpeg_exe, gravar_json, log, rodar_gpu, run_ffmpeg

ALVO_LUFS = -14.0
TETO_PICO = 10 ** (-1.5 / 20)  # -1,5 dBFS, o mesmo teto do caminho da placa


def medir_lufs(wav: Path) -> float:
    """Volume integrado (BS.1770, a mesma norma do caminho da placa) pelo filtro ebur128, que não reamostra como o loudnorm."""
    r = subprocess.run([ffmpeg_exe(), "-hide_banner", "-nostats", "-i", str(wav), "-af", "ebur128=framelog=quiet", "-f", "null", "-"],
                       capture_output=True, text=True, errors="replace", creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    achou = re.findall(r"^\s+I:\s+(\S+)\s+LUFS", r.stderr, re.M)
    if r.returncode != 0 or not achou:
        raise RuntimeError(f"FFmpeg não mediu o volume de {Path(wav).name}: {r.stderr[-300:]}")
    return max(float(achou[-1]), -70.0)  # "-inf" (silêncio total) vira -70, como no caminho da placa


def filtro_normalizar(ganho_db: float, cortar: bool) -> str:
    f = f"volume={ganho_db:.3f}dB,alimiter=limit={TETO_PICO:.4f}:attack=5:release=60:level=0"
    if cortar:  # medido: o FFmpeg deixa stop_duration + stop_silence de cada pausa longa, então a pausa acima de 0,7 s fica com 0,7 s (a da placa, 0,35 s)
        f += ",silenceremove=stop_periods=-1:stop_duration=0.7:stop_threshold=-40dB:window=0.01:detection=rms"
    return f


def normalizar_ffmpeg(entrada: Path, saida: Path, cortar: bool, saida_json: Path) -> None:
    antes = medir_lufs(entrada)
    ganho = ALVO_LUFS - antes
    for _ in range(2):  # a 2ª volta compensa o que o limitador tirou, como a do caminho da placa
        run_ffmpeg(["-i", str(entrada), "-af", filtro_normalizar(ganho, cortar), "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", str(saida)])
        depois = medir_lufs(saida)
        if abs(depois - ALVO_LUFS) <= 0.5:
            break
        ganho += ALVO_LUFS - depois
    with wave.open(str(saida), "rb") as w:
        amostras, duracao = w.getnframes(), w.getnframes() / w.getframerate()
    gravar_json(saida_json, {"lufs_antes": round(antes, 2), "lufs_depois": round(depois, 2),
                             "silencio_removido_s": round(max(0.0, duracao_midia(entrada) - duracao), 2) if cortar else 0.0,
                             "amostras": amostras, "duracao": round(duracao, 3)})


def normalizar_narracao(bruto: Path, final: Path, cortar: bool, medidas: Path) -> None:
    """PC fraco: FFmpeg. Se ele falhar, ou fora do modo, o caminho de sempre (nunca perde a narração)."""
    if pc_fraco.ligado():
        log("  modo PC fraco: normalizando a narração pelo FFmpeg (sem subir o PyTorch)")
        try:
            return normalizar_ffmpeg(bruto, final, cortar, medidas)
        except (RuntimeError, OSError, ValueError, wave.Error) as erro:
            log(f"  aviso: o FFmpeg não normalizou a narração ({str(erro)[:200]}); usando o caminho de sempre (PyTorch no processador)")
    rodar_gpu("audio_gpu.py", "normalizar", bruto, final, "1" if cortar else "0", medidas)
