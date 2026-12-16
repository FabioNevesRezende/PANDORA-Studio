# PANDORA (versão gratuita) - Copyright (C) 2026 Suavi
# SPDX-License-Identifier: LicenseRef-PANDORA-Gratuito
"""Os motores do Mini Painel de Shorts da versão gratuita: só estes três, fixos (pedido de 16/12/2026).

Cada um mora em mini_motores/<id>/ e é seguido pela IA programadora da própria pessoa (producao/mini_conversa.py).
Esta versão não aceita motor novo: a conferência ferramentas/auditar_separacao.py lê este arquivo e barra qualquer
pasta, registro ou rota de motor fora desta lista.
"""
from __future__ import annotations

PASTA = "mini_motores"

MOTORES = {
    "apresentador-mundo-real": {
        "nome": "Apresentador no mundo real",
        "texto": "Um apresentador animado conversando com você em lugares de verdade. 50 a 90 segundos, narrado, com "
                 "legenda palavra por palavra.",
        "precisa": "A sua IA dos Shorts, a conta Google no Flow (só imagens, grátis) e uns 400 MB livres para a "
                   "animação por código (o Remotion, que a IA instala na primeira vez: grátis para pessoa e empresa de "
                   "até 3 pessoas; empresa maior precisa da licença dele).",
    },
    "historia-chibi": {
        "nome": "História chibi",
        "texto": "Uma história curta com personagens de cabeça grande, recortados e animados por código, com câmera e "
                 "efeitos. 60 a 90 segundos, narrado.",
        "precisa": "A sua IA dos Shorts, a conta Google no Flow (só imagens, grátis) e uns 400 MB livres para a "
                   "animação por código (o Remotion, que a IA instala na primeira vez: grátis para pessoa e empresa de "
                   "até 3 pessoas; empresa maior precisa da licença dele).",
    },
    "mundo-de-blocos": {
        "nome": "Mundo de cubos",
        "texto": "Um curta gravado dentro do próprio Minecraft Java, com câmeras e cenas montadas pela IA.",
        "precisa": "A sua IA dos Shorts e o Minecraft Java comprado e instalado por você (ele abre pelo lançador oficial, "
                   "com a sua conta). Uns 5 GB livres. Pesado para PC com vídeo integrado e 8 GB de memória. O motor "
                   "tem licença própria: grátis, sem vender, e cópia só pelo GitHub.",
    },
}
