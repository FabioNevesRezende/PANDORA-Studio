# PANDORA (versão gratuita) - Copyright (C) 2026 Suavi
# SPDX-License-Identifier: LicenseRef-PANDORA-Gratuito
"""Guarda, só durante uma mídia, o resultado de cada busca em cada banco: a mesma busca em outra cena não gasta a cota
grátis de novo. Entrega sempre cópia, porque quem recebe preenche os candidatos (nota, qc, juiz) depois. Resposta vazia
não fica guardada: nos bancos ela também quer dizer "fora do ar", "no limite" ou "não é a vez deste banco"."""
from __future__ import annotations

import copy
import threading

_GUARDA: dict = {}
_TRAVAS: dict = {}
_TRAVA = threading.Lock()


def guardada(chave, fazer):
    """Resultado de fazer() para esta chave; só a primeira cena pergunta ao banco, as outras esperam e recebem cópia.
    Erro de fazer() sobe e não fica guardado."""
    with _TRAVA:
        trava = _TRAVAS.setdefault(chave, threading.Lock())
    with trava:
        if chave not in _GUARDA:
            achou = fazer()
            if not achou:
                return achou
            _GUARDA[chave] = copy.deepcopy(achou)
        return copy.deepcopy(_GUARDA[chave])


def limpar() -> None:
    with _TRAVA:
        _GUARDA.clear()
        _TRAVAS.clear()
