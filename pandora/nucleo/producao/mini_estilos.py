# PANDORA (versão gratuita) - Copyright (C) 2026 Suavi
# SPDX-License-Identifier: LicenseRef-PANDORA-Gratuito
"""Estilos importados do Mini Painel de Shorts (pedido de 16/12/2026, versão 1.2.1): a pessoa zipa a pasta inteira de uma
skill (com o SKILL.md), importa, e a IA dos Shorts dela segue o SKILL.md e faz 1 quadro de teste. Com o quadro pronto, o
estilo aparece na aba Estilos com a miniatura e vira opção do chat, ao lado dos 3 motores fixos. Só no Mini Painel.

Trava no código, importação livre: o estilo mora só na pasta de dados da pessoa (mini_painel/estilos/<id>/, fora do git),
nunca em mini_motores/ nem no repositório, e a conferência dos motores fixos (ferramentas/auditar_separacao.py) continua
valendo para o código. Cada estilo: estilo.json (nome, descrição e o estado do teste), teste.jsonl e teste.err (o que a
IA escreveu no teste), miniatura.png (o quadro aprovado) e skill/ (a pasta da skill, onde a IA trabalha, com o
PANDORA.md das regras da casa). O estado do teste é relido a cada consulta, como as conversas: fechar o PANDORA no meio
não perde nada.
"""
from __future__ import annotations

import os
import re
import shutil
import stat
import time
import uuid
from pathlib import Path

from ..motion.importar_estilo import LIM_ZIP, caminho_seguro, extrair_zip
from ..util import gravar_json, ler_json, slug
from . import mini_conversa as mc
from .mini_leitura import ler_turno
from .motores_mini import MOTORES

ID_OK = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
QUADRO = "quadro_teste.png"
MENOR = 200  # pixels: um quadro menor que isso não mostra estilo nenhum (a IA gravou uma imagem qualquer)
LIMITE = 30 * 60  # segundos: o teste que passa disso é parado (a IA travou ou o estilo não cabe neste PC)
REGRAS = Path(__file__).with_name("mini_estilo_pandora.md")
PRECISA = ("A sua IA dos Shorts e o que o SKILL.md deste estilo pedir. Veio de fora do PANDORA: a IA segue o que ele "
           "mandar, inclusive rodar programas.")
TESTE = ("Este estilo acabou de ser importado no PANDORA. Leia primeiro o PANDORA.md (ele manda sobre os outros manuais), "
         "depois o SKILL.md, e faça só 1 quadro de teste: uma imagem em pé (9:16, 1080 x 1920) que mostre como fica um "
         f"Short neste estilo, com um tema simples que você escolher. Grave a imagem como {QUADRO} nesta pasta, em PNG. "
         "Sem vídeo e sem narração, e não pergunte nada: ninguém vai responder agora (neste teste valem estas regras, e não "
         "as de projetos/<id> e de perguntar do PANDORA.md). Se não der para fazer o quadro "
         "neste PC, não grave a imagem e diga o motivo numa frase simples, em português.")


def _raiz() -> Path:
    return mc.DADOS / "estilos"


def _apagar(pasta: Path) -> None:
    """Apaga a pasta inteira, também o arquivo só leitura (a IA pode ter feito git init ou clone dentro da skill). O que
    o Windows ainda prender fica para a próxima vez (listar tenta de novo)."""
    def soltar(funcao, caminho, _erro):
        os.chmod(caminho, stat.S_IWRITE)
        funcao(caminho)
    try:
        shutil.rmtree(pasta, onexc=soltar)
    except OSError:
        pass


def _curto(texto: str, n: int = 400) -> str:
    return texto if len(texto) <= n else texto[:n].rsplit(" ", 1)[0].rstrip(",;:") + "…"


def pasta_da_skill(eid: str) -> Path:
    """Onde a IA trabalha com este estilo (só dentro da pasta de dados); ErroConversa se o código não é de estilo."""
    if len(eid or "") > 40 or not ID_OK.fullmatch(eid or ""):
        raise mc.ErroConversa("Estilo não encontrado.")
    return _raiz() / eid / "skill"


def _pasta(eid: str) -> Path:
    pasta = pasta_da_skill(eid).parent
    if not (pasta / "estilo.json").is_file():
        raise mc.ErroConversa("Estilo não encontrado.")
    return pasta


def _estilos():
    """(pasta, estilo) de cada estilo importado; o estilo.json com defeito (queda de luz) fica de fora."""
    for arq in _raiz().glob("*/estilo.json"):
        try:
            e = ler_json(arq, {}) or {}
        except ValueError:
            continue
        if e.get("id") == arq.parent.name:
            yield arq.parent, e


def testando() -> str | None:
    """O estilo cujo quadro de teste ainda roda (uma IA do Mini Painel por vez). Só lê: mini_conversa chama com a TRAVA."""
    for pasta, e in _estilos():
        if e.get("estado") == "testando" and mc.vivo(e.get("teste") or {}):
            return pasta.name
    return None


def pronto(eid: str) -> bool:
    """O estilo existe e passou no quadro de teste: só então o chat começa com ele."""
    try:
        return (ler_json(_pasta(eid) / "estilo.json", {}) or {}).get("estado") == "pronto"
    except ValueError:
        return False


def _cabecalho(skill_md: Path) -> dict:
    """name e description do cabeçalho do SKILL.md (as linhas entre os dois ---), se ele tiver."""
    texto = skill_md.read_text(encoding="utf-8-sig", errors="replace")
    m = re.match(r"---[ \t]*\n(.*?)\n---", texto, re.S)
    linhas = (m.group(1) if m else "").splitlines()
    campos = {}
    for n, linha in enumerate(linhas):
        c = re.match(r"(name|description):[ \t]*(.*?)[ \t]*$", linha)
        if not c or c.group(1) in campos:
            continue
        valor = "" if re.fullmatch(r"[>|][+-]?", c.group(2)) else c.group(2)  # ">-" e "|": o texto vem embaixo
        for prox in linhas[n + 1:]:  # as linhas com recuo logo abaixo continuam o valor
            if prox.strip() and not prox[:1].isspace():
                break
            valor += " " + prox.strip()
        campos[c.group(1)] = " ".join(valor.split()).strip("'\"").strip()
    return campos


def _achar_skill(pasta: Path) -> Path:
    """O SKILL.md mais perto da raiz do ZIP (na raiz ou numa pasta): a pasta dele é a skill."""
    achados = [a for a in pasta.rglob("*") if a.name.lower() == "skill.md" and a.is_file()]
    if not achados:
        raise mc.ErroConversa("Não achei o SKILL.md no ZIP. Zipe a pasta inteira da skill, com o SKILL.md dentro dela.")
    raso = min(len(a.parts) for a in achados)
    primeiros = [a for a in achados if len(a.parts) == raso]
    if len(primeiros) > 1:
        raise mc.ErroConversa("O ZIP tem mais de uma skill (vários SKILL.md lado a lado). Zipe uma pasta de skill por vez.")
    return primeiros[0]


def _id_livre(nome: str) -> str:
    base = slug(nome, 36).strip("-") if re.search(r"[A-Za-z0-9]", nome) else "estilo"  # slug de nome sem letra latina daria "projeto"
    eid, n = base, 2
    while eid in MOTORES or (_raiz() / eid).exists() or any((mc.DADOS / "conversas").glob(f"*-{eid}/conversa.json")):
        eid, n = f"{base}-{n}", n + 1
    return eid


def importar(arquivo: Path, nome_zip: str = "") -> dict:
    """Abre o ZIP da skill com as travas do importador (tamanho, número de arquivos, nada que saia da pasta, sem atalho),
    guarda o estilo na pasta de dados e começa o quadro de teste. Devolve {id}. ValueError com o motivo para a tela."""
    ia = mc.ia_escolhida()
    if not ia:
        raise mc.ErroConversa("Escolha a sua IA dos Shorts em Conexões › IA dos Shorts antes de importar: é ela que faz o "
                              "quadro de teste.")
    mc.programa(ia)
    if mc.rodando_outra():
        raise mc.ErroConversa(mc.OCUPADA)
    tmp = _raiz() / f".importando-{uuid.uuid4().hex}"
    try:
        extrair_zip(arquivo, tmp, caminho_seguro)  # qualquer tipo de arquivo: a skill pode trazer scripts e modelos
        skill_md = _achar_skill(tmp)
        cab = _cabecalho(skill_md)
        nome = (cab.get("name") or (skill_md.parent.name if skill_md.parent != tmp else Path(nome_zip).stem) or "Estilo")[:60]
        with mc.TRAVA:
            eid = _id_livre(nome)
            pasta = _raiz() / eid
            pasta.mkdir(parents=True)
            try:
                shutil.move(str(skill_md.parent), str(pasta / "skill"))
                shutil.copyfile(REGRAS, pasta / "skill" / "PANDORA.md")  # as regras da casa vencem as da skill (o PANDORA.md dela, se tinha)
                gravar_json(pasta / "estilo.json", {"id": eid, "nome": nome, "descricao": _curto(cab.get("description") or ""),
                                                    "importado": time.strftime("%Y-%m-%d %H:%M:%S"), "estado": "novo"})
            except OSError as erro:
                shutil.rmtree(pasta, ignore_errors=True)
                raise mc.ErroConversa(f"Não consegui guardar o estilo na pasta de dados ({type(erro).__name__}).") from erro
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    try:
        testar(eid)
    except mc.ErroConversa:  # o estilo entrou; o cartão dele diz por que o teste não começou
        with mc.TRAVA:
            e = ler_json(pasta / "estilo.json", {})
            if e.get("estado") == "novo":  # outra IA começou no meio (o testar já grava o motivo quando a IA não abre)
                e.update(estado="falhou", motivo="O teste não começou porque a sua IA dos Shorts estava ocupada. "
                                                 "Clique em Testar de novo quando ela terminar.")
                gravar_json(pasta / "estilo.json", e)
        return {"id": eid, "aviso": "O estilo foi importado, mas o teste não começou: o motivo está no cartão dele."}
    return {"id": eid}


def receber(fluxo, tam: int, nome_zip: str) -> dict:
    """O ZIP que a tela enviou (corpo cru do pedido): gravado ao lado dos estilos, importado e sempre apagado."""
    if not 0 < tam <= LIM_ZIP:
        raise mc.ErroConversa("Escolha um ZIP de até 80 MB.")
    _raiz().mkdir(parents=True, exist_ok=True)
    zip_ = _raiz() / f".envio-{uuid.uuid4().hex}.zip"
    try:
        corpo = fluxo.read(tam)
        if len(corpo) != tam:
            raise mc.ErroConversa("O envio parou no meio. Tente de novo.")
        zip_.write_bytes(corpo)
        return importar(zip_, nome_zip)
    finally:
        zip_.unlink(missing_ok=True)


def testar(eid: str) -> dict:
    """Começa (ou recomeça) o quadro de teste: a IA dos Shorts segue o SKILL.md e grava 1 quadro na pasta da skill."""
    pasta = _pasta(eid)
    ia = mc.ia_escolhida()
    if not ia:
        raise mc.ErroConversa("Escolha a sua IA dos Shorts em Conexões › IA dos Shorts primeiro.")
    with mc.TRAVA:  # a mesma da conversa: a conferência e a abertura juntas, uma IA por vez
        if mc.rodando_outra():
            raise mc.ErroConversa(mc.OCUPADA)
        e = ler_json(pasta / "estilo.json", {})
        e.update(estado="falhou", motivo="O quadro de teste não começou: a IA dos Shorts não abriu.", ia=ia)  # se abrir_ia cair
        gravar_json(pasta / "estilo.json", e)
        (pasta / "skill" / QUADRO).unlink(missing_ok=True)
        (pasta / "miniatura.png").unlink(missing_ok=True)
        try:
            aberta = mc.abrir_ia(ia, None, pasta / "skill", pasta / "teste", TESTE)
        except OSError as erro:  # o motivo de verdade fica no cartão, e a tela recebe a mesma frase
            e["motivo"] = (f"O quadro de teste não começou: {mc.IAS.get(ia, 'a IA')} não abriu "
                           f"({erro.strerror or str(erro) or type(erro).__name__}).")
            gravar_json(pasta / "estilo.json", e)
            raise mc.ErroConversa(e["motivo"]) from erro
        e.update(estado="testando", motivo="", teste={"inicio": time.time(), **aberta})
        gravar_json(pasta / "estilo.json", e)
    return {"ok": True}


def parar(eid: str) -> dict:
    """Para o quadro de teste no meio (a IA e o que ela abriu na pasta do estilo); o estilo fica para Testar de novo."""
    pasta = _pasta(eid)
    with mc.TRAVA:
        e = ler_json(pasta / "estilo.json", {})
        if e.get("estado") != "testando":
            return {"ok": True}
        if not mc.vivo(e.get("teste") or {}):  # já tinha acabado: vale o que ela fez
            _fechar_teste(pasta, e)
            return {"ok": True}
        mc.fechar(mc.abertos(pasta / "skill"))
        e.update(estado="falhou", motivo="Você parou o teste. Clique em Testar de novo quando quiser.")
        gravar_json(pasta / "estilo.json", e)
    return {"ok": True}


def _imagem_boa(arq: Path) -> bool:
    from PIL import Image
    try:
        with Image.open(arq) as im:
            im.verify()
            return min(im.size) >= MENOR
    except (OSError, SyntaxError, ValueError):  # não existe, não é imagem ou está pela metade
        return False


def _fechar_teste(pasta: Path, e: dict) -> dict:
    """O teste que acabou: com o quadro, o estilo fica pronto; sem ele, o motivo em palavras vai para a tela."""
    t = e.get("teste") or {}
    if mc.vivo(t):
        if time.time() - float(t.get("inicio") or 0) < LIMITE:
            return e
        mc.fechar(mc.abertos(pasta / "skill"))
        e.update(estado="falhou", motivo="O teste passou de 30 minutos e foi parado. Clique em Testar de novo ou tire o estilo.")
    elif _imagem_boa(pasta / "skill" / QUADRO):
        shutil.copyfile(pasta / "skill" / QUADRO, pasta / "miniatura.png")
        e.update(estado="pronto", motivo="")
    else:
        lido = ler_turno(e["ia"], mc.ler_texto(pasta / "teste.jsonl"))
        motivo = ("a imagem saiu quebrada ou menor que 200 pixels" if (pasta / "skill" / QUADRO).is_file() else  # mesmo se ela disse "pronto"
                  lido["erro"] or (lido["mensagens"] or [""])[-1] or mc.ler_texto(pasta / "teste.err").strip()[-300:]
                  or "ela terminou sem gravar a imagem")
        e.update(estado="falhou", motivo=f"{mc.IAS.get(e['ia'], 'A IA')} não fez o quadro de teste: {motivo[:600]}")
    gravar_json(pasta / "estilo.json", e)
    return e


def listar() -> list[dict]:
    """Os estilos importados, o mais novo primeiro, com o estado do quadro de teste (fecha o teste que acabou)."""
    saida = []
    for velho in _raiz().glob(".tirando-*"):  # o que o Windows prendeu ao tirar um estilo
        _apagar(velho)
    with mc.TRAVA:
        for pasta, e in _estilos():
            if e.get("estado") == "testando":
                e = _fechar_teste(pasta, e)
            mini = pasta / "miniatura.png"
            saida.append({"id": e["id"], "nome": e.get("nome") or e["id"], "texto": e.get("descricao") or "", "precisa": PRECISA,
                          "estado": e.get("estado"), "motivo": e.get("motivo") or "", "importado": e.get("importado") or "",
                          "miniatura": int(mini.stat().st_mtime) if mini.is_file() else 0})
    return sorted(saida, key=lambda x: x["importado"], reverse=True)


def miniatura(eid: str) -> tuple[Path, str]:
    return _pasta(eid), "miniatura.png"


def tirar(eid: str) -> dict:
    """Apaga o estilo da pasta de dados (e para o teste dele, se estiver rodando). O ZIP da pessoa continua com ela; as
    conversas feitas com ele ficam na lista."""
    pasta = _pasta(eid)
    lixo = _raiz() / f".tirando-{uuid.uuid4().hex}"
    with mc.TRAVA:
        mc.fechar(mc.abertos(pasta))
        try:
            pasta.rename(lixo)
        except OSError as erro:
            raise mc.ErroConversa("Não consegui tirar o estilo: algum programa ainda está usando a pasta dele. Feche e "
                                  "tente de novo.") from erro
    _apagar(lixo)
    return {"ok": True}
