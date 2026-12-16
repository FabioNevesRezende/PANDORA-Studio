# PANDORA (versão gratuita) - Copyright (C) 2026 Suavi
# SPDX-License-Identifier: LicenseRef-PANDORA-Gratuito
"""Mini Painel de Shorts da gratuita (16/12/2026): os 3 motores fixos, os estilos que a pessoa importou (1.2.1) e o chat
com a IA dos Shorts da pessoa (pandora/nucleo/producao/mini_conversa.py). Só despacha os motores do registro
(producao/motores_mini.py) e os estilos da pasta de dados (producao/mini_estilos.py).

- GET  /api/mini-painel                          motores, estilos, a IA dos Shorts (e se está instalada) e as conversas
- GET  /api/mini-painel/conversa/<id>            as mensagens, o estado ("trabalhando", "esperando", "pronto") e o vídeo
- GET  /api/mini-painel/conversa/<id>/video      o vídeo pronto
- GET  /api/mini-painel/conversa/<id>/imagem?caminho=<rel>   uma imagem que a IA mostrou (só da pasta do motor ou estilo)
- GET  /api/mini-painel/estilo/<id>/miniatura    o quadro de teste aprovado do estilo
- POST /api/mini-painel/conversa                 {motor, ideia}  começa a conversa (motor fixo ou estilo pronto); devolve {id}
- POST /api/mini-painel/conversa/<id>/mensagem   {texto}  a resposta da pessoa
- POST /api/mini-painel/conversa/<id>/parar      para a IA no meio do turno
- POST /api/mini-painel/estilos/importar         corpo cru: o ZIP da skill (cabeçalho X-Nome); começa o quadro de teste
- POST /api/mini-painel/estilo/<id>/testar       refaz o quadro de teste
- POST /api/mini-painel/estilo/<id>/parar        para o quadro de teste no meio
- POST /api/mini-painel/estilo/<id>/tirar        apaga o estilo da pasta de dados
A escolha da IA dos Shorts grava em /api/config (chave ia_shorts).
"""
from __future__ import annotations

from urllib.parse import unquote

from ..producao import mini_conversa as mc
from ..producao import mini_estilos as me
from ..producao.motores_mini import MOTORES

ESTILO = {"testar": me.testar, "parar": me.parar, "tirar": me.tirar}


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
    return {"motores": [{"id": k, **v} for k, v in MOTORES.items()], "estilos": me.listar(), "ia": mc.ia_escolhida(),
            "ias": _ias(), "conversas": mc.listar()}


def receber_estilo(h, tam: int) -> None:
    """POST cru /api/mini-painel/estilos/importar (registrado em web.py, _ROTAS_POST_CRU)."""
    try:
        h._json(me.receber(h.rfile, tam, unquote(h.headers.get("X-Nome", ""))))
    except ValueError as e:
        h._erro(str(e))
    except Exception as e:  # noqa: BLE001  a rota crua não tem o try do POST comum (web.py)
        h._erro(f"{type(e).__name__}: {str(e)[:300]}", 500)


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
    if len(partes) == 5 and partes[:3] == ["api", "mini-painel", "estilo"] and partes[4] == "miniatura":
        h._arquivo(*me.miniatura(partes[3]))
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
    if len(partes) == 5 and partes[:3] == ["api", "mini-painel", "estilo"] and partes[4] in ESTILO:
        return ESTILO[partes[4]](partes[3])
    return None
