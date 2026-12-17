# PANDORA (versão gratuita) - Copyright (C) 2026 Suavi
# SPDX-License-Identifier: LicenseRef-PANDORA-Gratuito
"""Chat do Mini Painel de Shorts (pedido de 16/12/2026): a IA programadora da própria pessoa (Claude Code, Codex, Antigravity
ou OpenCode, no plano dela) roda escondida na cópia do motor e segue o manual dele; a tela mostra só a conversa.

Cada conversa mora em mini_painel/conversas/<id>/: conversa.json (o que a pessoa disse em cada turno e o processo do
turno) e turno_<n>.jsonl (a saída da IA, gravada direto em arquivo). A tela relê esses arquivos a cada consulta, então
fechar e abrir o PANDORA no meio de um turno não perde nada. O motor é copiado para mini_painel/motores/<id>/ na
primeira conversa (a pasta do programa fica limpa para a atualização) e a IA trabalha nessa cópia. Um estilo que a pessoa
importou (producao/mini_estilos.py, 1.2.1) também conversa, a partir da pasta dele em mini_painel/estilos/.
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
IAS = {"claude": "Claude Code", "codex": "Codex", "antigravity": "Antigravity", "opencode": "OpenCode"}
SAIDA = "video_final.mp4"
IMAGEM = (".png", ".jpg", ".jpeg", ".webp")  # o que o chat mostra quando a IA escreve o caminho sozinho numa linha
TRAVA = threading.Lock()
SEM_API = ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "OPENAI_API_KEY", "CODEX_API_KEY")  # com elas a IA cobraria na API
# vale também para o OpenCode: ele usa o login próprio, mas pega essas chaves do ambiente quando elas existem e cobraria na API
OCUPADA = ("A sua IA dos Shorts ainda está trabalhando em outra conversa ou no teste de um estilo. Espere ela terminar "
           "ou pare ela (Parar a IA, na conversa, ou Parar o teste, na aba Estilos).")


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


def pasta_do_motor(motor: str) -> Path:
    """Onde a IA trabalha: a cópia do motor fixo ou a pasta do estilo que a pessoa importou (só a da pasta de dados)."""
    if motor in MOTORES:
        return DADOS / "motores" / motor
    from .mini_estilos import pasta_da_skill  # aqui dentro: o estilo usa este módulo para o quadro de teste
    return pasta_da_skill(motor)


def _pasta(cid: str) -> Path:
    if not re.fullmatch(r"\d{8}-\d{6}-[a-z0-9\-]+", cid or "") or not (DADOS / "conversas" / cid / "conversa.json").is_file():
        raise ErroConversa("Conversa não encontrada.")
    return DADOS / "conversas" / cid


def _gravar(pasta: Path, c: dict) -> None:
    tmp = pasta / "conversa.json.tmp"
    with open(tmp, "w", encoding="utf-8") as f:  # no disco antes da troca: a queda de luz não deixa o arquivo vazio
        f.write(json.dumps(c, ensure_ascii=False, indent=1))
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, pasta / "conversa.json")


def vivo(turno: dict) -> bool:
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
    """A linha de comando de um turno; o texto vai pela entrada padrão (Claude e Codex) ou no fim (agy e OpenCode, que são .exe)."""
    if ia == "claude":
        return [exe, "-p", "--output-format", "stream-json", "--verbose", "--permission-mode", "acceptEdits",
                "--allowedTools", "Bash", "Read", "Write", "Edit", "Glob", "Grep", "WebFetch", "WebSearch",
                *(["--resume", sessao] if sessao else [])]
    if ia == "codex":
        base = [exe, "exec", "--json", "--skip-git-repo-check", "--ignore-user-config", "-s", "danger-full-access"]
        return base + (["resume", sessao, "-"] if sessao else ["-"])
    if ia == "opencode":  # --auto aprova sozinho o que não foi proibido (editar arquivos e rodar comandos); sem -m, o padrão dele
        return [exe, "run", "--format", "json", "--auto", "--title", "PANDORA · Shorts", *(["-s", sessao] if sessao else []),
                *(["-m", cfg()["opencode_modelo"]] if cfg().get("opencode_modelo") else [])]
    return [exe, "--output-format", "stream-json", "--mode", "accept-edits", "--dangerously-skip-permissions",
            *(["--conversation", sessao] if sessao else []), "-p"]


def abrir_ia(ia: str, sessao: str | None, cwd: Path, base: Path, enviado: str) -> dict:
    """Roda a IA escondida em cwd com o texto enviado; a saída vai para <base>.jsonl e <base>.err, e o vídeo (se sair)
    para a pasta de base. Devolve {pid, criado}, o que vivo() confere."""
    cmd = comando(ia, programa(ia), sessao)
    pela_entrada = ia in ("claude", "codex")
    if not pela_entrada:
        # texto que começa com "-" viraria opção do programa: o espaço na frente deixa ele ser só a mensagem
        cmd.append(" " + enviado if enviado.startswith("-") else enviado)  # o maior texto (4000 da conversa ou o pedido de abertura) fica longe dos 32 mil da linha do Windows
    with open(f"{base}.jsonl", "wb") as saida, open(f"{base}.err", "wb") as erros:
        p = subprocess.Popen(cmd, cwd=cwd, env={**_ambiente(base.parent), "PWD": str(cwd)},  # o OpenCode grava no PWD, não no cwd (17/12)
                             stdin=subprocess.PIPE if pela_entrada else subprocess.DEVNULL,
                             stdout=saida, stderr=erros, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    if pela_entrada:
        p.stdin.write(enviado.encode("utf-8"))
        p.stdin.close()
    import psutil
    return {"pid": p.pid, "criado": psutil.Process(p.pid).create_time()}


def _abrir_turno(pasta: Path, c: dict, enviado: str) -> None:
    motor = instalar_motor(c["motor"]) if c["motor"] in MOTORES else pasta_do_motor(c["motor"])
    if not motor.is_dir():
        raise ErroConversa("Este estilo foi tirado do PANDORA. Para usar ele de novo, importe o ZIP e comece uma conversa "
                          "nova com ele.")
    n = len(c["turnos"]) - 1  # o turno que acabou de entrar na lista
    c["turnos"][-1].update(abrir_ia(c["ia"], c.get("sessao"), motor, pasta / f"turno_{n}", enviado))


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


def rodando_outra(menos: str | None = None) -> str | None:
    """Uma IA do Mini Painel por vez (conversa ou quadro de teste de estilo): no PC de 8 GB duas renderizando juntas
    travam tudo."""
    for arq, c in _conversas():
        if arq.parent.name != menos and vivo(c["turnos"][-1]):
            return arq.parent.name
    from .mini_estilos import testando
    return testando()


def abertos(*motores: Path) -> list:
    """Os processos que rodam a partir das cópias destes motores: a IA e o que ela abriu (servidor de prévia, Gradle,
    navegador do Flow). Vale também depois que o turno acabou, quando a IA já não é mais a mãe deles."""
    import psutil
    alvos = [re.compile(re.escape(os.path.normcase(str(m.resolve()))) + r"(?=[\\/\"'\s]|$)") for m in motores]
    achados = []
    for p in psutil.process_iter(["cmdline", "cwd"]):
        texto = os.path.normcase(" ".join(p.info["cmdline"] or []) + "\n" + (p.info["cwd"] or ""))
        if p.pid != os.getpid() and any(a.search(texto) for a in alvos):
            achados.append(p)
    return achados


def fechar(processos) -> None:
    import psutil
    for p in processos:
        try:
            p.kill()
        except psutil.Error:
            pass
    psutil.wait_procs(processos, timeout=5)  # o Windows só solta a pasta quando o processo sai de fato (Tirar o estilo)


def nova(motor: str, ideia: str = "") -> dict:
    from .mini_estilos import pronto
    if motor not in MOTORES and not pronto(motor):
        raise ErroConversa("Este motor não existe nesta versão do PANDORA (nem como estilo importado que passou no teste).")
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
    with TRAVA:  # a conferência e a abertura juntas: o clique duplo não abre duas IAs
        if rodando_outra():
            raise ErroConversa(OCUPADA)
        fechar(abertos(DADOS / "motores", DADOS / "estilos"))  # o que a conversa ou o teste anterior deixou aberto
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
    with TRAVA:
        c = ler_json(pasta / "conversa.json", {})
        if vivo(c["turnos"][-1]):
            raise ErroConversa("A IA ainda está trabalhando. Espere a resposta dela ou toque em Parar.")
        if rodando_outra(cid):
            raise ErroConversa(OCUPADA)
        c["sessao"] = c.get("sessao") or ler_turno(c["ia"], ler_texto(pasta / "turno_0.jsonl"))["sessao"]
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
    rodando = vivo(t)
    if rodando:
        try:
            raiz = psutil.Process(int(t["pid"]))
            fechar(raiz.children(recursive=True) + [raiz])  # o render e o navegador que a IA abriu param junto
        except psutil.Error:
            pass
    fechar(abertos(pasta_do_motor(c["motor"])))  # e o que ficou aberto de turnos anteriores
    if rodando:
        t["parado"] = True
        with TRAVA:
            _gravar(pasta, c)
    return {"ok": True}


def ler_texto(arq: Path) -> str:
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
    return pasta_do_motor(c["motor"]), str(rel)


def ler(cid: str) -> dict:
    """A conversa como a tela mostra: as mensagens dos dois lados, o estado e o vídeo, se já saiu."""
    pasta = _pasta(cid)
    c = ler_json(pasta / "conversa.json", {})
    msgs, estado, atividade = [], "esperando", None
    motor = pasta_do_motor(c["motor"])
    for n, t in enumerate(c["turnos"]):
        msgs.append({"de": "voce", "texto": t["voce"]})
        lido = ler_turno(c["ia"], ler_texto(pasta / f"turno_{n}.jsonl"))
        msgs += [_mensagem_da_ia(m, motor) for m in lido["mensagens"]]
        if n == len(c["turnos"]) - 1 and vivo(t):
            estado, atividade = "trabalhando", lido["atividade"]
        elif t.get("parado"):
            msgs.append({"de": "pandora", "texto": "Você parou a IA aqui. Mande uma mensagem para ela continuar."})
        elif lido["erro"] or not lido["fim"]:
            motivo = lido["erro"] or ler_texto(pasta / f"turno_{n}.err").strip()[-300:] or "a IA fechou sem responder"
            msgs.append({"de": "pandora", "texto": f"{IAS[c['ia']]} parou: {motivo}"})
    video = (pasta / SAIDA).is_file()
    if video and estado != "trabalhando":
        estado = "pronto"
    return {"id": c["id"], "motor": c["motor"], "ia": c["ia"], "criada": c["criada"], "estado": estado, "atividade": atividade,
            "mensagens": msgs, "video": video}


def ias() -> list[dict]:
    """As IAs dos Shorts que o PANDORA conhece, com instalada e o motivo quando falta."""
    saida = []
    for ia, nome in IAS.items():
        try:
            programa(ia)
            saida.append({"id": ia, "nome": nome, "instalada": True, "motivo": ""})
        except ErroConversa as e:
            saida.append({"id": ia, "nome": nome, "instalada": False, "motivo": str(e)})
    return saida


def painel() -> dict:
    """O que a tela do Mini Painel mostra de uma vez: os motores fixos, os estilos importados, a IA dos Shorts
    escolhida, as IAs que dá para escolher e as conversas."""
    from .mini_estilos import listar as estilos  # mini_estilos importa este módulo
    return {"motores": [{"id": k, **v} for k, v in MOTORES.items()], "estilos": estilos(), "ia": ia_escolhida(),
            "ias": ias(), "conversas": listar()}


def listar() -> list[dict]:
    """As conversas, a mais nova primeiro, só com o que a lista mostra."""
    saida = []
    for arq, c in itertools.islice(_conversas(), 50):
        saida.append({"id": c["id"], "motor": c["motor"], "criada": c.get("criada"), "primeira": c["turnos"][0]["voce"][:120],
                      "trabalhando": vivo(c["turnos"][-1]), "video": (arq.parent / SAIDA).is_file()})
    return saida


def video(cid: str) -> Path:
    return _pasta(cid) / SAIDA
