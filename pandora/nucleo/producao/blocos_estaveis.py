# PANDORA (versão gratuita) - Copyright (C) 2026 Suavi
# SPDX-License-Identifier: LicenseRef-PANDORA-Gratuito
"""Roteiro editado com o vídeo já em blocos (13/12, relato do Ramon: "não consigo alterar apenas um bloco do roteiro"):
acha no texto novo os blocos antigos que seguem iguais, para que só o trecho que mudou vire bloco novo.

Só texto, sem projeto: blocos.py lê os blocos antigos e monta os novos com o que sai daqui. A comparação não conta os
espaços (trocar uma quebra de linha não refaz nada) e só corta no meio de um parágrafo onde a divisão antiga já cortava.
"""
from __future__ import annotations

import re

_PARAGRAFO = re.compile(r"(?:\A|\n\s*\n)\s*(\S)")  # a 1ª letra de cada parágrafo (a mesma separação de blocos.trechos)
_FIM_DE_FRASE = ".!?…"
_FECHA = "\"'”’»)]"


def _medidas(texto: str) -> tuple[str, list[int], set[int]]:
    """O texto sem espaços, onde cada letra dele está no original e onde começa cada parágrafo (contando sem espaços;
    o fim do texto também conta como começo)."""
    pos = [i for i, c in enumerate(texto) if not c.isspace()]
    indice = {o: n for n, o in enumerate(pos)}
    comecos = {indice[m.start(1)] for m in _PARAGRAFO.finditer(texto)}
    return "".join(texto[i] for i in pos), pos, comecos | {len(pos)}


def _divisa(sem: str, i: int, comecos: set[int]) -> bool:
    """Entre i-1 e i há começo de parágrafo ou fim de frase (com aspas ou parêntese depois do ponto, também)."""
    antes = sem[i - 2:i] if i >= 2 else sem[:i]
    return i in comecos or i == 0 or antes[-1:] in _FIM_DE_FRASE or (antes[-1:] in _FECHA and antes[:1] in _FIM_DE_FRASE)


def _achar(sem: str, chave: str, desde: int, comecos: set[int]) -> int:
    """Onde a chave aparece inteira a partir de `desde`, começando e terminando em frase inteira; -1 se não aparece.
    Sem isso, um bloco antigo curto ("Fim.") casaria no meio de uma frase nova ("E esse é o Fim.")."""
    j = sem.find(chave, desde)
    while j >= 0 and not (_divisa(sem, j, comecos) and _divisa(sem, j + len(chave), comecos)):
        j = sem.find(chave, j + 1)
    return j


def _ancoras(sem: str, chaves: list[str | None], comecos: set[int]) -> list[tuple[int, int, int]]:
    """(bloco antigo, início, fim) de cada bloco antigo que aparece inteiro no texto novo, na ordem. Fica de fora o que
    não aparece e o que tem o bloco seguinte inteiro antes dele: foi apagado ou mudou de lugar, e o seguinte vale mais
    (sem isso, um parágrafo repetido mais adiante puxaria o bloco para lá e refaria os do meio)."""
    out, cursor = [], 0
    for k, chave in enumerate(chaves):
        j = _achar(sem, chave, cursor, comecos) if chave else -1
        if j < 0:
            continue
        seguinte = next((c for c in chaves[k + 1:] if c), "")
        s = _achar(sem, seguinte, cursor, comecos) if seguinte else -1
        if 0 <= s and s + len(seguinte) <= j:
            continue
        out.append((k, j, j + len(chave)))
        cursor = j + len(chave)
    return out


def _vaos(an: list[tuple[int, int, int]], total: int, fim: int):
    """Os trechos entre as âncoras, mais o de antes da 1ª e o de depois da última: (posição na lista de âncoras,
    início, fim, blocos antigos que ficaram entre as duas âncoras)."""
    for i in range(len(an) + 1):
        antes, depois = (an[i - 1] if i else None), (an[i] if i < len(an) else None)
        yield (i, antes[2] if antes else 0, depois[1] if depois else fim,
               range(antes[0] + 1 if antes else 0, depois[0] if depois else total))


def _sem_corte_novo(ancoras: list[tuple[int, int, int]], conhecidos: list[bool], comecos: set[int], fim: int) -> list[tuple[int, int, int]]:
    """Corte no meio de um parágrafo só vale onde a divisão antiga já cortava, ao lado de um bloco antigo que mudou.
    Frase acrescentada no parágrafo de um bloco que não mudou (sem bloco antigo mudado ali) leva o bloco junto: a
    narração não quebra no meio de uma ideia por causa de uma frase nova. Bloco antigo sem texto conhecido não prova
    que havia corte ali (conhecidos[k] falso)."""
    an = list(ancoras)
    while True:
        for i, ini, fim_vao, trocados in _vaos(an, len(conhecidos), fim):
            if fim_vao <= ini or any(conhecidos[k] for k in trocados):
                continue
            if i and ini not in comecos:
                del an[i - 1]
                break
            if i < len(an) and fim_vao not in comecos:
                del an[i]
                break
        else:
            return an


def costura(texto: str, antigos: list[str | None]) -> list[dict] | None:
    """O texto novo em pedaços, na ordem: {"velho": k} para o bloco antigo k que segue igual, e {"novo": trecho,
    "no_lugar_de": [k, ...]} para o que mudou, com os blocos antigos que ele substitui. antigos: o texto de cada bloco
    antigo, ou None quando não dá para confiar nele. Juntos, os pedaços são o texto novo inteiro, sem sobra nem falta.
    Nenhum bloco antigo igual (roteiro reescrito): None."""
    sem, pos, comecos = _medidas(texto)
    chaves = ["".join(t.split()) if t else None for t in antigos]
    an = _sem_corte_novo(_ancoras(sem, chaves, comecos), [bool(c) for c in chaves], comecos, len(sem))
    if not an:
        return None
    out = []
    for i, ini, fim, trocados in _vaos(an, len(antigos), len(sem)):
        if fim > ini:
            out.append({"novo": texto[pos[ini]:pos[fim - 1] + 1], "no_lugar_de": list(trocados)})
        if i < len(an):
            out.append({"velho": an[i][0]})
    return out
