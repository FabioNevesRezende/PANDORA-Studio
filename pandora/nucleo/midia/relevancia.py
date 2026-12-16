# PANDORA (versão gratuita) - Copyright (C) 2026 Suavi
# SPDX-License-Identifier: LicenseRef-PANDORA-Gratuito
"""Pontuação lexical leve para escolha de mídia real (0 VRAM, 0 tokens).

Usada quando o juiz visual está desligado ou indisponível (modo PC fraco, cota
estourada ou IA sem visão): ordena candidatas reais pela aderência do texto da
fonte (título, categorias, descrição, autor) ao que a cena pediu, evitando que
a cena caia em texto puro por falta de juiz.
"""
from __future__ import annotations

import re
import unicodedata

_STOP = frozenset(
    "a an the of in on at to for with by from and or is are was were be been as into over under near "
    "de da do das dos em no na nos nas para por com sem um uma uns umas os as que se ao aos e ou mais "
    "muito como sobre entre ate pelo pela pelos pelas foto photo photos image images video videos clip "
    "clips footage stock cena scene view vista".split()
)
_RUIM = re.compile(
    r"\b(logo|logotipo|icon|icone|clipart|svg|diagram|chart|graph|screenshot|template|vector|avatar|banner|poster|flag|bandeira)\b",
    re.I,
)
_PEDE_GRAFICO = re.compile(r"\b(map|mapa|chart|graph|diagram|logo|flag|bandeira|poster|screenshot)\b", re.I)
_FONTES_DOC = frozenset({"wikimedia", "archive", "nasa", "europeana", "openverse"})


def _norm(txt) -> str:
    s = unicodedata.normalize("NFKD", str(txt or "").lower())
    return "".join(ch for ch in s if not unicodedata.combining(ch))


def tokens(txt) -> set[str]:
    """Palavras úteis (>= 3 letras ou anos de 4 dígitos) sem stopwords PT/EN."""
    return {w for w in re.findall(r"[^\W\d_]{3,}|\b(?:1[5-9]|20)\d\d\b", _norm(txt)) if w not in _STOP}


def _texto_candidata(c: dict) -> str:
    cats = " ".join(str(x) for x in (c.get("categorias") or []))
    return _norm(f"{c.get('titulo') or ''} {c.get('sobre') or ''} {cats} {c.get('pagina') or ''} {c.get('autor') or ''}")


def pontuar_candidata(cena: dict, c: dict) -> float:
    """Devolve nota lexical em [0.0, 1.0] comparando a cena aos metadados da candidata."""
    buscas = " ".join(str(q) for q in (cena.get("busca") or [])[:3])
    entidades = " ".join(str(cena.get(k) or "") for k in ("lugar", "item", "pessoa") if cena.get(k))
    q_prim = tokens(f"{buscas} {entidades}")
    q_ctx = tokens(f"{cena.get('descricao') or ''} {cena.get('fala') or ''}") - q_prim
    texto = _texto_candidata(c)
    cand = tokens(texto)
    if not cand:
        # bancos de estoque (Pexels/Pixabay) já filtram no servidor mas às vezes vêm com título curto
        return 0.12 if c.get("provedor") in ("pexels", "pixabay", "unsplash") else 0.08
    acertos_prim = len(q_prim & cand)
    acertos_ctx = len(q_ctx & cand)
    nota = 0.0
    if q_prim:
        nota += 0.65 * min(1.0, acertos_prim / max(1, min(len(q_prim), 4)))
    if q_ctx:
        nota += 0.20 * min(1.0, acertos_ctx / max(1, min(len(q_ctx), 6)))
    for campo in ("lugar", "item", "pessoa"):
        val = _norm(cena.get(campo)).strip()
        if len(val) >= 4 and val in texto:
            nota += 0.18
            break
    if acertos_prim > 0 and c.get("provedor") in _FONTES_DOC:
        nota += 0.04
    pede_grafico = bool(_PEDE_GRAFICO.search(_norm(f"{buscas} {cena.get('descricao') or ''}")))
    if not pede_grafico and _RUIM.search(texto):
        nota -= 0.25
    return round(max(0.0, min(1.0, nota)), 3)


def pontuar_cena(
    cena: dict,
    cands: list[dict],
    indices: list[int],
    barradas: dict[int, list[str]],
    *,
    motivo: str = "triagem lexical",
) -> list[dict]:
    """Atribui veredito lexical a cada candidata válida para escolher() selecionar a mais aderente."""
    if not indices:
        return []
    notas = {i: pontuar_candidata(cena, cands[i]) for i in indices}
    melhor = max(notas.values(), default=0.0)
    for i in indices:
        s = notas[i]
        cands[i]["nota_texto"] = s
        if s >= 0.40:
            enc = "certo"
        elif s == 0.0 and melhor >= 0.20:
            enc = "errado"
        else:
            enc = "generico"
        pr = barradas.get(i, [])
        cands[i]["juiz"] = {
            "encaixe": enc,
            "qualidade": "fraca" if pr else "ok",
            "problemas": pr,
            "observado": f"{motivo} (aderência {s:.2f})",
            "por": "texto",
            "sem_juiz": True,
        }
    return [cands[i] for i in indices]
