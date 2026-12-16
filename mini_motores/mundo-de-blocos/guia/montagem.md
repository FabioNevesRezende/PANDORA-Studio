# Guia do passo 8: montagem, legendas, cor, som e saída

Este guia diz O QUE fazer na edição. O COMO rodar a ferramenta está em `references/edit.md`.

## Voz
- A voz vem do PANDORA (`mini-voz`), nunca de outro serviço. Ela começa no quadro 0: corte qualquer silêncio do início do
  arquivo antes de montar.
- Os tempos das palavras vêm do `mini-palavras` do PANDORA (`palavras.json`).

## Cortes
- Cada plano começa na frase que nomeia o que ele mostra, e mostra isso naquele momento. O início do plano fica alguns
  décimos de segundo antes do evento (para a ação cair na palavra). O corte em si cai cerca de 0,08 s antes da palavra.
- Uma ideia por plano. Corte a cada 1,5 a 2 s.
- Primeiro plano: sujeito grande e em movimento, voz desde o quadro 0.
- Giro rápido (`whip`): cerca de 3 por vídeo, só onde muda o lugar ou a seção.
- Banda do HUD real (`band`): primeira pessoa ao longo da parte de baixo, para qualquer coisa sobre xp, durabilidade, corações
  ou barra de itens. O HUD fica com o tamanho dobrado.
- Explosão de pixels brancos (`burst`): só uma ou duas vezes, num revelar forte.

## Legendas
- Pequenas, abaixo do sujeito, **1 a 3 palavras por vez**, trocadas instantaneamente, na fonte do jogo, com **UMA palavra-chave
  colorida por ideia**.
- A linha da legenda começa em **y = 1150** num quadro de 1080 x 1920 (logo acima da banda do HUD, que começa em y = 1310);
  isso fica entre cerca de 60 e 64 % da altura. A legenda aparece cerca de 0,15 s antes da palavra.
- Código de cor (letras usadas no `edit.json`): `r` vermelho = perigo, falha; `y` amarelo = itens, números; `a` ciano =
  Nether, diamantes, mobs; `g` verde = bom; `p` roxo = encantamentos, End; `w` branco; `o` laranja.
- **A fonte do jogo não tem letras acentuadas:** a legenda sai sem acento ("nao", "voce"). Limite conhecido; avise a pessoa se
  perguntar, e registre no relatório final.

## Gráficos na edição
- Só onde mostram algo que as palavras não mostram (um número grande aparecendo quando acontece, a tela de morte numa morte).
  Nunca um rótulo que repete a fala. Cada um entra na palavra ou até 0,25 s antes.

## Som
- O som do jogo fica abaixo da voz (padrão **-14 dB**). Acrescente o som real para ações-chave que o áudio gravado do jogo
  não carrega bem: subir de nível, clique, orbe, golpe, explosão, estouro, giro.
- Um som curto em cada gráfico que aparece (tecla, carimbo, contador começando, item caindo), sempre o mesmo som para o mesmo
  tipo de aparição.
- Loudness final de cerca de **-14 LUFS**, automático. A última frase tão alta quanto as outras.

## Saída
- **1080 x 1920, 30 quadros por segundo.** O vídeo acaba até cerca de 0,35 s depois da última palavra.
- Tudo é codificado com o codificador de placa de vídeo que o PANDORA escolheu (variável `PANDORA_CODIFICADOR`), nunca por
  processador.
- Entregue o MP4 mais um **título curto** (o desejo mais o gancho, sem promessa que o vídeo não paga), uma **descrição** (que
  diz que as cenas são recriadas no jogo, quando houver exagero na imagem) e **etiquetas**. Nunca prometa visualizações nem
  dinheiro.

Depois da montagem, siga para `guia/revisao.md`.
