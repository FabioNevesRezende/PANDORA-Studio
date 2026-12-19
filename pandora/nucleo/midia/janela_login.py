# PANDORA (versão gratuita) - Copyright (C) 2026 Suavi
# SPDX-License-Identifier: LicenseRef-PANDORA-Gratuito
"""A janela de login do Flow e do ChatGPT (navegador comum, aberto com o perfil do PANDORA): saber se ela ainda segura o
perfil e, no Conferir login, fechá-la pela pessoa (17/12: quem fechava só a aba, ou o navegador que segue rodando
escondido depois de fechar, ficava preso em "Feche a janela de login primeiro")."""
from __future__ import annotations

import os
import time
from pathlib import Path

ESPERA_S = 30  # o navegador grava os cookies em lotes de até 30 s: encerrar antes podia perder um login de segundos atrás
EM_USO_PELO_PANDORA = ("O PANDORA está usando o navegador dele agora (gerando imagem ou conferindo o outro site). "
                       "Espere terminar e clique em Conferir login de novo.")
NAO_FECHOU = ("A janela de login do PANDORA não fechou sozinha. Feche todas as janelas do navegador que o PANDORA abriu "
              "e clique em Conferir login de novo.")


def perfil_em_uso(perfil) -> bool:
    """Navegador aberto com o perfil do PANDORA (a janela de login ainda aberta, ou o Edge/Brave ainda rodando depois de
    fechar): o navegador segura o arquivo trava do perfil, e ninguém mais consegue abri-lo.
    No Windows a trava é lockfile (abrir para escrever falha). No Linux são os Singleton* do Chromium: o
    SingletonLock é um atalho "máquina-PID" — se o PID não existe mais, é lixo de queda de luz e o perfil está livre
    (medido no Brave em Fedora, 13/12/2026)."""
    if os.name != "nt":
        single = Path(perfil) / "SingletonLock"
        if not single.is_symlink():
            return False  # sem trava (o atalho existe até quando pendente: exists() seguiria o alvo, que não é arquivo)
        try:  # o alvo é "máquina-PID"; readlink() devolve Path: vira str antes do split
            partes = str(single.readlink()).split("-")
        except (OSError, ValueError):
            return True  # trava de formato estranho: assume ocupada, o navegador diz o que é se for aberta de novo
        if not partes or not partes[-1].isdigit():
            return True  # trava de formato estranho: assume ocupada (o mesmo de cima)
        import psutil
        return psutil.pid_exists(int(partes[-1]))  # PID morto = lixo de queda de luz: o perfil está livre
    trava = Path(perfil) / "lockfile"
    if not trava.exists():
        return False
    try:
        open(trava, "a").close()
        return False
    except OSError:
        return True


def _mesmo(a: str, b: str) -> bool:
    return os.path.normcase(os.path.abspath(a.strip('"'))) == os.path.normcase(os.path.abspath(b))


def navegadores_do_perfil(perfil) -> list:
    """Os processos principais do navegador aberto com este perfil; os filhos (com --type=) saem junto com eles."""
    import psutil
    achados = []
    for pr in psutil.process_iter(["cmdline"]):
        args = pr.info["cmdline"] or []
        if not any(a.startswith("--type=") for a in args) and any(
                a.startswith("--user-data-dir=") and _mesmo(a.split("=", 1)[1], str(perfil)) for a in args):
            achados.append(pr)
    return achados


def _pedir_para_fechar(procs) -> None:
    """Como clicar no X de cada janela: o navegador grava a sessão antes de sair (encerrar direto podia perder um login
    feito segundos antes). Fora do Windows o pedido educado é o sinal de término."""
    if os.name != "nt":
        import psutil
        for p in procs:
            try:
                p.terminate()
            except psutil.Error:  # já saiu
                pass
        return
    import ctypes
    from ctypes import wintypes
    u, pids = ctypes.windll.user32, {p.pid for p in procs}

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def cada(janela, _):
        pid = wintypes.DWORD()
        u.GetWindowThreadProcessId(janela, ctypes.byref(pid))
        if pid.value in pids and u.IsWindowVisible(janela):
            u.PostMessageW(janela, 0x0010, 0, 0)  # WM_CLOSE
        return True
    u.EnumWindows(cada, 0)


def _esperar_livre(perfil, segundos: float) -> bool:
    fim = time.monotonic() + segundos
    while perfil_em_uso(perfil) and time.monotonic() < fim:
        time.sleep(0.5)
    return not perfil_em_uso(perfil)


def liberar_perfil(perfil) -> str | None:
    """Conferir login com o perfil preso: fecha a janela comum que o PANDORA abriu (outra aba ou janela esquecida) e, se o
    navegador seguir rodando escondido, encerra só ele. O navegador que o PANDORA comanda (automação, gerando imagem ou
    conferindo o outro site) nunca é fechado. Devolve None com o perfil livre, ou a frase para a tela."""
    import psutil
    procs = navegadores_do_perfil(perfil)
    if any("--remote-debugging-pipe" in (p.info["cmdline"] or []) for p in procs):
        return EM_USO_PELO_PANDORA
    if not procs:  # a trava é de algum programa que não é o navegador do perfil: nada aqui é do PANDORA para fechar
        return NAO_FECHOU
    _pedir_para_fechar(procs)
    if _esperar_livre(perfil, ESPERA_S):
        return None
    for p in procs:  # seguiu rodando sem janela (o Edge faz isso) ou ficou perguntando: encerra só este navegador
        try:
            filhos = p.children(recursive=True)
        except psutil.Error:
            filhos = []
        for f in [*filhos, p]:
            try:
                f.kill()
            except psutil.Error:  # já saiu
                pass
    return None if _esperar_livre(perfil, 5) else NAO_FECHOU
