# Estilo do desenho e como pedir as imagens no Flow

Use na Etapa 5. O texto de estilo pronto está em `flow-tools/style.txt` (estilo + elenco). Troque o elenco pelo do vídeo, mas mantenha as MESMAS palavras de cada personagem em todo pedido.

## Linha e cor
- Contorno grosso, liso e uniforme, marrom-azulado muito escuro (cerca de #2a2a30, não preto puro), pontas arredondadas, cerca de 1 % da largura (8 a 10 px em 1080); detalhes internos mais finos.
- Cor chapada com UM tom de sombra mais escuro por cor; degradê suave de aerógrafo só em paredes e céus.
- Paleta rica, um pouco apagada e quente: vinho, tijolo, bege, creme, luz de vela, sombras cinza-violeta, dourado, verde-azulado, roxo. Dominantes medidos: marrom-avermelhado escuro, bege rosado, marrom quase preto, cinza quente, quase branco, preto, terracota, azul acinzentado.
- Pintura digital limpa, fundo distante levemente desfocado, brilho em metal e vidro, SEM granulado. Nunca texto, letra, legenda, logotipo, assinatura ou marca d'água dentro da imagem (letreiros se desenham no código).

## Personagens chibi
- Cabeça grande REDONDA e BRANCA pura (sem cor de pele, sem nariz), olhos pequenos de feijão preto, sobrancelhas grossas e expressivas, boca pequena e simples, leve sombra rosada embaixo da cabeça.
- Corpo baixinho e roliço, roupa de época; mãos brancas de luva com quatro dedos gordos.
- Cada personagem recorrente tem um parágrafo fixo (em inglês, para o Flow) com as MESMAS palavras em todo pedido; 2 a 4 poses por personagem por plano.
- O modelo se mantém de filme em filme; a atuação é troca de poses, não animação quadro a quadro.

## Tipos de imagem
| prefixo | o que é | o pedido termina com |
|---|---|---|
| `bg_` | fundo (cena vazia, coberta com sobra para a câmera andar sem mostrar borda) | EMPTY, NO PEOPLE. |
| `ch_` | personagem em uma pose | Isolated on a flat pure green #00FF00 background. |
| `pr_` | objeto | a mesma linha verde |
| `sd_` | decoração | a mesma linha verde |
| `fg_` | objeto de primeiro plano | a mesma linha verde |
- Quadro vertical 9:16, uma imagem por vez, lotes de no máximo 10 (lote grande perde ou repete imagem).
- Fundos precisam do selo e da marca de IA do canto pintados por cima: `key_green.py plate` faz isso.
- Estilo fixo na "memória do projeto" do Flow (`setup_project.mjs flow-tools/style.txt`), mais até 2 quadros de estilo como referência, se a pessoa tiver.
- Formato da linha em `projetos/<id>/prompts.txt`: `nome | descrição` (veja `exemplo/prompts.txt`).
- Cenários que serviram (escolha só o que a história precisa): salão de banquete, corredor, cozinha, trono, muralha, mesa comprida, vazio preto, feixe de luz azul, céu com aviões, mapa aéreo, igreja, escritório, mapa de parede, varanda, interface de chat.

## Regras de elenco e cena
- Decoração nunca vai por cima do personagem principal nem do objeto da história.
- Só o que a história pede: nada de cortina ou cenário que o roteiro não cita.
- Ideia abstrata vira objeto ícone grande (moeda, cronômetro, frasco, lápide).
- Nunca desenhar nem nomear pessoa viva e privada.
- Olhe CADA imagem antes de usar; peça de novo só a que veio com borda verde, texto ou rosto errado.

## Elenco de exemplo (inventado, para o texto de estilo)
- A faroleira Dona Brasa: baixinha, gorro de lã mostarda, capa de chuva azul-petróleo, lanterna de latão.
- O Capitão Tampa: roliço, chapéu de capitão amassado, bigode ruivo enorme, casaco verde-musgo com botões dourados.
- O ajudante Pipoca: o menor, boina vermelha, avental cinza de graxa, ferramentas penduradas no cinto.
Texto completo em inglês no `flow-tools/style.txt`.
