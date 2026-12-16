# PANDORA (versão gratuita) - Copyright (C) 2026 Suavi
# SPDX-License-Identifier: LicenseRef-PANDORA-Gratuito
"""Cena de foto, de filmagem e de animação pelos filtros do FFmpeg (modo PC fraco, no processador): a cola entre o render e
gpu/filtros_cena.py.

O FFmpeg faz o que é só "a imagem com uma câmera e uma cor fixa" (movimento, cor por tabela, vinheta, grão) e entrega quadros NV12
prontos por um cano. O laço do render continua sendo quem grava: o quadro simples vai direto aos gravadores (com a faixa da
legenda composta nos bytes), o quadro de transição, de fade, do fim ou com motion por cima da filmagem passa pelo acabamento de
hoje (`fechar`) e o que o FFmpeg não sabe fazer (coreografia entrando, motion por cima da foto, borrão) sai inteiro pelo caminho
de hoje (`foto`). A animação do motor HTML só troca de formato, sem cor nem câmera.

Este arquivo roda dentro do render_gpu.py (executado como __main__): por isso não importa o render, recebe o módulo (`R`)."""
from __future__ import annotations

import copy
import errno
import glob
import json
import os
import queue
import subprocess
import sys
import threading

import numpy as np
import torch
import torch.nn.functional as F

import filtros_cena as fc

LADO_TABELA = 33
# A chave única da FILMAGEM (a animação não depende dela): PANDORA_RENDER_FILTROS_VIDEO=0 a devolve ao caminho de sempre.
# Ligada por medida (10 cenas de 4 s, processador em 4 threads): 3,5 a 4,2 vezes mais rápida que o caminho de sempre, com a
# imagem a 39 dB ou mais dele; as duas diferenças que sobram são dele (1 quadro de atraso em vídeo de 60 fps e o nível de
# luz do vídeo de faixa completa).
# shortcut: se o FFmpeg cair no meio de uma cena com vídeo mais curto que ela, a retomada lê de inicio + feitos/FPS sem dar
# a volta no arquivo (salto de imagem naquela cena); dar a volta pela duração do arquivo se alguém vir isso.
FILMAGEM_PELOS_FILTROS = os.environ.get("PANDORA_RENDER_FILTROS_VIDEO") != "0"
MAX_ESPERA_S = 300  # sem nenhum quadro do FFmpeg por tanto tempo, ele travou
_TABELAS: dict = {}  # texto do .cube por conteúdo da cor: várias cenas usam a mesma
_MASCARAS: dict = {}  # bytes da máscara da vinheta por (força, tamanho)
SUFIXOS = (".foto.raw", ".vig.raw", ".lut.cube", ".graf.txt", ".ff.log")  # temporários ao lado da cena


class _Parou(Exception):
    """O FFmpeg ou a composição dele falhou: a cena segue pelo caminho normal a partir do quadro atual."""


def _fatal(e: Exception) -> bool:
    """Falta de memória ou de disco: o render de hoje trata como fatal, então não vira "segue pelo caminho normal"."""
    return (isinstance(e, MemoryError) or getattr(e, "errno", None) == errno.ENOSPC or getattr(e, "winerror", None) == 112
            or "out of memory" in str(e).lower())


def _fora(c: dict, motivo: str) -> None:
    print(f"cena {c['n']}: render por filtros não serve ({motivo}); a cena segue pelo caminho normal", file=sys.stderr, flush=True)


def _threads() -> int:
    return int(os.environ.get("PANDORA_THREADS") or 4)


def _cantos_por_quadro(thetas, ws: int, hs: int, W: int, H: int) -> list:
    """Os cantos do perspective de cada quadro; o quadro sem câmera (None: o render faz sozinho) repete o vizinho, a curva fica lisa."""
    lista, recente = [], next((t for t in thetas if t), None)
    for t in thetas:
        recente = t or recente
        lista.append(fc.cantos([v for linha in recente for v in linha], ws, hs, W, H))
    return lista


def _neutra(g: dict) -> bool:
    return (g.get("contraste", 1.0) == 1.0 and g.get("brilho", 0.0) == 0.0 and g.get("saturacao", 1.0) == 1.0
            and not g.get("sepia") and not any(g.get("balanco") or ()))


def _tabela(R, grade) -> str:
    """O .cube da cor da Grade (sem vinheta e sem grão, que o grafo faz à parte), com a própria função de cor de hoje."""
    g = grade.g
    chave = json.dumps({k: g.get(k) for k in ("contraste", "brilho", "saturacao", "sepia", "balanco")}, sort_keys=True)
    if chave not in _TABELAS:
        lisa = copy.copy(grade)
        lisa.g = {**g, "vinheta": 0.0, "grao": 0.0}
        lisa.vinheta = torch.ones(1, 1, 1, device=R.DEV)
        pontos = torch.tensor(fc.grade_neutra(LADO_TABELA), device=R.DEV).T[:, None, :]  # (3, 1, n^3)
        _TABELAS[chave] = fc.cubo(lisa(pontos)[:, 0, :].T.tolist())
    return _TABELAS[chave]


def _mascara(R, grade) -> bytes:
    """A vinheta da Grade em 8 bits, cinza rgb24 do tamanho do vídeo."""
    chave = (grade.g.get("vinheta"), R.W, R.H)
    if chave not in _MASCARAS:
        m = (grade.vinheta[0].clamp(0, 1) * 255).round().byte().cpu().numpy()
        _MASCARAS[chave] = np.repeat(m[:, :, None], 3, axis=2).tobytes()
    return _MASCARAS[chave]


def planejar(R, job, c, ed, grade, leg, base, enc, src, coreo, foco, cx_q, mov, ff, tem_avatar):
    """Decide se a cena de foto vai pelos filtros. Devolve (plano, src): sem plano (None) a cena segue como sempre e `src` não
    muda; com plano, `src` já vem reduzido (se a foto era grande demais) e vale também para os quadros que ficam com o render."""
    if R.DEV != "cpu" or os.environ.get("PANDORA_RENDER_FILTROS") == "0":
        return None, src
    g = ed.grade if ed and ed.grade else grade
    cor = ed.cor if ed and ed.grade else job["grade"]
    ok, motivo = fc.serve(c, cor, bool(ed and (ed.cartao or ed.moldura)), tem_avatar)
    n, f0, W, H = c["quadros"], c["f0"], R.W, R.H
    movimento = (job.get("acabamento") or {}).get("movimento", True)
    thetas, extra = [], []
    if ok:
        for q in range(n):
            if coreo:
                zoom = coreo.cheia(q)
                if zoom is None:
                    extra.append(q)
                thetas.append(None if zoom is None else R.theta_vista(zoom, 0.0, 0.0, 0.0, W, H))
            elif ed:
                z, cx, cy, rot, vel = ed.pose(c["n"], q, n, foco, True, cx_q)
                if abs(vel) > 0.01:
                    extra.append(q)
                thetas.append(R.theta_vista(z, cx, cy, rot, W, H))
            else:
                thetas.append(R.theta_foto(mov, q / max(1, n - 1) if movimento else 0.5))
        pos, antes, motivo = fc.especiais(n, f0, job.get("total_quadros") or 0, ff, bool(ed), ed.trans_q if ed else 0, c, extra)
    if motivo:
        _fora(c, motivo)
        return None, src
    alvo = (int(H * 1.25), int(W * 1.25))
    if src.shape[1] > alvo[0] or src.shape[2] > alvo[1]:  # o FFmpeg não precisa de foto de 10 megapixels por quadro
        src = F.interpolate(src[None], size=alvo, mode="bicubic", antialias=True, align_corners=False)[0].clamp(0, 1)
        if coreo:
            coreo.src = src
    return _Plano(R, job, c, g, leg, base, enc, src, thetas, pos, antes), src


def planejar_video(R, job, c, ed, grade, leg, base, enc, ff, tem_avatar):
    """Como `planejar`, para a cena de filmagem e a de animação do motor HTML (meio "video"). Devolve o plano ou None (a cena
    segue como sempre). O FFmpeg lê o vídeo, escala, aplica câmera e cor e entrega NV12; o motion por cima, a transição, o
    fade e o último quadro continuam pelo acabamento de hoje."""
    html = bool(c.get("html"))
    if R.DEV != "cpu" or os.environ.get("PANDORA_RENDER_FILTROS") == "0" or not (html or FILMAGEM_PELOS_FILTROS):
        return None
    W, H, n, ffmpeg, arquivo = R.W, R.H, c["quadros"], job["ffmpeg"], c["arquivo"]
    g = ed.grade if ed and ed.grade else grade
    cor = ed.cor if ed and ed.grade else job["grade"]
    ok, motivo = fc.serve(c, cor, bool(ed and (ed.cartao or ed.moldura)), tem_avatar, html=html)
    if not ok:
        return _fora(c, motivo)
    if not (tam := R.tamanho_video(ffmpeg, arquivo)):
        return _fora(c, "tamanho")  # o caminho de sempre mostra o erro de leitura do arquivo
    if html and abs(tam[0] / tam[1] - W / H) > 0.05:
        return _fora(c, "proporcao")  # a animação 16:9 num vídeo 9:16 leva o fundo borrado do render
    caixa = None if html else c.get("caixa")
    cx_q = R.caixa_saida_video(ffmpeg, arquivo, caixa) if caixa else None
    janela = fc.janela_video(*tam, W, H, (lambda a, b: R.corte(a, b, caixa)) if caixa else None)
    thetas = []
    if ed and not html:  # a câmera "parado" da filmagem, com as cabeças dentro do quadro
        foco = ((cx_q[0] + cx_q[2]) / 2, (cx_q[1] + cx_q[3]) / 2) if cx_q else (0.5, 0.5)
        thetas = [R.theta_vista(*ed.pose(c["n"], q, n, foco, False, cx_q)[:4], W, H) for q in range(n)]
        if not all(fc.dentro(cn, W, H) for cn in _cantos_por_quadro(thetas, W, H, W, H)):
            return _fora(c, "borda")
    pos, _, motivo = fc.especiais(n, c["f0"], job.get("total_quadros") or 0, ff, bool(ed), ed.trans_q if ed else 0, c, sobre_em_pos=True)
    if motivo:
        return _fora(c, motivo)
    return _PlanoVideo(R, job, c, None if html else g, leg, base, enc, thetas, pos, (*tam, *janela), cx_q)


class _Plano:
    def __init__(self, R, job, c, grade, leg, base, enc, src, thetas, pos, antes):
        self.R, self.job, self.c, self.grade, self.leg, self.base, self.enc, self.src = R, job, c, grade, leg, base, enc, src
        self.pos, self.antes, self.thetas = pos, antes, thetas
        self.hs, self.ws = src.shape[1:] if src is not None else (R.H, R.W)  # o tamanho da imagem que o perspective recebe
        self.usados = 0  # quadros que vieram do FFmpeg
        self.lims = fc.limiares(leg.pal) if getattr(leg, "cfg", None) and leg.modo != "nenhuma" and leg.pal else None
        self._faixa = (None, None)  # (estado, faixa): o tempo só anda para frente, basta guardar a última
        self._temp: list[str] = []
        self.p = None
        self._log = ""
        self._log_aberto = None
        self.fila: queue.Queue = queue.Queue(maxsize=6)

    # ---- o FFmpeg ----
    def _arquivo(self, sufixo: str, dados: bytes | str) -> str:
        nome = self.c["destino"] + sufixo
        self._temp.append(nome)
        with open(nome, "wb") as f:
            f.write(dados if isinstance(dados, bytes) else dados.encode("utf-8"))
        return nome

    def _montar(self) -> None:
        R, c, g = self.R, self.c, self.grade
        W, H = R.W, R.H
        pasta = os.path.dirname(os.path.abspath(c["destino"]))
        for velho in SUFIXOS:  # sobras de uma execução encerrada à força
            for nome in glob.glob(os.path.join(glob.escape(pasta), "*" + velho)):
                try:
                    os.remove(nome)
                except OSError:
                    pass
        exprs = None  # sem câmera (animação, ou filmagem sem pacote): o perspective nem entra no grafo
        if self.thetas:
            lista = _cantos_por_quadro(self.thetas, self.ws, self.hs, W, H)
            exprs = [fc.rampas([cn[k] for cn in lista]) for k in range(8)]
        lut = self._arquivo(".lut.cube", _tabela(R, g)) if g is not None and not _neutra(g.g) else None
        vig = self._arquivo(".vig.raw", _mascara(R, g)) if g is not None and g.g.get("vinheta") else None
        args = self._argumentos(exprs, lut, vig)
        self._log = self._arquivo(".ff.log", b"")
        self._log_aberto = open(self._log, "wb")
        self.p = subprocess.Popen(args, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=self._log_aberto, cwd=pasta)
        self.hilo = threading.Thread(target=self._ler_cano, args=(W * H * 3 // 2,), daemon=True)
        self.hilo.start()

    def _argumentos(self, exprs, lut, vig) -> list:
        """A foto preparada vai por um arquivo cru e o grafo por outro."""
        R, c, g = self.R, self.c, self.grade
        foto = (self.src.clamp(0, 1) * 255).round().byte().permute(1, 2, 0).contiguous().cpu().numpy().tobytes()
        arq_foto = self._arquivo(".foto.raw", foto)
        # o .cube vai pelo nome, sem pasta: o caminho do usuário (aspas, dois-pontos) quebraria o grafo; o FFmpeg roda na pasta dele
        graf = fc.grafo(self.ws, self.hs, R.W, R.H, exprs, os.path.basename(lut) if lut else None, bool(vig), float(g.g.get("grao", 0.0)))
        arq_graf = self._arquivo(".graf.txt", graf)
        return fc.argumentos(self.job["ffmpeg"], arq_foto, arq_graf, c["quadros"], self.ws, self.hs, R.FPS, vig, R.W, R.H, _threads())

    def _ler_cano(self, tam: int) -> None:
        try:
            while len(b := self.p.stdout.read(tam)) == tam:
                self.fila.put(b)
        except (OSError, ValueError):  # o cano foi fechado por quem desistiu da cena
            pass
        finally:
            self.fila.put(None)

    def _proximo(self) -> bytes:
        try:
            b = self.fila.get(timeout=MAX_ESPERA_S)
        except queue.Empty:
            raise _Parou(f"o FFmpeg ficou {MAX_ESPERA_S} s sem entregar quadro") from None
        if b is None:
            raise _Parou("o FFmpeg acabou antes do fim: " + self._erro_do_ffmpeg())
        return b

    def _erro_do_ffmpeg(self) -> str:
        try:
            with open(self._log, "rb") as f:
                return f.read()[-400:].decode("utf-8", "replace").strip() or "sem mensagem"
        except OSError:
            return "sem mensagem"

    def _limpar(self) -> None:
        if self.p:
            self.p.kill()
            while self.hilo.is_alive():  # o leitor pode estar esperando lugar na fila
                try:
                    self.fila.get(timeout=0.1)
                except queue.Empty:
                    pass
            self.p.stdout.close()
            self.p.wait()
        if self._log_aberto:  # aberto antes de o FFmpeg existir: o Windows não apaga arquivo aberto
            self._log_aberto.close()
        for nome in self._temp:
            try:
                os.remove(nome)
            except OSError:
                pass

    # ---- a faixa da legenda ----
    def _desenhar(self, t: float):
        """A legenda de hoje em dois quadros (preto e branco): como ela só compõe "por cima", o preto dá a cor já multiplicada e
        a diferença do branco dá o alfa. Devolve as contas por linha da faixa tocada, já em luz e cor (as do nv12_gpu)."""
        R = self.R
        preto = torch.zeros(3, R.H, R.W, device=R.DEV)
        if not self.leg.aplicar(preto, t):
            return None
        branco = torch.ones(3, R.H, R.W, device=R.DEV)
        self.leg.aplicar(branco, t)
        alfa = 1 - (branco - preto).mean(0)
        linhas = ((alfa != 0) | (preto != 0).any(0)).any(1).nonzero()
        if not len(linhas):
            return None
        y0, y1 = int(linhas[0]) // 2 * 2, min(R.H, (int(linhas[-1]) + 2) // 2 * 2)
        a, cor = alfa[y0:y1], preto[:, y0:y1]
        def soma(k, base, escala):
            return fc.soma_canal(k, base, escala, a, *cor)

        def meia(m):  # a cor (U e V) tem metade da resolução, como no nv12_gpu
            return F.avg_pool2d(m[None, None], 2)[0, 0]
        luz = soma(fc.K_Y, fc.LUZ_BASE, fc.LUZ_ESCALA)
        uv_mul = np.repeat(1 - meia(a).numpy(), 2, axis=1)
        uv_soma = torch.stack([meia(soma(fc.K_CB, fc.COR_BASE, fc.COR_ESCALA)), meia(soma(fc.K_CR, fc.COR_BASE, fc.COR_ESCALA))], -1).flatten(1).numpy()
        return y0, y1, (1 - a).numpy(), luz.numpy(), uv_mul, uv_soma

    def _com_legenda(self, buf: bytes, t: float):
        """O quadro final: a legenda composta na faixa dos bytes NV12 (o mesmo desenho de hoje); sem legenda, os mesmos bytes."""
        if self.lims is None:
            return buf
        estado = fc.chave_estado(self.lims, t)
        if self._faixa[0] != estado:
            self._faixa = (estado, self._desenhar(t))
        if self._faixa[1] is None:
            return buf
        y0, y1, y_mul, y_soma, uv_mul, uv_soma = self._faixa[1]
        W, H = self.R.W, self.R.H
        saida = bytearray(buf)
        a = np.frombuffer(saida, np.uint8)
        luz, cor = a[:W * H].reshape(H, W)[y0:y1], a[W * H:].reshape(H // 2, W)[y0 // 2:y1 // 2]
        luz[:] = np.clip(luz * y_mul + y_soma + 0.5, 0, 255)
        cor[:] = np.clip(cor * uv_mul + uv_soma + 0.5, 0, 255)
        return saida

    # ---- o laço ----
    def gravar(self, foto, fechar, sobre=None) -> int:
        """Grava os quadros que o FFmpeg entrega e devolve quantos já estão gravados (o laço de hoje segue dali). Se o FFmpeg ou a
        composição falhar, avisa em stderr, encerra o FFmpeg e devolve o quadro em que parou: nunca deixa a cena pela metade.
        `sobre(rgb, q, cx_q)`: o motion por cima da filmagem, posto nos quadros de `pos` antes do acabamento."""
        c, R, q = self.c, self.R, 0
        try:
            try:
                self._montar()
            except Exception as e:  # noqa: BLE001  qualquer falha ao montar: nada foi gravado ainda
                if _fatal(e):
                    raise
                self._avisar(0, e)
                return 0
            for q in range(c["quadros"]):
                try:
                    buf = self._proximo()
                    final = buf if q in self.pos or q in self.antes else self._com_legenda(buf, (c["f0"] + q) / R.FPS)
                except Exception as e:  # noqa: BLE001  só o que é do FFmpeg ou da faixa; erro dos gravadores sobe como sempre
                    if _fatal(e):
                        raise
                    self._avisar(q, e)
                    return q
                if q in self.antes:
                    fechar(foto(q), q)
                    continue
                if q in self.pos:
                    rgb = R.nv12_para_rgb(buf, R.W, R.H)
                    fechar(sobre(rgb, q, self.cx_q) if sobre else rgb, q)
                else:
                    if self.base:
                        self.base.fila.put(buf)
                    self.enc.fila.put(final)
                self.usados += 1
            self._terminou()
            return c["quadros"]
        finally:
            self._limpar()

    def _terminou(self) -> None:
        """Chamado quando o FFmpeg entregou todos os quadros, ainda antes de `_limpar` apagar o registro dele."""

    def _avisar(self, q: int, erro: Exception) -> None:
        print(f"cena {self.c['n']}: render por filtros parou no quadro {q} ({type(erro).__name__}: {str(erro)[:300]}); "
              "o resto da cena segue pelo caminho normal", file=sys.stderr, flush=True)


class _PlanoVideo(_Plano):
    """A cena de vídeo: o FFmpeg lê o arquivo (em vez de uma foto crua). `geo` = (w, h, nw, nh, x0, y0) do arquivo e da janela;
    `grade` None na animação (sem cor); `cx_q` é a caixa das cabeças no quadro, que o motion por cima precisa para se desviar."""

    def __init__(self, R, job, c, grade, leg, base, enc, thetas, pos, geo, cx_q):
        super().__init__(R, job, c, grade, leg, base, enc, None, thetas, pos, frozenset())
        self.geo, self.cx_q = geo, cx_q

    def _argumentos(self, exprs, lut, vig) -> list:
        R, c, g = self.R, self.c, self.grade
        w, h, *janela = self.geo
        grao = float(g.g.get("grao", 0.0)) if g is not None else 0.0
        graf = fc.grafo_video(w, h, R.W, R.H, tuple(janela), exprs, os.path.basename(lut) if lut else None, bool(vig), grao, R.FPS)
        return fc.argumentos_video(self.job["ffmpeg"], c["arquivo"], c.get("inicio", 0.3), self._arquivo(".graf.txt", graf),
                                   c["quadros"], R.FPS, vig, R.W, R.H, _threads())

    def _terminou(self) -> None:
        """Se o FFmpeg acabou bem mas escreveu no registro (a placa que não decodificou, por exemplo), a mesma linha de aviso do
        render de hoje; com o FFmpeg falhando, `_avisar` já diz o que houve."""
        try:
            if self.p.wait(timeout=30) != 0:
                return
            with open(self._log, "rb") as f:
                texto = f.read()[-200:].decode("utf-8", "replace").strip()
        except (OSError, subprocess.TimeoutExpired):
            return
        if texto:
            print(json.dumps({"aviso_decodificador": {"arquivo": os.path.basename(self.c["arquivo"]), "erro": texto}}, ensure_ascii=False), flush=True)
