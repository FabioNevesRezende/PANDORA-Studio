# PANDORA (versão gratuita) - Copyright (C) 2026 Suavi
# SPDX-License-Identifier: LicenseRef-PANDORA-Gratuito
"""Chat do Mini Painel de Shorts (pedido de 16/12/2026): a IA programadora da própria pessoa (Claude Code, Codex ou
Antigravity, no plano dela) roda escondida na cópia do motor e segue o manual dele; a tela mostra só a conversa.

Cada conversa mora em mini_painel/conversas/<id>/: conversa.json (o que a pessoa disse em cada turno e o processo do
turno) e turno_<n>.jsonl (a saída da IA, gravada direto em arquivo). A tela relê esses arquivos a cada consulta, então
fechar e abrir o PANDORA no meio de um turno não perde nada. O motor é copiado para mini_painel/motores/<id>/ na
primeira conversa (a pasta do programa fica limpa para a atualização) e a IA trabalha nessa cópia.
"""
from __future__ import annotations

import itertools
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

from ..config import cfg
from ..util import PROGRAMA, RAIZ, ler_json
from .mini_leitura import ler_turno
from .motores_mini import MOTORES, PASTA

DADOS = RAIZ / "mini_painel"
IAS = {"claude": "Claude Code", "codex": "Codex", "antigravity": "Antigravity"}
SAIDA = "video_final.mp4"
IMAGEM = (".png", ".jpg", ".jpeg", ".webp")  # o que o chat mostra quando a IA escreve o caminho sozinho numa linha
_TRAVA = threading.Lock()
SEM_API = ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "OPENAI_API_KEY", "CODEX_API_KEY")  # com elas a IA cobraria na API


class ErroConversa(ValueError):
    """Pedido que a tela mostra como aviso (motor que não existe, IA não escolhida, turno ainda rodando...)."""


def ia_escolhida() -> str | None:
    ia = cfg().get("ia_shorts")
    return ia if ia in IAS else None


def programa(ia: str) -> str:
    """O executável da IA; ErroConversa com o motivo se ela não está instalada."""
    from ..llm import PROGRAMA_DA_IA, ErroLLM
    try:
        return PROGRAMA_DA_IA[ia]()
    except ErroLLM as e:
        raise ErroConversa(str(e)) from e


def instalar_motor(motor: str) -> Path:
    """A cópia do motor que a IA usa. Versão nova do PANDORA: o código do motor é copiado por cima e o que a IA
    instalou e fez (node_modules, vídeos) fica."""
    origem, destino = PROGRAMA / PASTA / motor, DADOS / "motores" / motor
    versao = (PROGRAMA / "VERSAO.txt").read_text(encoding="utf-8").strip() if (PROGRAMA / "VERSAO.txt").is_file() else "fonte"
    marca = destino / ".versao_pandora"
    if not marca.is_file() or marca.read_text(encoding="utf-8") != versao:
        shutil.copytree(origem, destino, dirs_exist_ok=True)
        marca.write_text(versao, encoding="utf-8")
    return destino


def _pasta(cid: str) -> Path:
    if not re.fullmatch(r"\d{8}-\d{6}-[a-z\-]+", cid or "") or not (DADOS / "conversas" / cid / "conversa.json").is_file():
        raise ErroConversa("Conversa não encontrada.")
    return DADOS / "conversas" / cid


def _gravar(pasta: Path, c: dict) -> None:
    tmp = pasta / "conversa.json.tmp"
    with open(tmp, "w", encoding="utf-8") as f:  # no disco antes da troca: a queda de luz não deixa o arquivo vazio
        f.write(json.dumps(c, ensure_ascii=False, indent=1))
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, pasta / "conversa.json")


def _vivo(turno: dict) -> bool:
    import psutil
    if not turno.get("pid"):  # o processo 0 do Windows sempre existe: turno sem processo nunca está vivo
        return False
    try:
        p = psutil.Process(int(turno.get("pid") or 0))
        return abs(p.create_time() - float(turno.get("criado") or 0)) < 2 and p.status() != psutil.STATUS_ZOMBIE
    except (psutil.Error, ValueError):
        return False


def _ambiente(pasta: Path) -> dict:
    """O que o PANDORA.md do motor promete à IA: o Python, o Node, o FFmpeg e o codificador do PANDORA, e onde vai o vídeo."""
    from ..motion.motor_html import node
    from ..util import codificador, ffmpeg_exe
    env = {k: v for k, v in os.environ.items() if k not in SEM_API}  # a IA roda no plano da pessoa, nunca na API
    ffmpeg = ffmpeg_exe()
    try:
        env["PANDORA_CODIFICADOR"] = codificador("h264")[1]
    except Exception:  # noqa: BLE001  sem placa e fora do modo PC fraco: o motor usa o codificador dele
        pass
    try:
        pastas = [str(Path(node()).parent), str(Path(ffmpeg).parent)]
    except RuntimeError:  # sem o Node do PANDORA: a IA avisa que falta o Node (o instalador põe em runtime/node)
        pastas = [str(Path(ffmpeg).parent)]
    env.update(PANDORA_PYTHON=sys.executable, PANDORA_FFMPEG=ffmpeg, PANDORA_RAIZ=str(PROGRAMA), PANDORA_SAIDA=str(pasta / SAIDA),
               PATH=os.pathsep.join(pastas + [env.get("PATH", "")]), PYTHONPATH=os.pathsep.join([str(PROGRAMA), env.get("PYTHONPATH", "")]),
               PYTHONUTF8="1")
    return env


def comando(ia: str, exe: str, sessao: str | None) -> list[str]:
    """A linha de comando de um turno; o texto vai pela entrada padrão (Claude e Codex) ou no fim (agy, que é .exe)."""
    if ia == "claude":
        return [exe, "-p", "--output-format", "stream-json", "--verbose", "--permission-mode", "acceptEdits",
                "--allowedTools", "Bash", "Read", "Write", "Edit", "Glob", "Grep", "WebFetch", "WebSearch",
                *(["--resume", sessao] if sessao else [])]
    if ia == "codex":
        base = [exe, "exec", "--json", "--skip-git-repo-check", "--ignore-user-config", "-s", "danger-full-access"]
        return base + (["resume", sessao, "-"] if sessao else ["-"])
    return [exe, "--output-format", "stream-json", "--mode", "accept-edits", "--dangerously-skip-permissions",
            *(["--conversation", sessao] if sessao else []), "-p"]


def _abrir_turno(pasta: Path, c: dict, enviado: str) -> None:
    exe = programa(c["ia"])
    motor = instalar_motor(c["motor"])
    n = len(c["turnos"]) - 1  # o turno que acabou de entrar na lista
    cmd = comando(c["ia"], exe, c.get("sessao"))
    pela_entrada = c["ia"] != "antigravity"
    if not pela_entrada:
        cmd.append(enviado)
    with open(pasta / f"turno_{n}.jsonl", "wb") as saida, open(pasta / f"turno_{n}.err", "wb") as erros:
        p = subprocess.Popen(cmd, cwd=motor, env=_ambiente(pasta), stdin=subprocess.PIPE if pela_entrada else subprocess.DEVNULL,
                             stdout=saida, stderr=erros, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    if pela_entrada:
        p.stdin.write(enviado.encode("utf-8"))
        p.stdin.close()
    import psutil
    c["turnos"][-1].update(pid=p.pid, criado=psutil.Process(p.pid).create_time())


def _conversas():
    """(arquivo, conversa) de cada conversa, a mais nova primeiro. A que ficou com defeito (queda de luz) fica de fora em
    vez de travar o painel inteiro."""
    for arq in sorted((DADOS / "conversas").glob("*/conversa.json"), reverse=True):
        try:
            c = ler_json(arq, {}) or {}
        except ValueError:
            continue
        if c.get("turnos"):
            yield arq, c


def _rodando_outra(menos: str | None = None) -> str | None:
    """Uma conversa por vez: no PC de 8 GB duas IAs renderizando juntas travam tudo."""
    for arq, c in _conversas():
        if arq.parent.name != menos and _vivo(c["turnos"][-1]):
            return arq.parent.name
    return None


def _abertos(*motores: Path) -> list:
    """Os processos que rodam a partir das cópias destes motores: a IA e o que ela abriu (servidor de prévia, Gradle,
    navegador do Flow). Vale também depois que o turno acabou, quando a IA já não é mais a mãe deles."""
    import psutil
    alvos = [str(m.resolve()).lower() for m in motores]
    achados = []
    for p in psutil.process_iter(["cmdline", "cwd"]):
        texto = (" ".join(p.info["cmdline"] or []) + "\n" + (p.info["cwd"] or "")).lower()
        if p.pid != os.getpid() and any(a in texto for a in alvos):
            achados.append(p)
    return achados


def _fechar(processos) -> None:
    import psutil
    for p in processos:
        try:
            p.kill()
        except psutil.Error:
            pass


def nova(motor: str, ideia: str = "") -> dict:
    if motor not in MOTORES:
        raise ErroConversa("Este motor não existe nesta versão do PANDORA.")
    ia = ia_escolhida()
    if not ia:
        raise ErroConversa("Escolha a sua IA dos Shorts em Conexões › IA dos Shorts antes de começar.")
    programa(ia)
    cid = f"{time.strftime('%Y%m%d-%H%M%S')}-{motor}"
    pasta = DADOS / "conversas" / cid
    ideia = str(ideia or "").strip()[:2000]
    pedido = ideia or "a pessoa ainda não disse a ideia: apresente-se em 2 frases e pergunte o que ela quer."
    enviado = (f"Você está no Mini Painel de Shorts do PANDORA, rodando escondido. Leia primeiro o PANDORA.md (ele manda "
               f"sobre os outros manuais), depois o SKILL.md, e siga este motor. Id do vídeo desta conversa: {cid}. "
               f"Pedido da pessoa: {pedido}")
    c = {"id": cid, "motor": motor, "ia": ia, "criada": time.strftime("%Y-%m-%d %H:%M"), "sessao": None,
         "turnos": [{"voce": ideia or "Quero fazer um Short com este motor.", "inicio": time.time()}]}
    with _TRAVA:  # a conferência e a abertura juntas: o clique duplo não abre duas IAs
        if _rodando_outra():
            raise ErroConversa("Outra conversa do Mini Painel ainda está trabalhando. Espere ela terminar ou pare ela.")
        _fechar(_abertos(*(DADOS / "motores" / m for m in MOTORES)))  # o que a conversa anterior deixou aberto
        try:
            pasta.mkdir(parents=True)
        except FileExistsError:
            raise ErroConversa("Uma conversa deste motor acabou de começar. Espere um segundo e tente de novo.") from None
        _abrir_turno(pasta, c, enviado)
        _gravar(pasta, c)
    return {"id": cid}


def enviar(cid: str, texto: str) -> dict:
    texto = str(texto or "").strip()[:4000]
    if not texto:
        raise ErroConversa("Escreva a mensagem.")
    pasta = _pasta(cid)
    with _TRAVA:
        c = ler_json(pasta / "conversa.json", {})
        if _vivo(c["turnos"][-1]):
            raise ErroConversa("A IA ainda está trabalhando. Espere a resposta dela ou toque em Parar.")
        if _rodando_outra(cid):
            raise ErroConversa("Outra conversa do Mini Painel ainda está trabalhando. Espere ela terminar ou pare ela.")
        c["sessao"] = c.get("sessao") or ler_turno(c["ia"], _texto(pasta / "turno_0.jsonl"))["sessao"]
        if not c["sessao"]:
            raise ErroConversa("A IA não abriu a conversa da primeira vez. Comece uma conversa nova.")
        c["turnos"].append({"voce": texto, "inicio": time.time()})
        _abrir_turno(pasta, c, texto)
        _gravar(pasta, c)
    return {"ok": True}


def parar(cid: str) -> dict:
    import psutil
    pasta = _pasta(cid)
    c = ler_json(pasta / "conversa.json", {})
    t = c["turnos"][-1]
    vivo = _vivo(t)
    if vivo:
        try:
            raiz = psutil.Process(int(t["pid"]))
            _fechar(raiz.children(recursive=True) + [raiz])  # o render e o navegador que a IA abriu param junto
        except psutil.Error:
            pass
    _fechar(_abertos(DADOS / "motores" / c["motor"]))  # e o que ficou aberto de turnos anteriores
    if vivo:
        t["parado"] = True
        with _TRAVA:
            _gravar(pasta, c)
    return {"ok": True}


def _texto(arq: Path) -> str:
    try:
        return arq.read_bytes().decode("utf-8", errors="replace")
    except OSError:
        return ""


def _imagem(motor: Path, linha: str) -> str | None:
    """O caminho (a partir da pasta do motor) da imagem que a linha cita sozinha, se ela existe lá dentro."""
    rel = linha.strip().lstrip("-* ").strip("`'\"")
    if not rel.lower().endswith(IMAGEM):
        return None
    alvo = (motor / rel).resolve()
    try:
        return alvo.relative_to(motor.resolve()).as_posix() if alvo.is_file() else None
    except ValueError:
        return None


def _mensagem_da_ia(texto: str, motor: Path) -> dict:
    """A mensagem da IA com as imagens que ela mostrou (PANDORA.md do motor: o caminho sozinho numa linha, até 12)."""
    linhas, imagens = [], []
    for linha in texto.splitlines():
        rel = _imagem(motor, linha) if len(imagens) < 12 else None
        imagens += [rel] if rel else []
        linhas += [] if rel else [linha]
    return {"de": "ia", "texto": "\n".join(linhas).strip(), "imagens": imagens}


def imagem(cid: str, rel: str) -> tuple[Path, str]:
    """(pasta, caminho) de uma imagem da cópia do motor desta conversa; ErroConversa se não for imagem."""
    c = ler_json(_pasta(cid) / "conversa.json", {})
    if not str(rel or "").lower().endswith(IMAGEM):
        raise ErroConversa("Só imagens.")
    return DADOS / "motores" / c["motor"], str(rel)


def ler(cid: str) -> dict:
    """A conversa como a tela mostra: as mensagens dos dois lados, o estado e o vídeo, se já saiu."""
    pasta = _pasta(cid)
    c = ler_json(pasta / "conversa.json", {})
    msgs, estado, atividade = [], "esperando", None
    motor = DADOS / "motores" / c["motor"]
    for n, t in enumerate(c["turnos"]):
        msgs.append({"de": "voce", "texto": t["voce"]})
        lido = ler_turno(c["ia"], _texto(pasta / f"turno_{n}.jsonl"))
        msgs += [_mensagem_da_ia(m, motor) for m in lido["mensagens"]]
        vivo = n == len(c["turnos"]) - 1 and _vivo(t)
        if vivo:
            estado, atividade = "trabalhando", lido["atividade"]
        elif t.get("parado"):
            msgs.append({"de": "pandora", "texto": "Você parou a IA aqui. Mande uma mensagem para ela continuar."})
        elif lido["erro"] or not lido["fim"]:
            motivo = lido["erro"] or _texto(pasta / f"turno_{n}.err").strip()[-300:] or "a IA fechou sem responder"
            msgs.append({"de": "pandora", "texto": f"{IAS[c['ia']]} parou: {motivo}"})
    video = (pasta / SAIDA).is_file()
    if video and estado != "trabalhando":
        estado = "pronto"
    return {"id": c["id"], "motor": c["motor"], "ia": c["ia"], "criada": c["criada"], "estado": estado, "atividade": atividade,
            "mensagens": msgs, "video": video}


def listar() -> list[dict]:
    """As conversas, a mais nova primeiro, só com o que a lista mostra."""
    saida = []
    for arq, c in itertools.islice(_conversas(), 50):
        saida.append({"id": c["id"], "motor": c["motor"], "criada": c.get("criada"), "primeira": c["turnos"][0]["voce"][:120],
                      "trabalhando": _vivo(c["turnos"][-1]), "video": (arq.parent / SAIDA).is_file()})
    return saida


def video(cid: str) -> Path:
    return _pasta(cid) / SAIDA
