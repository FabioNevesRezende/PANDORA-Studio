# Guia do passo 5: plano de imagens, câmera e gráficos

Você escreve a tabela `5-planos.md` (arquivo que você cria por vídeo). Aqui estão as regras e os números. Quadro vertical
1080 x 1920.

## Regras de conteúdo
1. A imagem mostra o que a frase diz, naquele instante. Nunca mostre o oposto da frase "para fazer contraste".
2. Toda afirmação ganha uma visualização que a MOSTRA. Um mob parado não é visualização; é a falha mais comum.
3. Mostre a ação nomeada inteira: causa e resultado, com o som. Frase que descreve uma ação corta para um plano curto (1 a 2
   s) dessa ação acontecendo; nunca fica sobre imagem parada ou sem relação.
4. Nenhuma ação aparece antes da frase que a nomeia. Ela cai NA palavra, não um tempo depois.
5. Sem tempo morto: cada plano começa poucos quadros antes do primeiro movimento. Câmera lenta só no momento da ação.
6. A lógica fecha na tela: nada de item que surge do nada, buraco numa caixa "fechada", mob que aparece já na posição
   inicial, personagem que teleporta, mob atravessando bloco, flecha presa de um plano anterior.
7. Uma câmera contínua por ação (arremesso, voo, queda, reação), com mudança de velocidade dentro do mesmo ângulo. Nunca
   três ângulos do mesmo evento.
8. O mundo persiste: construções anteriores ficam ao fundo dos planos seguintes.

## O que construir
- Cada frase é algo construído, transformado ou acontecendo na câmera; nunca um sobrevoo com número colado. **Toda linha da
  tabela tem a coluna "o que é construído ou adicionado" preenchida** (objeto que cai, estrutura que cresce, contador,
  efeito do jogo ampliado). Se a pessoa pediu props, gráficos ou animações, toda linha tem um.
- Contadores mudam no evento físico (o bloco cai, o número sobe), nunca por relógio próprio.
- Props têm peso: arco, giro, quicada menor, assenta, e só então o rótulo aparece.
- Props com aparência de verdade (um relógio com ponteiros, não o item achatado).
- Cada conceito vira uma construção física ao longo da qual a câmera anda: escada para custo que dobra, teto de blocos para
  um limite, anel de mobs para uma porcentagem, fileira de itens para "3 de 4".
- Ritmos exatos: eventos idênticos em intervalo fixo, visíveis de uma vez; deixe os temporizadores do próprio jogo fazerem a
  segunda onda.
- Hora do dia, partículas e efeitos do jogo são gráficos de graça.

## Câmera e corte
- **Corte a cada 1,5 a 2 s** (plano típico cerca de 1,5 s), quando muda a ideia ou o sujeito, não por relógio. Listas: 0,6 a
  0,8 s por item.
- A câmera **ou se move ou fica TRAVADA**. Nunca deriva devagar. Um movimento dura cerca de 0,45 s, com suavização igual na
  entrada e na saída (curva próxima de 0,45 / 0,05 / 0,4 / 1), e depois trava. A maioria dos movimentos é aproximar ou
  afastar; menos órbita, inclinação ou giro.
- **Escolha UM estilo de câmera por vídeo:** (a) sempre em movimento, cerca de 85 % dos planos, a maioria já abrindo em
  movimento; ou (b) calma e cortada, cerca de 30 % dos planos com movimento, com o sujeito ou o gráfico mudando a cada 1 a 2 s.
- O gancho tem a câmera mais rápida do vídeo, nos primeiros 0,5 s.
- **Transições ficam abaixo de cerca de 10 % dos cortes**, e cada uma tem função:
  - giro rápido borrado (0,1 a 0,15 s) seguindo algo que saiu do quadro: cerca de 3 por vídeo, só em mudança de seção;
  - flash branco = passagem de tempo ou outro lugar;
  - borrão de zoom (2 a 5 quadros) = mergulho num detalhe;
  - o resto é corte seco. Cerca de um quarto dos cortes cai com a câmera em movimento dos dois lados.
- Movimentos que se leem na hora: puxar da cabeça para terceira pessoa em cerca de 0,25 s mostrando a tecla F5; mergulho por
  um buraco ou poço para a cena seguinte; recuo ao longo de uma torre listrada; vista de cima para áreas, raios e distâncias;
  queda falsa (personagem parado, parede rolando, linhas brancas de velocidade); primeiro plano extremo como soco; inclinação
  holandesa em impacto ou aterrissagem; primeira pessoa com o HUD real para uso de item.
- Seguir algo em movimento: igualar a velocidade para segurar, ir mais devagar para deixar afastar, frear para deixar ir. Em
  quadro vertical, arcos indo ou vindo da lente leem melhor que deslocamento lateral.

## Enquadramento (quadro vertical)
- O sujeito da frase ocupa cerca de **30 a 40 % da altura** do quadro, centrado na horizontal, com o meio dele um pouco
  acima do meio do quadro.
- A faixa acima dele (de cerca de 15 a 35 % do topo) guarda o gráfico da frase (corações, rótulo, cronômetro, barra de itens).
- A legenda fica abaixo (cerca de 60 a 64 % do topo). Sujeito, gráfico e legenda nunca se sobrepõem.
- Plano fechado (60 % da altura ou mais) só em cerca de 1 plano em 5, como soco. Exceção: o gancho, com personagem ou objeto
  grande no quadro 0 e nada entre ele e a lente.
- Dois sujeitos distantes ficam pequenos em quadro alto: dê um plano a cada um.

## Tempos de animação pequena (medidos quadro a quadro)
| Animação | Tempo |
|---|---|
| ícone ou rótulo aparece | de 0 ao tamanho cheio em cerca de 0,13 s, pequeno estouro, assentado em cerca de 0,23 s |
| carimbo | cai de cerca de 140 % para 100 % em um quadro, com tremida pequena da imagem de baixo |
| item cai no espaço / tecla acende | instantâneo (um quadro), na palavra |
| contador rola até o número | cerca de 0,75 s, rápido e depois desacelera |
| cronômetro acaba | cerca de 2 a 3 vezes o tempo real; verde, amarelo, laranja, vermelho |
| golpe | personagem pisca de vermelho por cerca de 0,23 s (o tom de dano do próprio jogo) |

## Gráficos
- **Use a interface do próprio jogo como kit, ampliada:** corações e fome sobre a cabeça descendo ao vivo; barra de itens que
  enche conforme cada item é dito; menus reais; tela de morte; aviso de conquista; lista de jogadores; linha de chat; ícones
  de efeito; barra de chefe; contagem de durabilidade; modelos de item e sons de interface reais; a fonte do jogo.
- **Gráficos desenhados, sempre na fonte do jogo:** colchete de medida com fração ou distância; contador que rola; cronômetro
  que muda de cor; tecla que acende; rótulo, lâmpada ou "?" sobre a cabeça; selo "x1"; carimbo; contorno tracejado do que
  falta; bolha de vidro de imunidade; anel tracejado de raio visto de cima; vazio branco como quadro de diagrama.
- Um gráfico fica na tela em cerca de 60 % dos segundos.
- **Código de cor único** para legendas e gráficos: vermelho = ruim, perigo, falha; amarelo = itens e números; ciano =
  Nether, diamantes, nomes de mobs; verde = bom, sucesso; roxo = encantamentos e o End.
- **Nunca um gráfico que repete o que a voz diz.** Cada gráfico mostra o que as palavras não mostram ou torna o momento
  espetacular. Ele entra na palavra ou até 0,25 s antes, nunca depois.
- **Evite:** interface genérica que não é do jogo (cartão de dica de página web, ícones de outro jogo); caixas de arame
  grossas e toscas; números de dano flutuantes ou rótulos que repetem a voz; diagramas de seta; pausar o jogo para explicar.
  Conte com jogabilidade real, câmera lenta e ângulos de replay.
- Esforço visível no gancho, nos cenários e no pagamento final. Acabamento exagerado em todo quadro parece falso (mas isso não
  é motivo para entregar uma gravação crua).

## Formato da tabela `5-planos.md`
Colunas, nesta ordem: **número | palavras exatas | na tela | o que é construído ou adicionado | cena e câmera | esforço**.
- Linhas que dividem lugar e ação viram uma única cena (1 a 3 frases por cena).
- Depois da tabela, liste os **2 a 3 momentos de maior esforço** (gancho, pagamento, final) e o que os torna especiais.
- Mostre a tabela para a pessoa e peça o OK antes de escrever os planos de cena.

Linha de exemplo inventada:
`3 | "Você solta o balde de lava." | o balde vira a lava escorrendo para a vala | vala que enche até a borda, contador de blocos que sobe a cada bloco coberto | cena "vala", câmera aproxima 0,45 s e trava | médio`

## O que o motor sabe mostrar (use para planejar)
- Jogabilidade real a partir de um plano: o jogador anda, corre, olha, pula, agacha, bate, usa item, minera com rachaduras
  reais, cava, dorme; mobs andam até marcas, viram, posam, miram arco, seguem caminhos; qualquer coisa que um comando faça.
- Terreno real ou palco plano, cenários feitos por comandos, hora do dia.
- Primeira pessoa com o HUD real (corações, barra de xp e nível, barra de itens com durabilidade), grande o bastante para
  celular.
- Props com peso (itens e blocos que surgem, caem e achatam, sobem, crescem, inclinam, derramam, pousam e viram bloco real),
  números e rótulos na fonte do jogo.
- Câmera lenta (60 quadros por segundo), giros rápidos, tela de morte, linhas de chat.
- Personagens extras com skins próprias e texturas próprias para qualquer bloco ou item. A skin do jogador é a da conta da
  pessoa.
- Colchetes, contornos, anéis, bolhas, cronômetros, contadores, rótulos e linhas de chat já existem na biblioteca de visuais
  (veja `references/plans.md`).
