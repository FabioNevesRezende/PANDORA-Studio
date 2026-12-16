# PANDORA (versão gratuita) - Copyright (C) 2026 Suavi
# SPDX-License-Identifier: LicenseRef-PANDORA-Gratuito
"""Lê o que a IA dos Shorts escreveu num turno (uma linha JSON por evento) e devolve só o que a tela mostra.

Cada programa fala de um jeito (formatos conferidos em 16/12/2026 com cada um rodando escondido):
- Claude Code (-p --output-format stream-json): "assistant" com blocos de texto e de ferramenta; "result" no fim.
- Codex (exec --json): "thread.started", "item.completed" com agent_message, "turn.completed" ou "turn.failed".
- Antigravity (agy -p --output-format stream-json): "init", "step_update" com pedaços de texto, "result" no fim.
- OpenCode (run --format json): "text" com a resposta, "tool_use" com a ferramenta, "step_finish" e "error"; todos com
  o sessionID. O fim é o último evento ser "text" ou um "step_finish" que não é de "tool-calls".
"""
from __future__ import annotations

import json

# o que a IA está fazendo agora, em palavras da tela
FAZENDO = {"Bash": "rodando um comando", "Write": "escrevendo um arquivo", "Edit": "mudando um arquivo",
           "Read": "lendo o motor", "Glob": "lendo o motor", "Grep": "lendo o motor", "WebFetch": "lendo uma página",
           "WebSearch": "pesquisando", "command_execution": "rodando um comando", "file_change": "mudando arquivos",
           "web_search": "pesquisando", "write": "escrevendo um arquivo", "edit": "mudando um arquivo", "shell": "rodando um comando",
           "read": "lendo o motor", "glob": "lendo o motor", "grep": "lendo o motor"}  # de "write" em diante: nomes do OpenCode


def _fazendo(nome: str) -> str:
    n = str(nome or "")
    if n in FAZENDO:
        return FAZENDO[n]
    if "command" in n or "terminal" in n:
        return "rodando um comando"
    if "file" in n or "edit" in n or "write" in n:
        return "mudando arquivos"
    if "browser" in n:
        return "usando o navegador"
    return "trabalhando"


def _claude(ev: dict, t: dict) -> None:
    tipo = ev.get("type")
    if ev.get("session_id"):
        t["sessao"] = ev["session_id"]
    if tipo == "assistant":
        for b in (ev.get("message") or {}).get("content") or []:
            if b.get("type") == "text" and str(b.get("text") or "").strip():
                t["mensagens"].append(b["text"].strip())
            elif b.get("type") == "tool_use":
                t["atividade"] = _fazendo(b.get("name"))
    elif tipo == "result":
        t["fim"] = True
        if ev.get("is_error") or ev.get("subtype") not in (None, "success"):
            t["erro"] = str(ev.get("result") or ev.get("subtype") or "a IA parou com erro")


def _codex(ev: dict, t: dict) -> None:
    tipo = ev.get("type")
    if tipo == "thread.started":
        t["sessao"] = ev.get("thread_id")
    elif tipo in ("item.started", "item.completed"):
        item = ev.get("item") or {}
        if item.get("type") == "agent_message" and tipo == "item.completed" and str(item.get("text") or "").strip():
            t["mensagens"].append(item["text"].strip())
        elif item.get("type") not in ("agent_message", "reasoning", "error"):
            t["atividade"] = _fazendo(item.get("type"))
    elif tipo == "turn.completed":  # o aviso de reconexão que veio antes não é falha: o turno terminou bem
        t["fim"], t["erro"] = True, None
    elif tipo == "turn.failed":
        t["fim"] = True
        t["erro"] = str((ev.get("error") or {}).get("message") or "a IA parou com erro")
    elif tipo == "error" and not t["erro"]:
        t["erro"] = str(ev.get("message") or "erro")


def _antigravity(ev: dict, t: dict) -> None:
    tipo = ev.get("event")
    if tipo == "init":
        t["sessao"] = ev.get("conversation_id")
    elif tipo == "step_update":
        s = ev.get("step_update") or {}
        if s.get("conversation_id"):
            t["sessao"] = s["conversation_id"]
        if s.get("step_type") == "agent_response":
            pedacos = t.setdefault("_respostas", {})
            pedacos[s.get("step_index")] = pedacos.get(s.get("step_index"), "") + str(s.get("text_delta") or "")
        elif s.get("step_type") not in ("user_input", "system_message"):
            t["atividade"] = _fazendo(s.get("step_type"))
    elif tipo == "result":
        r = ev.get("result") or {}
        t["fim"] = True
        if r.get("status") not in (None, "SUCCESS"):
            t["erro"] = str(r.get("response") or r.get("status"))


def _erro_do_opencode(erro) -> str:
    """O erro vem como objeto ({"name", "data": {"message"}}), como llm._perguntar_opencode já trata: a frase, não o dicionário."""
    if isinstance(erro, dict):
        dados = erro.get("data") if isinstance(erro.get("data"), dict) else {}
        return str(dados.get("message") or erro.get("message") or erro.get("name") or "a IA parou com erro")
    return str(erro or "a IA parou com erro")


def _opencode(ev: dict, t: dict) -> None:
    tipo, parte = ev.get("type"), ev.get("part") or {}
    if ev.get("sessionID"):
        t["sessao"] = ev["sessionID"]
    if tipo == "text" and str(parte.get("text") or "").strip():
        t["mensagens"].append(parte["text"].strip())
    elif tipo == "tool_use":
        t["atividade"] = _fazendo(parte.get("tool"))
    elif tipo == "error":
        t["erro"] = _erro_do_opencode(ev.get("error"))
    if tipo == "step_finish":
        t["fim"] = parte.get("reason") != "tool-calls"
    elif tipo != "error":  # o turno real acaba num "text" sem step_finish; qualquer evento depois reabre o turno
        t["fim"] = tipo == "text"


LEITORES = {"claude": _claude, "codex": _codex, "antigravity": _antigravity, "opencode": _opencode}


def ler_turno(ia: str, texto: str) -> dict:
    """{mensagens, atividade, sessao, erro, fim} de um turno; linha que não é JSON (aviso do programa) fica de fora."""
    t = {"mensagens": [], "atividade": None, "sessao": None, "erro": None, "fim": False}
    ler = LEITORES[ia]
    for linha in texto.splitlines():
        try:
            ev = json.loads(linha)
        except ValueError:
            continue
        if isinstance(ev, dict):
            ler(ev, t)
    for _, txt in sorted((t.pop("_respostas", None) or {}).items(), key=lambda x: (x[0] is None, x[0] or 0)):
        if txt.strip():
            t["mensagens"].append(txt.strip())
    return t
