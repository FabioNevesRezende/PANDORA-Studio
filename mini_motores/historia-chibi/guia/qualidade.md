# Lista de aprova e reprova (23 regras)

Leia antes do storyboard e de novo antes do render. O filme só passa se cumprir tudo.

## Formato e duração
1. Vertical 1080 x 1920. Mestre a 60 quadros por segundo; 30 é aceitável (padrão neste motor, para PC fraco). Duração de 60 a 90 s.
2. Narração de 170 a 230 palavras por minuto (média 195), nenhuma pausa maior que 0,35 s.

## Cortes e ritmo
3. Uma frase = um setup. O corte seco cai de 0,00 a 0,17 s antes da primeira palavra (mediana 4 quadros a 60 fps).
4. Um setup novo a cada cerca de 2,6 s (23 por minuto); nenhum setup maior que cerca de 6 s sem acontecimento interno.
5. Frase maior que cerca de 3,5 s ganha um segundo acontecimento dentro do plano (troca de pose, objeto, inclinação, porta), não um segundo corte.
6. Continuação ou reação curta ("E agora?") NÃO corta; segundo personagem entrando é atualização, não corte.
7. Transição suave é rara (cerca de 2 por minuto): giro radial de 0,6 s ou borrão de 2 quadros. O resto é corte seco.

## Movimento (curvas em `medidas/curves.json`, já ligadas ao motor)
8. Entradas usam `pop`: subida rápida, cerca de 11 % de ultrapassagem em 0,22 s, assentada em 0,4 s (0,55 s no total). Nunca mola comprida balançando.
9. Inclinação e revelação usam entrada e saída suave (0,43 s para inclinar); deslize usa o pouso longo (0,93 s); alguns movimentos têm antecipação de 5 a 8 %.
10. Imagem nunca parada por mais de cerca de 0,5 s. Energia de movimento por segundo na mediana de 9 a 12 (diferença de quadros em cinza 54x96 a 10 fps). Personagens respiram, acenam e balançam (boneco com pescoço dividido); câmera empurra 2 a 6 % por setup e orbita um pouco.
11. Troca de pose achata e estica em `pop` e mistura por 0,2 s. Sem troca dura da figura inteira, sem tremida quadro a quadro.
12. Desfoque de movimento da câmera (obturador de 180 graus). Mestre: 4 amostras; PC fraco: 1 amostra por padrão.

## Visual
13. Desenho à mão chibi com "cel" chapado: contorno escuro de cerca de 1 % da largura, preenchimento chapado com UM tom de sombra, cabeças redondas brancas, olhos de feijão, sobrancelhas grossas, mãos de luva (guia/estilo-flow.md).
14. Todo setup é pilha de profundidade: fundo 0,4 a 0,55; decoração 0,5 a 0,9; personagens 1; objeto da frente desfocado 1,4 a 1,8; partículas. Decoração nunca por cima do personagem principal nem do objeto da história.
15. Cor viva, saturada e quente; correção do mestre: saturação 1,38, brilho 1,04, contraste 1,08. Roxo = mal-estar, vermelho profundo = perigo, azul de noite = tempo passando.
16. Nada que o estilo não faz: sem cortinas ou enfeites que mudem o cenário, sem clarões, sem granulado, sem tarja de nome, sem música de fundo.

## Legenda
17. Rubik ExtraBold 800, maiúsculas, branca com contorno escuro e sombra suave, maiúscula de cerca de 42 px em 1080.
18. Palavras surgem uma a uma, páginas de até cerca de 30 caracteres (1 a 2 linhas), página limpa na pontuação.
19. Uma palavra-chave por frase, vermelha, 1,25 a 1,35 vez maior, tremida de 0,25 s; enchimento a 0,55 vez; nunca cobre rosto; empurrão de 4,5 % em cada palavra vermelha ou grande.

## Representação e piadas
20. De 23 batidas, 20 são personagens atuando a frase; ideia abstrata vira objeto ícone grande; sobreposição de jogo e internet para piadas; mapa é objeto físico.
21. Quantidades empilhadas, um item por palavra, com `pop`.
22. A última palavra de uma frase de piada recebe a maior mudança do plano.

## Som
23. Voz em primeiro lugar: efeitos cerca de 8 dB abaixo (50 a 70 % do narrador), estalo suave na maioria das trocas de pose e entradas, whoosh nos giros e inclinações, impacto nas batidas. Sem música. Sem sino, brilho ou jingle.

## Conferências automáticas do filme final
Resolução, quadros por segundo, áudio presente, duração do vídeo igual à da voz (até 0,15 s de diferença), sem quadro preto, sem imagem congelada por mais de 2,5 s, volume de cerca de -16 LUFS, pico verdadeiro. Rode `tools/qa_check.py` e `scripts/qa_video.py`.

## Limites honestos
Valores calibrados em um filme de referência e checados em três outros. Tempo, ritmo, formato e áudio passam; semelhança de pixel não (todo quadro é desenho novo). A aprovação final é a olho: olhe cada quadro antes de dizer que passou.
