# PANDORA (versão gratuita) - Copyright (C) 2026 Suavi
# SPDX-License-Identifier: LicenseRef-PANDORA-Gratuito
"""Placas NVIDIA Turing sem tensor core (GTX 1630/1650/1660, MX450/MX550, Quadro e NVIDIA T400 a T2000).

Nelas a conta em meia precisão feita pelo cuDNN sai NaN. Relato de 17/12/2026 (GTX 1660 SUPER, 6 GB, PANDORA Gratuito
1.3.3): o Whisper ouvia "!!!!!!!!" e a voz clonada travava em 100%. Com o cuDNN desligado a mesma conta sai certa e o
resto continua na placa (medido por quem relatou: pico de 4,5 GB; em float32 o pico ia a 8,9 GB e não cabia em 6 GB).
Vale para todo trabalhador que importa o render_gpu, para o revisor da narração e para o motor de voz.
"""
import re

COM_TENSOR = re.compile(r"RTX|TITAN|TESLA|\bT4\b")  # as Turing com tensor core: RTX 20xx, Quadro RTX, TITAN RTX, Tesla T4


def turing_sem_tensor(torch) -> bool:
    """A placa 0 é Turing (capacidade 7.5) sem tensor core. Na AMD (ROCm) e sem placa: não."""
    try:
        if torch.version.hip or not torch.cuda.is_available():
            return False
        return torch.cuda.get_device_capability(0) == (7, 5) and not COM_TENSOR.search(torch.cuda.get_device_name(0).upper())
    except Exception:  # noqa: BLE001  driver que não responde: o erro aparece no 1º uso da placa, com a mensagem de lá
        return False


def proteger_meia_precisao(torch) -> bool:
    """Desliga o cuDNN nessas placas. True quando desligou. Vale até no modo PC fraco: o motor de voz e o revisor da
    narração continuam na placa nele (quem calcula no processador, o render_gpu, nem chama)."""
    if not turing_sem_tensor(torch):
        return False
    torch.backends.cudnn.enabled = False
    return True
