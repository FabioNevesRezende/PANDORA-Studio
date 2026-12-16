# PANDORA (versão gratuita) - Copyright (C) 2026 Suavi
# SPDX-License-Identifier: LicenseRef-PANDORA-Gratuito
"""Cena de foto, de filmagem e de animação pelos filtros do FFmpeg (modo PC fraco): as decisões e os textos, em Python puro (sem
torch, sem numpy e sem subprocesso, para os testes da venv principal importarem). Quem roda o FFmpeg e grava é gpu/render_filtros_gpu.py.

Convenções: `theta` são os 6 números da câmera no formato do affine_grid (linha 1: a, b, tx; linha 2: c, d, ty), com
align_corners=False; w x h é o tamanho do vídeo e ws x hs o da foto preparada; ponto de tela em pixels com índice inteiro."""
from __future__ import annotations

import math
import os
from bisect import bisect_right
from typing import Callable, Iterable, Sequence

# cor que a Grade do render sabe fazer (o resto da lista de efeitos do estilo exige o caminho normal)
CHAVES_DA_GRADE = frozenset({"contraste", "brilho", "saturacao", "sepia", "balanco", "vinheta", "grao", "envelhecido"})
MAX_ESPECIAIS = 0.6  # acima disso o caminho normal da cena inteira sai mais simples
FOLGA_LEGENDA = 0.05  # a legenda de um grupo some 0,05 s depois da última palavra


def serve(cena: dict, cor: dict, ed_cartao_moldura: bool, tem_avatar: bool, html: bool = False) -> tuple[bool, str]:
    """A cena (foto ou filmagem) cabe no caminho dos filtros? `cor` é a cor que o render aplica (a do estilo, ou a do canal sem
    pacote). Devolve (True, "") ou (False, motivo de uma palavra). `html`: animação do motor HTML, que não leva cor, câmera nem
    moldura, mas passa pelo acabamento de todo quadro (a poeira do estilo, por exemplo) e esse o FFmpeg não faz."""
    if html:
        if tem_avatar:
            return False, "avatar"
        return (False, "cor:poeira") if cor.get("poeira") else (True, "")
    if cena.get("camera"):
        return False, "camera"
    if cena.get("figura"):
        return False, "figura"
    if tem_avatar:
        return False, "avatar"
    if ed_cartao_moldura and cena.get("no_cartao", True):
        return False, "cartao"
    if cena.get("passado"):
        return False, "passado"
    if float(cena.get("cor_forca", 1.0)) != 1.0:
        return False, "cor_forca"
    for chave, valor in cor.items():
        if valor and chave not in CHAVES_DA_GRADE:
            return False, f"cor:{chave}"
    return True, ""


def especiais(n: int, f0: int, total: int, ff: int, tem_ed: bool, trans_q: int, cena: dict,
              antes_extra: Iterable[int] = (), sobre_em_pos: bool = False) -> tuple[frozenset, frozenset, str]:
    """Quadros que o FFmpeg não entrega sozinho. Devolve (pos, antes, motivo):
    - pos: o quadro do FFmpeg ainda passa pelo acabamento de hoje (transição, fade do vídeo, último quadro);
    - antes: o quadro vem inteiro do caminho de hoje (motion por cima da foto, mais o que o chamador souber: coreografia
      que ainda não chegou à tela cheia, borrão de movimento);
    - motivo: "" se cabe, "especiais" se passam de 60% da cena. Janelas por excesso: nunca a menos que o render de hoje.
    `sobre_em_pos`: na filmagem o motion por cima entra sobre o quadro que o FFmpeg já entregou (em `pos`), não no lugar dele."""
    antes = {q for q in antes_extra if 0 <= q < n}
    pos = set()
    for o in cena.get("sobre") or []:
        (pos if sobre_em_pos else antes).update(range(max(0, o["q0"]), min(n, o["q1"])))
    if tem_ed and cena.get("trans_in"):
        pos.update(range(min(n, trans_q)))
    if tem_ed and cena.get("trans_out"):
        pos.update(range(max(0, n - trans_q // 2), n))
    if ff and total:
        pos.update(q for q in range(n) if f0 + q < ff or f0 + q >= total - ff)
    if n and (tem_ed or cena.get("guardar_fim")):
        pos.add(n - 1)
    pos -= antes
    return frozenset(pos), frozenset(antes), "" if len(pos) + len(antes) <= MAX_ESPECIAIS * n else "especiais"


def cantos(theta: Sequence[float], ws: int, hs: int, w: int, h: int) -> tuple[float, ...]:
    """Os 4 cantos de origem do `perspective` (sense=source) para a câmera `theta`: devolve (x0, y0, x1, y1, x2, y2, x3, y3)
    = canto de cima à esquerda, de cima à direita, de baixo à esquerda e de baixo à direita, em pixels da foto ws x hs.
    O `perspective` entrega ws x hs e o pixel de saída (i, j) cai onde o grid_sample amostra o pixel (i, j) do vídeo w x h:
    depois do filtro, `crop=w:h:0:0` deixa só esse pedaço. Câmera neutra (1, 0, 0, 0, 1, 0) com ws=w, hs=h = foto inteira."""
    a, b, tx, c, d, ty = theta
    ax, bx = a * ws / w, b * ws / h  # quanto o ponto de origem anda por pixel de saída em i e em j
    ay, by = c * hs / w, d * hs / h
    x00 = ws / 2 * (a / w + b / h - a - b + tx + 1) - 0.5
    y00 = hs / 2 * (c / w + d / h - c - d + ty + 1) - 0.5
    return (x00, y00, x00 + ax * ws, y00 + ay * ws, x00 + bx * hs, y00 + by * hs, x00 + (ax * ws + bx * hs), y00 + (ay * ws + by * hs))


def _cabe(v: Sequence[float], i: int, j: int, tol: float) -> bool:
    """Todos os pontos entre i e j ficam a menos de `tol` da reta que liga v[i] a v[j]?"""
    m = (v[j] - v[i]) / (j - i)
    return all(abs(v[i] + m * (k - i) - v[k]) <= tol for k in range(i + 1, j))


def _num(x: float) -> str:
    return format(x, ".9g")


def rampas(valores: Sequence[float], tol: float = 0.02, primeiro: int = 1) -> str:
    """Expressão do FFmpeg em função de `on` que passa por `valores[q]` (um por quadro, q de 0) quando `on = q + primeiro`:
    reta por partes, exata nos nós e a menos de `tol` entre eles. O `on` do `perspective` do FFmpeg 7.1 vale 1 no primeiro
    quadro (medido), por isso `primeiro=1`. Só usa números, + - *, `on` e max(); no grafo vai entre aspas simples (as
    vírgulas). Um valor só vira o próprio número. Depois do último quadro prolonga a última reta."""
    n = len(valores)
    if n == 0:
        raise ValueError("rampas: lista vazia")
    if n == 1:
        return _num(valores[0])
    nos = [0]
    while nos[-1] < n - 1:
        i = nos[-1]
        j = i + 1
        while j + 1 < n and _cabe(valores, i, j + 1, tol):
            j += 1
        nos.append(j)
    decl = [(valores[j] - valores[i]) / (j - i) for i, j in zip(nos, nos[1:])]
    txt = _num(valores[0] - decl[0] * primeiro)
    if decl[0]:
        txt += f"{'+' if decl[0] > 0 else '-'}{_num(abs(decl[0]))}*on"
    for k, antes, depois in zip(nos[1:-1], decl, decl[1:]):
        mudou = depois - antes
        if abs(mudou) > 1e-12:
            txt += f"{'+' if mudou > 0 else '-'}{_num(abs(mudou))}*max(on-{k + primeiro},0)"
    return txt


def grade_neutra(n: int) -> list[tuple[float, float, float]]:
    """As n*n*n cores de entrada de uma tabela 3D, na ordem do .cube (o vermelho varia mais rápido), de 0 a 1."""
    return [(r / (n - 1), g / (n - 1), b / (n - 1)) for b in range(n) for g in range(n) for r in range(n)]


def cubo(pontos: Sequence[Sequence[float]]) -> str:
    """Texto do arquivo .cube: `pontos` são as n*n*n cores de saída (r, g, b de 0 a 1) na ordem de `grade_neutra`."""
    n = round(len(pontos) ** (1 / 3))
    if n ** 3 != len(pontos) or n < 2:
        raise ValueError(f"cubo: {len(pontos)} pontos não formam uma tabela n*n*n")
    linhas = [f"LUT_3D_SIZE {n}"] + [f"{r:.6f} {g:.6f} {b:.6f}" for r, g, b in pontos]
    return "\n".join(linhas) + "\n"


def _caminho(p: str) -> str:
    """Caminho dentro de uma opção de filtro: barras normais, dois-pontos escapado e aspas simples em volta."""
    return "'" + p.replace("\\", "/").replace(":", "\\:") + "'"


def forca_grao(grao: float) -> int:
    """Força do filtro `noise` (0 a 100) que equivale ao grão da Grade (desvio `grao` na luz, faixa limitada de 219 níveis).
    Medido sobre cinza uniforme: o desvio do filtro é cerca de 0,673 * força - 0,45 (não é força / raiz de 3)."""
    return min(100, round((219 * grao + 0.45) / 0.673))


def _perspectiva(cantos_exprs: Sequence[str]) -> str:
    c = [f"{nome}='{e}'" for nome, e in zip(("x0", "y0", "x1", "y1", "x2", "y2", "x3", "y3"), cantos_exprs)]
    return "perspective=" + ":".join(c) + ":interpolation=linear:sense=source:eval=frame"


def _cauda(cadeia: list[str], lut: str | None, vinheta: bool, grao: float) -> str:
    """O fim do grafo, igual para foto e filmagem: `cadeia` é o começo (já em gbrp), depois vêm a tabela de cor, a vinheta, a
    conversão para NV12 BT.709 faixa limitada e o grão."""
    if lut:
        cadeia = cadeia + [f"lut3d=file={_caminho(lut)}:interp=trilinear"]
    partes = ["[0:v]" + ",".join(cadeia) + "[cor];"]
    ultimo = "[cor]"
    if vinheta:
        partes.append("[1:v]format=gbrp,loop=loop=-1:size=1:start=0[mascara];")
        partes.append("[cor][mascara]blend=all_mode=multiply[vig];")
        ultimo = "[vig]"
    fim = ["scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=area", "format=yuv420p"]
    if grao > 0:
        fim.append(f"noise=c0s={forca_grao(grao)}:c0f=t")
    fim.append("format=nv12")
    partes.append(ultimo + ",".join(fim) + "[v]")
    return "\n".join(partes) + "\n"


def grafo(ws: int, hs: int, w: int, h: int, cantos_exprs: Sequence[str], lut: str | None = None, vinheta: bool = False,
          grao: float = 0.0) -> str:
    """Texto do grafo (arquivo de `-/filter_complex`), saída `[v]` em NV12 BT.709 faixa limitada, w x h.
    Entrada 0: a foto preparada (rgb24 ws x hs, um quadro cru). Entrada 1 (só com `vinheta`): a máscara da vinheta
    (rgb24 w x h, cinza). `cantos_exprs`: as 8 expressões de `rampas`, na ordem de `cantos`. `lut`: caminho do .cube."""
    return _cauda(["format=gbrp", "loop=loop=-1:size=1:start=0", _perspectiva(cantos_exprs), f"crop={w}:{h}:0:0"], lut, vinheta, grao)


def janela_video(w: int, h: int, W: int, H: int, corte: Callable[[int, int], Sequence[int]] | None = None) -> tuple[int, int, int, int]:
    """A conta do render para a filmagem: o vídeo w x h é escalado para cobrir W x H (bilinear) e a janela W x H é recortada.
    Devolve (nw, nh, x0, y0). `corte(nw, nh)` dá o canto da janela pela caixa das cabeças (x0, y0, ...); sem ele, no centro."""
    esc = max(W / w, H / h)
    nw, nh = math.ceil(w * esc), math.ceil(h * esc)
    x0, y0 = corte(nw, nh)[:2] if corte else ((nw - W) // 2, (nh - H) // 2)
    return nw, nh, min(x0, nw - W), min(y0, nh - H)


def dentro(pontos: Sequence[float], ws: int, hs: int, tol: float = 1.0) -> bool:
    """Os 4 cantos de `cantos` ficam dentro da imagem ws x hs? A janela do vídeo não tem folga como a foto: fora dela o
    render de hoje repete a borda e o filtro deixaria preto."""
    return all(-tol <= x <= ws + tol and -tol <= y <= hs + tol for x, y in zip(pontos[0::2], pontos[1::2]))


def grafo_video(w: int, h: int, W: int, H: int, janela: tuple[int, int, int, int], cantos_exprs: Sequence[str] | None = None,
                lut: str | None = None, vinheta: bool = False, grao: float = 0.0, fps: int = 30) -> str:
    """Grafo da cena de vídeo (filmagem ou animação do motor HTML), saída `[v]` em NV12 BT.709 faixa limitada, W x H.
    Entrada 0: o vídeo w x h; entrada 1 (só com `vinheta`): a máscara. `janela`: (nw, nh, x0, y0) de `janela_video`, usada só se o
    vídeo não tem o tamanho da tela. Só a matriz é forçada em 709, como o render lê; a faixa vem do que o arquivo declara.
    Sem câmera, cor, vinheta nem grão não há ida e volta por RGB: o quadro só troca de formato."""
    cabeca = [f"fps={fps}"]
    if (w, h) != (W, H):
        nw, nh, x0, y0 = janela
        # exact=1: sem ele o recorte arredonda o canto ímpar para par (formato com cor pela metade) e a janela sai 1 pixel fora
        cabeca += [f"scale={nw}:{nh}:flags=bilinear", f"crop={W}:{H}:{x0}:{y0}:exact=1"]
    if not (cantos_exprs or lut or vinheta or grao > 0):
        return "[0:v]" + ",".join(cabeca + ["scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv", "format=nv12"]) + "[v]\n"
    cabeca += ["scale=in_color_matrix=bt709", "format=gbrp"]
    return _cauda(cabeca + ([_perspectiva(cantos_exprs)] if cantos_exprs else []), lut, vinheta, grao)


def _linha(ffmpeg: str, entrada: list[str], arq_grafo: str, n: int, vinheta: str | None, w: int, h: int, fps: int, threads: int) -> list[str]:
    args = [ffmpeg, "-hide_banner", "-loglevel", "error", "-threads", str(threads), "-filter_threads", str(threads)] + entrada
    if vinheta:
        args += ["-f", "rawvideo", "-pix_fmt", "rgb24", "-video_size", f"{w}x{h}", "-framerate", str(fps), "-i", vinheta]
    return args + ["-/filter_complex", arq_grafo, "-map", "[v]", "-frames:v", str(n), "-fps_mode", "passthrough",
                   "-f", "rawvideo", "-pix_fmt", "nv12", "-"]


def argumentos(ffmpeg: str, foto: str, arq_grafo: str, n: int, ws: int, hs: int, fps: int = 30,
               vinheta: str | None = None, w: int = 0, h: int = 0, threads: int = 2) -> list[str]:
    """Linha de comando do FFmpeg: lê `foto` (rgb24 cru ws x hs) e, com `vinheta`, a máscara (rgb24 cru w x h), roda o grafo
    de `arq_grafo` e escreve `n` quadros NV12 crus na saída padrão (o cano). Não executa nada."""
    entrada = ["-f", "rawvideo", "-pix_fmt", "rgb24", "-video_size", f"{ws}x{hs}", "-framerate", str(fps), "-i", foto]
    return _linha(ffmpeg, entrada, arq_grafo, n, vinheta, w, h, fps, threads)


def argumentos_video(ffmpeg: str, arquivo: str, inicio: float, arq_grafo: str, n: int, fps: int = 30,
                     vinheta: str | None = None, w: int = 0, h: int = 0, threads: int = 2) -> list[str]:
    """Como `argumentos`, lendo o vídeo `arquivo` a partir de `inicio` s, repetido se for mais curto que a cena, com as mesmas
    opções de entrada do render de hoje (a decodificação pela placa cai sozinha para o processador se ela recusar)."""
    entrada = [*(["-hwaccel", "d3d11va"] if os.name == "nt" else []), "-stream_loop", "-1", "-ss", f"{inicio:.3f}", "-i", arquivo]
    return _linha(ffmpeg, entrada, arq_grafo, n, vinheta, w, h, fps, threads)


def limiares(palavras: Sequence[dict]) -> list[float]:
    """Os instantes em que o desenho da legenda pode mudar: a palavra entra (`ini`), entra na escrita à máquina
    (`ini - 0,02`) e o grupo some (`fim + 0,05`). Entre dois limiares seguidos o desenho é o mesmo."""
    t = set()
    for p in palavras:
        t.update((p["ini"], p["ini"] - 0.02, p["fim"] + FOLGA_LEGENDA))
    return sorted(t)


# Conversão RGB -> NV12 (BT.709, faixa limitada): a mesma do nv12_gpu do render (um teste confere os números no texto dele).
K_Y, K_CB, K_CR = (0.2126, 0.7152, 0.0722), (-0.1146, -0.3854, 0.5), (0.5, -0.4542, -0.0458)
LUZ_BASE, LUZ_ESCALA, COR_BASE, COR_ESCALA = 16, 219, 128, 224


def soma_canal(k: Sequence[float], base: float, escala: float, alfa, r, g, b):
    """O que a legenda soma a um canal NV12 sob o alfa dela: `base * alfa + escala * (k . cor)`, com a cor (r, g, b) já
    multiplicada pelo alfa. Serve a números e a arrays (só usa + e *)."""
    return base * alfa + escala * (k[0] * r + k[1] * g + k[2] * b)


def chave_estado(lims: Sequence[float], t: float) -> int:
    """Identifica o estado da legenda no instante t: quantos limiares já passaram. Mesma chave = mesmo desenho."""
    return bisect_right(lims, t)
