# PANDORA (versão gratuita) - Copyright (C) 2026 Suavi
# SPDX-License-Identifier: LicenseRef-PANDORA-Gratuito
"""Tela Inteligência (/chat): confirmação visual de cada cérebro.

- GET  /api/ias-do-pc               (?novo=1 relê a conta): as IAs achadas no PC, o plano e os modelos (FREE marcados)
- POST /api/inteligencia/confirmar {funcao, modelo?}: teste real e curtíssimo da IA principal (ou da indicada)
                                    → {ok, msg: "✓ Antigravity confirmado como Roteirista! (respondeu em 4,2 s)" | "✗ ...", abrir}
- POST /api/inteligencia/abrir      {programa: claude|codex|antigravity|opencode}: abre o login do programa numa janela própria
- POST /api/inteligencia/login      {programa}: "Verificar login" → {estado: conectado|vencido|nao_instalado|erro, msg}
"""
from __future__ import annotations

import os
import subprocess

from .. import ias_do_pc, llm


LOGIN = {"claude": "claude", "codex": "codex", "antigravity": "antigravity", "opencode": "opencode"}  # programa → modelo do teste

_TERMINAIS = (("x-terminal-emulator", "-e"), ("konsole", "-e"), ("gnome-terminal", "--"),
              ("xterm", "-e"), ("alacritty", "-e"), ("kitty", ""))  # (binário, argumento antes do comando)


def _com_no_terminal(args: list[str]) -> list[str] | None:
    """O comando aberto numa janela de terminal do Linux (a senha e o /login são digitados nela, que o PANDORA nunca vê).
    None sem nenhum terminal achado: quem chama avisa o comando para rodar à mão. No Windows a janela nova nasce pelo
    CREATE_NEW_CONSOLE (no abrir, abaixo)."""
    if os.name == "nt":
        return None
    import shutil
    for binario, antes in _TERMINAIS:
        caminho = shutil.which(binario)
        if caminho:
            return [caminho, *(a for a in (antes,) if a), *args]
    return None


def comando_login(programa: str, exe: str) -> list[str] | str:
    """A janela de login de cada IA. A senha é digitada só nela; o PANDORA nunca vê. No Windows, claude entra numa janela
    do cmd com o texto pronto; no Linux a mesma coisa vale o terminal do usuário (abrir, abaixo)."""
    if programa == "codex":
        return [exe, "login"]
    if programa == "opencode":
        return [exe, "auth", "login"]
    if programa == "claude" and os.name == "nt":  # o Claude Code entra pelo comando /login dentro dele: a janela já diz o que digitar
        # texto pronto, não lista: na lista o Python escapa as aspas com \" e o cmd não entende
        return f'cmd /k "echo Para entrar de novo: digite /login e aperte Enter. Depois feche esta janela. & "{exe}""'
    return [exe]


def abrir(programa: str) -> dict:
    if programa not in LOGIN:
        raise ValueError("Programa desconhecido.")
    exe = {"claude": llm._exe, "codex": llm._codex_exe, "antigravity": llm._antigravity_exe, "opencode": llm._opencode_exe}[programa]()
    nome = llm.ABRIR.get(programa, programa.capitalize())
    if os.name != "nt":
        janela = _com_no_terminal(comando_login(programa, exe))
        if janela:
            subprocess.Popen(janela, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL)
            return {"ok": True, "msg": f"Abri o login do {nome} numa janela de terminal: entre com a sua conta nela. "
                                       "O PANDORA confere sozinho em seguida."}
        return {"ok": False, "msg": f"Nenhuma janela de terminal encontrada. Abra um terminal e rode: {' '.join(comando_login(programa, exe))}"}
    subprocess.Popen(comando_login(programa, exe), creationflags=getattr(subprocess, "CREATE_NEW_CONSOLE", 0))
    return {"ok": True, "msg": f"Abri o login do {nome}: entre com a sua conta na janela dele. O PANDORA confere sozinho em seguida."}


def verificar_login(programa: str) -> dict:
    """Teste curtíssimo com o login que está no PC (o mesmo de "Validar"), traduzido em estado."""
    if programa not in LOGIN:
        raise ValueError("Programa desconhecido.")
    r = llm.confirmar("escrita", LOGIN[programa])
    nome = llm.ABRIR.get(programa, programa.capitalize())
    if r["ok"]:
        return {"estado": "conectado", "msg": f"{nome} conectado (respondeu em {str(r['segundos']).replace('.', ',')} s)"}
    if r.get("motivo") == "sem login":
        return {"estado": "vencido", "msg": f"O login do {nome} venceu ou não foi feito"}
    if r.get("motivo") == "não instalado":
        return {"estado": "nao_instalado", "msg": f"{nome} não instalado neste PC"}
    return {"estado": "erro", "msg": r["msg"].lstrip("✗ ")}


def GET(partes, dados, h):
    if partes == ["api", "ias-do-pc"]:
        return {"ias": ias_do_pc.detectar(com_modelos=True, novo=dados.get("novo") in ("1", "true"))}
    return None


def POST(partes, dados, h):
    if partes == ["api", "inteligencia", "confirmar"]:
        funcao = str(dados.get("funcao") or "")
        if funcao not in llm.PAPEIS:
            raise ValueError("Função desconhecida.")
        return llm.confirmar(funcao, str(dados.get("modelo") or "") or None)
    if partes == ["api", "inteligencia", "abrir"]:
        return abrir(str(dados.get("programa") or ""))
    if partes == ["api", "inteligencia", "login"]:
        return verificar_login(str(dados.get("programa") or ""))
    return None
