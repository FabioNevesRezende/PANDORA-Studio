# PANDORA (versão gratuita) - Copyright (C) 2026 Suavi
# SPDX-License-Identifier: LicenseRef-PANDORA-Gratuito
"""Os ajustes do instalador do Linux que gravam no config.json, com um gravador só: ele muda só os campos pedidos e
nunca recomeça o arquivo do zero (isso apagaria as chaves e as escolhas da pessoa). No Windows não é chamado.

Sem argumento (passo 8): grava no config.json o codificador de vídeo que de VERDADE funciona nesta máquina, nunca o que
a teoria promete. Prova o caminho de hardware da placa (sistema.codificador_linux) com a mesma prova do modo PC fraco
(pc_fraco.grava: 3 quadros em 1080p) no FFmpeg que o PANDORA vai usar (o de dentro do pacote). Não grava? Tenta o FFmpeg
do sistema (Mesa/VAAPI costuma estar nele e não no binário empacotado) e grava "ffmpeg_exe". Nenhum dos dois? Grava
"codificador_linux": "cpu" (o vídeo sai codificado no processador, com o aviso honesto no relatório; o cálculo de cena,
voz e juiz continuam na placa).

"configurar" (passo 7, e de novo no 8 se o PyTorch não rodar na placa): a placa, se ela é compatível e o modo PC fraco,
pelas variáveis PLACA_JSON, COMPAT_JSON ("1" ou "0") e AVISO_JSON que o instalar_linux.sh passa.

Uso: <python do ambiente principal> instalador_linux/linux_ajustar.py [configurar]
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from pandora.nucleo import pc_fraco, sistema, util  # noqa: E402


def ler_config() -> dict:
    arq = util.RAIZ / "config.json"
    try:
        return json.loads(arq.read_text(encoding="utf-8-sig")) if arq.exists() else {}
    except ValueError as e:
        raise SystemExit(f"o config.json não abre ({e}): conserte o arquivo (ou tire-o da pasta) e rode o instalador de novo") from e


def gravar_config(**campos) -> None:
    """Muda só os campos dados; None tira o campo (o padrão do PANDORA volta a valer)."""
    c = ler_config()
    for campo, valor in campos.items():
        if valor is None:
            c.pop(campo, None)
        else:
            c[campo] = valor
    (util.RAIZ / "config.json").write_text(json.dumps(c, ensure_ascii=False, indent=2), encoding="utf-8")


def configurar() -> None:
    compat = os.environ["COMPAT_JSON"] == "1"
    campos = {"beta": True, "placa": os.environ["PLACA_JSON"], "placa_compativel": compat,
              "placa_aviso": os.environ["AVISO_JSON"], "modo_pc_fraco": not compat, "juiz_gpu": compat}
    if not compat and ler_config().get("voz_motor", "vozlab") == "vozlab":
        campos["voz_motor"] = "gemini_tts"  # a voz local só roda na placa
    gravar_config(**campos)


def ajustar_codificador() -> int:
    placa = util.placa()
    if not placa:
        print("  (sem placa: o vídeo sai no processador, modo PC fraco; nada a testar)")
        gravar_config(codificador_linux="cpu")
        return 0
    # sempre o caminho de HARDWARE (sem_hardware=False): rodar de novo depois de atualizar o driver retesta
    args = sistema.codificador_linux(placa, "h264", None, False, pc_fraco.PROCESSADOR)
    modo = "vaapi" if "-vaapi_device" in args else "hardware"
    nome = sistema.PLACAS_LINUX[placa]["h264"]
    import imageio_ffmpeg
    if pc_fraco.grava(args, str(Path(imageio_ffmpeg.get_ffmpeg_exe()))):  # o do pacote primeiro: autocontido
        print(f"  ✓ o FFmpeg do pacote grava na placa ({nome})")
        gravar_config(codificador_linux=modo, ffmpeg_exe=None)  # sem override de outra rodada: o do pacote ganha
        return 0
    do_sistema = "/usr/bin/ffmpeg"
    if Path(do_sistema).is_file() and pc_fraco.grava(args, do_sistema):
        print(f"  ✓ o FFmpeg do sistema grava na placa ({nome}); gravado no config.json")
        gravar_config(ffmpeg_exe=do_sistema, codificador_linux=modo)
        return 0
    gravar_config(codificador_linux="cpu")
    print("  ⚠ nem o FFmpeg do pacote nem o do sistema gravaram nesta placa: o vídeo sai codificado no PROCESSADOR "
          "(o cálculo de cena, voz e juiz continuam na placa). Rode o instalador de novo depois de atualizar o driver "
          "da placa de vídeo.")
    return 3  # como a sonda: código que o instalador entende, sem parar a instalação


if __name__ == "__main__":
    sys.exit(configurar() if sys.argv[1:] == ["configurar"] else ajustar_codificador())
