# PANDORA (versão gratuita) - Copyright (C) 2026 Suavi
# SPDX-License-Identifier: LicenseRef-PANDORA-Gratuito
"""Ajuste do codificador de vídeo no Linux (passo 8 do instalador): grava no config.json o que de
VERDADE funciona nesta máquina — nunca o que a teoria promete.

Testa o codificador que util.codificador() devolve com 3 quadros de verdade, com o FFmpeg que o PANDORA
vai usar (o de dentro do pacote). Não abre? Tenta o FFmpeg do sistema (Mesa/VAAPI costuma estar nele e
não no binário empacotado) e grava "ffmpeg_exe" no config.json. Nenhum dos dois? Grava
"codificador_linux": "cpu" (o vídeo sai codificado no processador, com o aviso honesto no relatório;
o cálculo de cena, voz e juiz continuam na placa). No Windows este módulo não é chamado.

Uso: <python do ambiente principal> instalador/linux_ajustar.py
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from pandora.nucleo import util  # noqa: E402


def testar(ffmpeg: str, args: list[str]) -> bool:
    """3 quadros de teste (a mesma prova de pc_fraco._grava), com os argumentos exatos do codificador."""
    try:
        r = subprocess.run([ffmpeg, "-hide_banner", "-loglevel", "error", "-f", "lavfi",
                            "-i", "color=c=black:s=640x360:r=30", "-frames:v", "3", "-pix_fmt", "nv12",
                            *args, "-f", "null", "-"], capture_output=True, timeout=60)
        return r.returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def gravar_config(campo: str, valor) -> None:
    arq = util.RAIZ / "config.json"
    try:
        c = json.loads(arq.read_text(encoding="utf-8-sig")) if arq.exists() else {}
    except (OSError, ValueError):
        c = {}
    if valor is None:
        c.pop(campo, None)
    else:
        c[campo] = valor
    arq.write_text(json.dumps(c, ensure_ascii=False, indent=2), encoding="utf-8")


def main() -> int:
    placa = util.placa()
    if sys.platform == "win32":
        print("  (só roda no Linux; nada a fazer no Windows)")
        return 0
    if not placa:
        print("  (sem placa: o vídeo sai no processador, modo PC fraco; nada a testar)")
        gravar_config("codificador_linux", "cpu")
        return 0
    pl = util.PLACAS_LINUX[placa]  # sempre o caminho de HARDWARE: rodar de novo depois de atualizar o driver retesta
    args = [*pl["pre"], "-c:v", pl["h264"], *pl["args"]]
    import imageio_ffmpeg
    do_pacote = str(Path(imageio_ffmpeg.get_ffmpeg_exe()))
    if testar(do_pacote, args):  # o do pacote primeiro: autocontido, não depende do sistema
        print(f"  ✓ o FFmpeg do pacote grava na placa ({pl['h264']})")
        gravar_config("codificador_linux", "vaapi" if "-vaapi_device" in args else "hardware")
        gravar_config("ffmpeg_exe", None)  # sem override de outra rodada: o do pacote ganha
        return 0
    do_sistema = "/usr/bin/ffmpeg"
    if Path(do_sistema).is_file() and testar(do_sistema, args):
        print(f"  ✓ o FFmpeg do sistema grava na placa ({pl['h264']}); gravado no config.json")
        gravar_config("ffmpeg_exe", do_sistema)
        gravar_config("codificador_linux", "vaapi" if "-vaapi_device" in args else "hardware")
        return 0
    gravar_config("codificador_linux", "cpu")
    print("  ⚠ nem o FFmpeg do pacote nem o do sistema gravaram nesta placa: o vídeo sai codificado no PROCESSADOR "
          "(o cálculo de cena, voz e juiz continuam na placa). A licença do codificador de hardware é uma pendência "
          "do porte; rode o instalador de novo depois de atualizar o driver.")
    return 3  # como a sonda: código que o instalador entende, sem parar a instalação


if __name__ == "__main__":
    sys.exit(main())
