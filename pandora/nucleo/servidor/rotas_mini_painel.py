# PANDORA (versão gratuita) - Copyright (C) 2026 Suavi
# SPDX-License-Identifier: LicenseRef-PANDORA-Gratuito
"""Mini Painel de Shorts da gratuita (16/12/2026): os 3 motores fixos e o chat com a IA dos Shorts da pessoa
(pandora/nucleo/producao/mini_conversa.py). Só despacha os motores do registro (producao/motores_mini.py).

- GET  /api/mini-painel                          motores, a IA dos Shorts (e se está instalada) e as conversas
- GET  /api/mini-painel/conversa/<id>            as mensagens, o estado ("trabalhando", "esperando", "pronto") e o vídeo
- GET  /api/mini-painel/conversa/<id>/video      o vídeo pronto
- GET  /api/mini-painel/conversa/<id>/imagem?caminho=<rel>   uma imagem que a IA mostrou (só da cópia do motor)
- POST /api/mini-painel/conversa                 {motor, ideia}  começa a conversa; devolve {id}
- POST /api/mini-painel/conversa/<id>/mensagem   {texto}  a resposta da pessoa
- POST /api/mini-painel/conversa/<id>/parar      para a IA no meio do turno
A escolha da IA dos Shorts grava em /api/config (chave ia_shorts).
"""
from __future__ import annotations

from ..producao import mini_conversa as mc
from ..producao.motores_mini import MOTORES


def _ias() -> list[dict]:
    saida = []
    for ia, nome in mc.IAS.items():
        try:
            mc.programa(ia)
            saida.append({"id": ia, "nome": nome, "instalada": True, "motivo": ""})
        except mc.ErroConversa as e:
            saida.append({"id": ia, "nome": nome, "instalada": False, "motivo": str(e)})
    return saida


def painel() -> dict:
    return {"motores": [{"id": k, **v} for k, v in MOTORES.items()], "ia": mc.ia_escolhida(), "ias": _ias(),
            "conversas": mc.listar()}


def GET(partes, dados, h):
    if partes == ["api", "mini-painel"]:
        return painel()
    if len(partes) == 4 and partes[:3] == ["api", "mini-painel", "conversa"]:
        return mc.ler(partes[3])
    if len(partes) == 5 and partes[:3] == ["api", "mini-painel", "conversa"] and partes[4] == "video":
        arq = mc.video(partes[3])
        h._arquivo(arq.parent, arq.name)
        return True
    if len(partes) == 5 and partes[:3] == ["api", "mini-painel", "conversa"] and partes[4] == "imagem":
        h._arquivo(*mc.imagem(partes[3], dados.get("caminho")))
        return True
    return None


def POST(partes, dados, h):
    dados = dados if isinstance(dados, dict) else {}
    if partes == ["api", "mini-painel", "conversa"]:
        return mc.nova(str(dados.get("motor") or ""), str(dados.get("ideia") or ""))
    if len(partes) == 5 and partes[:3] == ["api", "mini-painel", "conversa"] and partes[4] == "mensagem":
        return mc.enviar(partes[3], str(dados.get("texto") or ""))
    if len(partes) == 5 and partes[:3] == ["api", "mini-painel", "conversa"] and partes[4] == "parar":
        return mc.parar(partes[3])
    return None
