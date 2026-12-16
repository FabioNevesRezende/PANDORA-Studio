# PANDORA (versão gratuita) - Copyright (C) 2026 Suavi
# SPDX-License-Identifier: LicenseRef-PANDORA-Gratuito
"""Botão Testar das vozes na tela Conexões, fora da rota: um teste de verdade, que nunca narra nem gasta crédito."""
from __future__ import annotations


def testar_edge() -> dict:
    """Pacote instalado, serviço respondendo e a voz escolhida ainda na lista dele."""
    from ..config import cfg
    from . import edge_voz
    from .narracao import edge_liberada
    if motivo := edge_liberada():
        return {"ok": False, "msg": motivo.split(": ", 1)[-1]}
    try:
        vozes = edge_voz.vozes_do_servico()
    except ConnectionError as e:
        return {"ok": False, "msg": f"a voz da nuvem não respondeu ({e}): confira a internet e teste de novo"}
    voz = cfg()["edge_voz"]
    if not any(v.get("ShortName") == voz for v in vozes):
        return {"ok": False, "msg": f"a voz {voz} não está mais na lista do serviço: escolha outra em Ajustar"}
    return {"ok": True, "msg": f"serviço no ar · {len(vozes)} vozes · {voz}"}
