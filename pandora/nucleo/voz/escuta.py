# PANDORA (versão gratuita) - Copyright (C) 2026 Suavi
# SPDX-License-Identifier: LicenseRef-PANDORA-Gratuito
"""Transcrição que não ouviu fala nenhuma (relato de 17/12/2026, GTX 1660 SUPER, PANDORA Gratuito 1.3.3).

A placa fazia a conta errada e o Whisper devolvia "!!!!!!!!"; o motor de voz guardava "-." como o texto da voz e a
geração travava. Só a biblioteca padrão: o motor de voz (omnivoice_motor, outro Python) importa este arquivo também.
"""

LETRAS_POR_SEGUNDO_MIN = 1.0  # fala de verdade passa de 10 letras por segundo; o lixo da placa tem 0


def escuta_ruim(texto: str | None, segundos: float = 0.0) -> bool:
    """Nenhuma letra ou algarismo (só pontuação), ou bem menos de 1 por segundo de áudio. Sem a duração, só a primeira."""
    letras = sum(c.isalnum() for c in texto or "")
    return letras == 0 or letras < segundos * LETRAS_POR_SEGUNDO_MIN


def texto_ouvido(palavras: list[dict]) -> str:
    """As palavras do Whisper (com os tempos) viram o texto corrido."""
    return " ".join(p["t"] for p in palavras).strip()
