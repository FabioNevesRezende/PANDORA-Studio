# Personagens: rostos de mascote, bichos, multidões e apresentador

## Humanos: corpo fotorrealista, rosto de desenho
- Um rosto chapado (sem volume) cobre toda a área da cabeça; o cabelo fica como forma desenhada. Pele em bege ou marrom claro uniforme, contorno escuro muito grosso, olhos brancos com pupilas pequenas, pálpebras meio fechadas, bocas simples.
- Tamanho do rosto: 1,4 a 1,6 vezes o da cabeça natural, para ler bem no celular.
- Nunca rosto realista no elenco. Nunca borda branca em volta do rosto (parece figurinha). De costas, a nuca também é uma forma de desenho plana.
- Expressões como imagens separadas por personagem: neutro, choque, aterrorizado, sonolento, olhos fechados, preocupado, gritando, sarcástico seco. A troca acontece na palavra (sonolento vira arregalado; neutro vira aterrorizado; percepção e, 0,4 s depois, inclinação de cabeça).
- Boca que fala: troca entre fechada, aberta e bem aberta nas sílabas do personagem. Palavrão: tarja preta sobre a boca e bipe.
- Cada pessoa é uma camada própria. Nunca recortar gente de uma imagem de grupo e mexer um por um. Pessoas de lado têm a direção do olhar registrada.
- O "você": personagem comum, com a roupa da época ou do lugar. Aparece em mais ou menos metade dos planos de uma história narrada (12 de 23 num vídeo medido).
- Ao pedir a imagem humana ao gerador, o texto precisa conter "NO white border" (sem isso ele desenha figurinha) e fundo verde puro #00FF00 para o recorte.

## Bichos
- Olhos de brinquedo: discos brancos grandes com pupila preta deslocada, que dá a direção do olhar.
- Lágrimas azuis quando triste; X vermelho sobre um olho para morto.
- Falam por voz e legenda; o corpo quase não mexe, então pupilas, inclinação de cabeça e troca de pose fazem a atuação.

## Multidões
- Multidão de 30 ou mais pessoas, todas com rosto de desenho, parece imagem de IA com rostos colados. Fica cara e estranha: use 8 a 12 variações de rosto sobre a imagem de multidão gerada.
- Fileiras de frente, ombros sobrepostos, o sujeito no meio com roupa de outra cor.

## Apresentador (testemunha)
- Aparece na maioria dos planos, em todas as escalas, do minúsculo ao rosto enchendo o quadro.
- Ações: fala para a câmera com microfone pequeno, reage (mão no queixo, mão na testa, ombros), filma com celular, agacha, se agarra, aponta, põe a cabeça para fora do chão, mão que entra no quadro como ponto de vista.
- Nunca é o sujeito de um fato narrado; só observa. Nunca cobre o sujeito.
- Tipos que o motor aceita: vídeo do próprio usuário na frente de tela verde (13 poses de 3 a 5 s), avatar de IA descrito por ele (roupa, rosto liso vazio, máscara ou rosto de mascote, corpo), ou nenhum.
- As 13 poses: (1 e 2) fala com microfone, duas variações que se alternam a cada ~0,9 s; (3) agarrado numa grade; (4) filmando com celular; (5) espiando na borda; (6) parado numa porta; (7) parado ao fundo; (8) minúsculo e distante; (9) apontando para cima; (10) apontando para o lado; (11) ombros levantados; (12) sentado; (13) correndo de lado. A lista de arquivos está em `references/avatar_pose_list.md`.
- Troca de pose mais rápida que 0,4 s parece cintilação (flicker): evite.

## Caminhantes e passantes
- Um caminho só, na direção do olhar do sprite; se ele olha para um lado e anda para o outro, espelhe a imagem.
- Entram e saem fora da tela ou atrás de um oclusor desenhado por cima.
- Distâncias medidas: saída de porta 420 a 540 px; descida de algo em cordas ~800 px em 2,5 s; entradas defasadas ~0,8 s.
- Numa sequência de passantes, cada um tem altura e pé próprios, e o último se apaga atrás do primeiro plano.

## Elenco inventado para este motor (exemplo para começar)
- "Você": um carteiro de colete e boné, rosto bege, cabelo desenhado preto.
- Dona Lúcia: vendedora de pão, avental xadrez, expressão preocupada.
- Pingo: gambá de óculos redondos, olhos de brinquedo, voz rouca.
- Apresentador: capuz cinza, rosto liso vazio, microfone pequeno.
Troque pelo elenco do vídeo; mantenha as regras de rosto.
