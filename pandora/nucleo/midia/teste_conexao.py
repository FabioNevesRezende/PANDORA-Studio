# PANDORA (versão gratuita) - Copyright (C) 2026 Suavi
# SPDX-License-Identifier: LicenseRef-PANDORA-Gratuito
"""Teste de conexão dos bancos de mídia com chave (tela Conexões): uma busca mínima. Erro de rede sobe a quem chamou."""
from __future__ import annotations

import requests
from ..config import cfg
from . import bancos, julgamento


_SEM_CHAVE = {"nasa": ("https://images-api.nasa.gov/search", {"q": "moon", "media_type": "image", "page_size": 1}),
              "archive": ("https://archive.org/advancedsearch.php", {"q": "mediatype:image", "rows": 1, "output": "json"})}


def testar_banco(nome: str) -> dict:
    """{ok, msg} do banco `nome` (unsplash, europeana, openverse, mapillary, nasa ou archive); a chave nunca entra na resposta."""
    c = cfg()
    if nome == "openverse":  # funciona sem chave; com id e segredo busca mais rápido
        cab = {}
        if c.get("openverse_id") and c.get("openverse_segredo"):
            if not (tok := bancos.openverse_token()):
                return {"ok": False, "msg": "id ou segredo recusado pelo Openverse"}
            cab = {"Authorization": f"Bearer {tok}"}
        r = requests.get("https://api.openverse.org/v1/images/", headers={**julgamento.UA, **cab}, params={"q": "ocean", "page_size": 1}, timeout=15)
        return {"ok": r.ok, "msg": ("no ar com chave" if cab else "no ar (sem chave, cota menor)") if r.ok else f"recusou: HTTP {r.status_code}"}
    if nome in _SEM_CHAVE:  # NASA e Internet Archive: grátis, uma busca mínima, nada é baixado
        url, params = _SEM_CHAVE[nome]
        r = requests.get(url, headers=julgamento.UA, params=params, timeout=15)
        return {"ok": r.ok, "msg": "no ar (sem chave)" if r.ok else f"recusou: HTTP {r.status_code}"}
    chave = c.get(f"{nome}_chave")
    if not chave:
        return {"ok": False, "msg": "sem chave"}
    if nome == "unsplash":
        r = requests.get("https://api.unsplash.com/search/photos", headers={"Authorization": f"Client-ID {chave}", **julgamento.UA},
                         params={"query": "ocean", "per_page": 1}, timeout=15)
    elif nome == "europeana":
        r = requests.get("https://api.europeana.eu/record/v2/search.json", headers=julgamento.UA,
                         params={"wskey": chave, "query": "castle", "rows": 1}, timeout=15)
    else:
        r = requests.get("https://graph.mapillary.com/images", headers={"Authorization": f"OAuth {chave}", **julgamento.UA},
                         params={"fields": "id", "bbox": "-46.64,-23.56,-46.63,-23.55", "limit": 1}, timeout=15)
    return {"ok": r.ok, "msg": "chave aceita" if r.ok else f"recusada: HTTP {r.status_code}"}
