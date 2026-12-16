# PANDORA (versão gratuita) - Copyright (C) 2026 Suavi
# SPDX-License-Identifier: LicenseRef-PANDORA-Gratuito
"""Modo PC fraco (11/12/2026): um PC sem placa de vídeo compatível grava vídeo, bem mais devagar.

O instalador liga o modo (config `modo_pc_fraco`) quando a placa fica fora do mínimo ("Liga sozinho, com aviso"). Aí:
- o cálculo das cenas, do volume e da mixagem (gpu/render_gpu.py, audio_gpu.py) vai ao processador, sempre preso a
  físicos - 1 núcleos (piso 2) e o dobro em threads (util.limitar_recursos chama `preparar`; os trabalhadores recebem PANDORA_DISPOSITIVO=cpu);
- o vídeo é gravado no chip de vídeo do PC quando existe (AMF, NVENC, QuickSync ou o do Windows) e, sem nenhum, no
  processador limitado ("Processador como último");
- os tempos da legenda vêm do Gemini ou do Groq (chaves grátis), depois do Whisper pequeno no processador e, por
  último, das pausas da narração (voz/tempos.py);
- o que só existe na placa (voz local, juiz de imagens, cortes, Mímico e os outros de SO_NA_PLACA) falha na hora,
  com aviso (`barrar`, que util.rodar_gpu chama antes de tudo, e requisitos.exigir_placa_ok).
"""
from __future__ import annotations

import functools
import os
import subprocess


def _fisicos() -> int:
    """Núcleos físicos estimados do PC (no Windows sem psutil: lógicos // 2, piso 2)."""
    return max(2, (os.cpu_count() or 4) // 2)


def limites() -> tuple[int, int]:
    """(núcleos, threads) no modo PC fraco: físicos - 1 (piso 2) e threads = núcleos * 2."""
    n = max(2, _fisicos() - 1)
    return n, n * 2


NUCLEOS, THREADS = limites()
WHISPER = "openai/whisper-small"  # o mesmo do perfil da placa pequena; no processador ainda cabe no limite
# o chip de vídeo do PC, na ordem; os ajustes da AMD e da NVIDIA são os da placa (util.PLACAS)
GRAVADORES = [
    {"nome": "chip de vídeo AMD (AMF)", "h264": "h264_amf", "hevc": "hevc_amf", "placa": "amd"},
    {"nome": "chip de vídeo NVIDIA (NVENC)", "h264": "h264_nvenc", "hevc": "hevc_nvenc", "placa": "nvidia"},
    {"nome": "chip de vídeo Intel (QuickSync)", "h264": "h264_qsv", "hevc": "hevc_qsv", "args": ["-preset", "medium"],
     "perfil": ["-profile:v", "high"]},
    # sem perfil, o do Windows grava em Baseline; 100 = High (o nome "high" ele recusa); pc_vbr = o vbr_peak do AMF
    {"nome": "chip de vídeo do Windows", "h264": "h264_mf", "hevc": "hevc_mf", "args": ["-hw_encoding", "1", "-rate_control", "pc_vbr"],
     "perfil": ["-profile:v", "100"]},
]
PROCESSADOR = {"nome": f"processador ({NUCLEOS} núcleos)", "h264": "libx264", "hevc": "libx265",
               "args": ["-preset", "veryfast", "-threads", str(THREADS)]}
# gpu/ que usam a placa direto (CUDA fixo ou a memória da placa): no PyTorch do processador dariam erro técnico
SO_NA_PLACA = frozenset({"cortes_gpu.py", "estilos_gpu.py", "juiz_gpu.py", "mapa_obra_gpu.py", "mimico_gpu.py", "nitidez_gpu.py",
                         "pandorinha_gpu.py", "personagem_gpu.py", "qc_gpu.py", "revisor_gpu.py", "shorts_recorte_gpu.py"})


def ligado() -> bool:
    """Placa fora do mínimo e o modo ligado pelo instalador (ou à mão no config.json)."""
    from .config import cfg
    from .requisitos import placa_ok
    return not placa_ok() and cfg().get("modo_pc_fraco") is True


def teto_cpu_pct(atual: int) -> int:
    """No modo PC fraco, sobe o padrão 80% para 90% (prioridade baixa evita travar o PC e tira o freio do Job Object)."""
    return 90 if ligado() and atual == 80 else atual


def preparar(nucleos: int) -> int:
    """Chamado por util.limitar_recursos ao abrir o PANDORA: no modo, usa físicos - 1 núcleos (piso 2) e 2× threads
    (vale a escolha da tela, se ela pedir menos). Fora do modo, nada muda."""
    if not ligado():
        return nucleos
    n, t = limites()
    usar = min(nucleos, n) if nucleos > 0 else n
    t_usar = min(t, usar * 2)
    os.environ.update(PANDORA_DISPOSITIVO="cpu", PANDORA_THREADS=str(t_usar), OMP_NUM_THREADS=str(t_usar),
                      MKL_NUM_THREADS=str(t_usar))
    from .util import log
    log(f"  modo PC fraco: {usar} núcleo(s), {t_usar} threads (físicos estimados: {_fisicos()})")
    return usar


def barrar(script: str) -> None:
    """util.rodar_gpu chama antes de tudo: fora da placa, o que só roda nela falha na hora com a frase clara
    (PC_FRACO_SO_NA_PLACA), sem as tentativas de novo e sem o erro técnico do PyTorch do processador."""
    if script in SO_NA_PLACA:
        from .requisitos import exigir_placa_ok
        exigir_placa_ok(so_placa=True)


def grava(args: list[str], ffmpeg: str | None = None) -> bool:
    """O chip grava de verdade? O FFmpeg lista os gravadores que conhece, não os que o PC tem: 3 quadros de teste,
    no tamanho do vídeo (um chip que aceita quadro pequeno e recusa 1080p só falharia no meio da montagem). `args`:
    os do gravador, com o -c:v; `ffmpeg`: outro FFmpeg (o instalador do Linux prova o do pacote e o do sistema)."""
    from .util import ffmpeg_exe
    try:
        r = subprocess.run([ffmpeg or ffmpeg_exe(), "-hide_banner", "-loglevel", "error", "-f", "lavfi", "-i", "color=c=black:s=1920x1080:r=30",
                            "-frames:v", "3", "-pix_fmt", "nv12", *args, "-f", "null", "-"],
                           capture_output=True, timeout=60, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except (OSError, subprocess.TimeoutExpired):
        return False
    return r.returncode == 0


@functools.lru_cache(maxsize=None)
def _grava(cod: str, args: tuple) -> bool:
    return grava(["-c:v", cod, *args])


def _args(g: dict, codec: str = "h264") -> list[str]:
    from .util import placas_de
    if g.get("placa"):
        return list(placas_de()[g["placa"]]["args"])  # AMF/NVENC no Windows; VAAPI/AV1 e NVENC no Linux (porte)
    if g is PROCESSADOR:
        return ["-preset", "veryfast", "-threads", str(limites()[1])]
    return [*g.get("args", []), *(g.get("perfil", []) if codec == "h264" else [])]  # o perfil High é só do H.264


def gravador(codec: str = "h264") -> dict:
    """O primeiro chip de vídeo do PC que grava este formato; sem nenhum, o processador limitado."""
    return next((g for g in GRAVADORES if _grava(g[codec], tuple(_args(g, codec)))), PROCESSADOR)


def codificador(codec: str = "h264") -> list[str]:
    """Argumentos de FFmpeg do gravador (sem taxa: quem chama põe -b:v/-maxrate), como util.codificador."""
    g = gravador(codec)
    return ["-c:v", g[codec], *_args(g, codec)]
