# PANDORA (versão gratuita) - Copyright (C) 2026 Suavi
# SPDX-License-Identifier: LicenseRef-PANDORA-Gratuito
"""As IAs que o PC da pessoa tem (16/12): o que o PANDORA acha instalado, o que cada uma faz e o plano da conta.

O PANDORA não abre os arquivos de login das IAs. Antigravity e OpenCode mostram os modelos reais da conta pelo próprio
programa ("agy models", "opencode-cli models": não gastam cota); Claude e Codex usam o modelo escolhido no PANDORA
ou, sem escolha, o padrão da conta.
Os modelos grátis do OpenCode têm "-free" no fim do nome; a tela mostra "(FREE)" depois deles.
"""
from __future__ import annotations

from . import cadeia_validada, llm

PROGRAMAS = {"claude": "Claude Code", "codex": "Codex", "antigravity": "Antigravity", "opencode": "OpenCode"}
COM_LISTA = ("antigravity", "opencode")  # os programas que listam os modelos da conta
PADRAO_DA_CONTA = "Usa o modelo padrão da sua conta (o PANDORA não abre o seu login)"


def gratis(modelo: str) -> bool:
    """Modelo que entrega tokens de graça: o nome termina em "-free" (o OpenCode não diz o preço; sem o sufixo, não marca)."""
    return str(modelo).endswith("-free")


def _escolhido(id_: str) -> str:
    """O modelo escolhido no config ("" = o padrão do programa); no Claude, o modelo padrão dele."""
    c = llm.cfg()
    return str(c.get("modelo_llm") or "") if id_ == "claude" else str(c.get(f"{id_}_modelo") or "")


def _plano(id_: str, instalada: bool, modelos: list[dict] | None, escolhido: str = "") -> str:
    if not instalada:
        return "Não está neste PC"
    if modelos is None:  # sem lista pedida (ou programa sem lista): vale o escolhido (o Claude sempre leva --model)
        if not escolhido:
            return PADRAO_DA_CONTA
        return f"Usa o modelo {escolhido}, escolhido no PANDORA (o PANDORA não abre o seu login)"
    if not modelos:
        return "Não deu para ler os modelos da conta agora; vale o padrão do programa"
    livres = sum(m["gratis"] for m in modelos)
    return f"{len(modelos)} modelos liberados na sua conta" + (f", {livres} grátis (FREE)" if livres else "")


def detectar(com_modelos: bool = False, novo: bool = False) -> list[dict]:
    """Um item por programa, na ordem de PROGRAMAS. Com com_modelos, o Antigravity e o OpenCode instalados listam os
    modelos da conta (leva alguns segundos; `novo` ignora a lista guardada)."""
    saida = []
    for id_, nome in PROGRAMAS.items():
        instalada, escolhido = cadeia_validada.procurar(id_), _escolhido(id_)
        modelos = None
        if com_modelos and instalada and id_ in COM_LISTA:
            modelos = [{"id": m, "gratis": gratis(m)} for m in llm.modelos_da_conta(id_, novo=novo)]
        item = {"id": id_, "nome": nome, "instalada": instalada, "faz": sorted(llm.capacidades(id_)),
                "plano": _plano(id_, instalada, modelos, escolhido), "modelo": escolhido}
        if modelos is not None:
            item["modelos"] = modelos
        saida.append(item)
    return saida
