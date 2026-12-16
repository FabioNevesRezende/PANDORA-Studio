#!/usr/bin/env python3
"""Revisa o roteiro de narracao de um Short (em portugues do Brasil).

Uso: "$PANDORA_PYTHON" scripts/check_script.py roteiro.txt [--wps 3.0] [--max-seconds 70]

O roteiro e texto simples. Uma frase por linha e o melhor; prosa e dividida em . ! ?
Imprime linhas FAIL / WARN e um resumo. Codigo de saida 1 se algo der FAIL, senao 0.
Sem pacotes externos.

--wps e uma ESTIMATIVA de palavras por segundo da voz. Depois que a voz do PANDORA gerar o audio, meca a duracao
real e confira: o audio final manda nos tempos.
"""
import argparse
import re
import sys
import unicodedata
from collections import Counter

CRUTCH = {"mas", "entao", "agora", "secretamente", "realmente", "basicamente", "literalmente", "apenas", "simplesmente"}
HEDGES = ["talvez", "acho que", "provavelmente", "pode ser", "quem sabe", "nao sabemos", "nao se sabe", "mais ou menos",
          "possivelmente", "parece que"]
STOP = {
    "a", "o", "as", "os", "um", "uma", "uns", "umas", "e", "ou", "de", "do", "da", "dos", "das", "em", "no", "na", "nos", "nas",
    "para", "pra", "por", "com", "sem", "que", "se", "te", "voce", "seu", "sua", "seus", "suas", "isso", "isto", "esse", "essa",
    "ele", "ela", "eles", "elas", "eu", "nos", "me", "meu", "minha", "ao", "aos", "como", "mais", "menos", "ja", "so", "nao",
    "sim", "tem", "ter", "ser", "esta", "estao", "foi", "era", "vai", "vao", "ate", "ou", "mas", "ha", "la", "aqui", "tudo",
    "toda", "todo", "todos", "todas", "cada", "entao", "quando", "onde", "qual", "quais",
}
ROMAN = re.compile(r"\b(?:II|III|IV|V|VI|VII|VIII|IX|X)\b")
GREETING = re.compile(r"^(oi|ola|e ai|fala|salve|bem[- ]vind|hoje|neste video|nesse video|no video de hoje)\b", re.I)
SPELLED = (r"\b(um|uma|dois|duas|tres|quatro|cinco|seis|sete|oito|nove|dez|onze|doze|vinte|trinta|quarenta|cinquenta|cem|"
           r"mil|milhao|milhoes|bilhao|bilhoes|metade|dobro|dobra)\b")
STRONG = (r"\d|nunca|sempre|secretamente|so |apenas|todo|toda|todos|todas|ninguem|zero|impossivel|perfeit|raro|rarissim|"
          r"dificil|rapido|exatamente|segredo")


def strip_accents(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def sentences(text):
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    if len(lines) > 1:
        out = []
        for l in lines:
            parts = [p.strip() for p in re.split(r"(?<=[.!?])\s+", l) if p.strip()]
            out.extend(parts)
        return out
    return [p.strip() for p in re.split(r"(?<=[.!?])\s+", text.strip()) if p.strip()]


def words(s):
    return re.findall(r"[0-9A-Za-zÀ-ÿ][0-9A-Za-zÀ-ÿ',.%-]*", s)


def norm(w):
    return re.sub(r"[^a-z0-9']", "", strip_accents(w.lower()))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--wps", type=float, default=3.0, help="ritmo da voz em palavras por segundo (estimativa; padrao 3.0)")
    ap.add_argument("--max-seconds", type=float, default=70.0)
    a = ap.parse_args()

    text = open(a.file, encoding="utf-8").read()
    sents = sentences(text)
    if not sents:
        print("FAIL roteiro vazio")
        return 1
    fails, warns = [], []

    total = sum(len(words(s)) for s in sents)
    secs = total / a.wps

    # Gancho
    hook = sents[0]
    hw = len(words(hook))
    if GREETING.search(strip_accents(hook.lower())):
        fails.append(f'o gancho comeca com cumprimento ou apresentacao: "{hook}"')
    if hw > 16:
        warns.append(f"o gancho tem {hw} palavras; a parte chocante deve cair nas primeiras ~12")
    hook_n = strip_accents(hook.lower())
    if not re.search(STRONG, hook_n) and not re.search(SPELLED, hook_n):
        warns.append("o gancho nao tem numero nem palavra forte; existe uma curiosidade em aberto?")

    # Inicios de frase
    openers = [norm(words(s)[0]) if words(s) else "" for s in sents]
    for i in range(1, len(sents)):
        if openers[i] and openers[i] == openers[i - 1]:
            fails.append(f'as frases {i} e {i+1} comecam com "{openers[i]}"')
    crutch_counts = Counter(o for o in openers if o in CRUTCH)
    for w, n in crutch_counts.items():
        if n > 2:
            fails.append(f'"{w}" abre {n} frases (maximo 2)')
    all_words = [norm(w) for s in sents for w in words(s)]
    for w in CRUTCH - {"mas", "entao", "agora"}:
        n = all_words.count(w)
        if n > 2:
            warns.append(f'muleta "{w}" usada {n} vezes')

    # Repeticoes dentro da frase, hesitacoes, algarismos romanos, frases longas
    for i, s in enumerate(sents, 1):
        ws = [norm(w) for w in words(s)]
        c = Counter(w for w in ws if w and w not in STOP and len(w) > 2 and not w.isdigit())
        for w, n in c.items():
            if n > 1:
                warns.append(f'a frase {i} repete "{w}": "{s}"')
        low = " " + strip_accents(s.lower()) + " "
        for h in HEDGES:
            if re.search(r"\b" + re.escape(h) + r"\b", low):
                fails.append(f'a frase {i} hesita ("{h}"): "{s}"')
        if ROMAN.search(s):
            warns.append(f'a frase {i} tem numero romano; escreva por extenso para a voz ("Fortuna Tres"): "{s}"')
        if len(ws) > 22:
            warns.append(f"a frase {i} tem {len(ws)} palavras; divida")

    if secs > a.max_seconds:
        fails.append(f"{secs:.0f} s a {a.wps} palavras/s passa do limite de {a.max_seconds:.0f} s")
    if re.search(r"\b(inscreva|se inscreva|deixa o like|deixe o like)\b", strip_accents(sents[-1].lower())):
        warns.append("o final pede inscricao ou like; termine na virada ou na piada")

    for f in fails:
        print("FAIL", f)
    for w in warns:
        print("WARN", w)
    print(f"\n{len(sents)} frases, {total} palavras, ~{secs:.1f} s a {a.wps} palavras/s. "
          f"{len(fails)} FAIL, {len(warns)} WARN.")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
