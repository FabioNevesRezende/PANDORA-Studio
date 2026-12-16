# PANDORA (versão gratuita) - Copyright (C) 2026 Suavi
# SPDX-License-Identifier: LicenseRef-PANDORA-Gratuito
"""Leitura de vídeo pelo FFmpeg para o render: o tamanho do vídeo e o cano de quadros com o erro do decodificador guardado
(antes ia para o nulo e a falha da placa na decodificação sumia calada). Não decide nada pelo texto do erro: só o passa adiante."""
from __future__ import annotations

import json
import os
import re
import subprocess
import tempfile

# leitura do vídeo pela placa: d3d11va no Windows; fora dele, nada ainda (o VAAPI do Linux só entra depois de validado
# na distribuição; sem acelerar, o FFmpeg lê no processador: os vídeos da cena são curtos)
HWACCEL = ["-hwaccel", "d3d11va"] if os.name == "nt" else []


def tamanho_video(ffmpeg: str, caminho: str) -> tuple[int, int] | None:
    """Largura e altura do vídeo, arredondadas para par (o NV12 pede); None se o FFmpeg não achou a imagem."""
    info = subprocess.run([ffmpeg, "-hide_banner", "-i", caminho], capture_output=True).stderr.decode("utf-8", "replace")
    m = re.search(r"Video: .*?(\d{3,5})x(\d{3,5})", info)
    return (int(m.group(1)) // 2 * 2, int(m.group(2)) // 2 * 2) if m else None


def abrir(args: list):
    """O FFmpeg lendo quadros pelo cano; o erro dele vai para um arquivo (um cano lido só no fim travaria o FFmpeg se um
    arquivo ruim escrevesse mais de 64 KB de erro). Devolve (processo, arquivo do erro) para `avisar`."""
    erros = tempfile.TemporaryFile()
    return subprocess.Popen(args, stdout=subprocess.PIPE, stderr=erros), erros


def avisar(erros, caminho: str) -> str:
    """Depois do fim da leitura: se o FFmpeg escreveu algum erro, uma linha para o programa que chamou (vira aviso do
    projeto) e o texto de volta. Leitura curta sem mensagem (vídeo menor que o trecho) não é erro."""
    erros.seek(0)
    texto = erros.read().decode("utf-8", "replace").strip()[-200:]
    erros.close()
    if texto:
        print(json.dumps({"aviso_decodificador": {"arquivo": os.path.basename(caminho), "erro": texto}}, ensure_ascii=False), flush=True)
    return texto
