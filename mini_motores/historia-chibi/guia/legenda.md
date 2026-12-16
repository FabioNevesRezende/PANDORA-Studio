# Legenda palavra por palavra

Vídeo vertical 1080 x 1920. Os números já estão em `engine/src/kit/captions.tsx`; este guia diz como usar.

## Fonte e tamanho
- Rubik ExtraBold (peso 800), tudo em maiúsculas; o motor traz o arquivo da fonte.
- Altura da maiúscula cerca de 42 px em 1080 de largura (cerca de 2,2 % da altura do quadro); corpo de 60 px no código.
- Preenchimento branco; contorno escuro de cerca de 3 px medido (6 px no código, com o contorno atrás do preenchimento); sombra suave.
- Centro horizontal x = 540. Vertical entre 52 % e 72 % da altura, conforme onde estão os rostos: sempre sobre área calma, NUNCA sobre um rosto. Cada plano define a altura (`capY`).
- Rótulos desenhados dentro da arte (placas, faixas) são letra à mão e não usam essa fonte.

## Como aparece
- Cada palavra surge no instante em que é falada e se acumula numa página. A página limpa na pontuação ou quando passaria de cerca de 19 caracteres por linha (pode quebrar em 2 linhas). Página de 4 a 7 palavras e até cerca de 30 caracteres.
- UMA palavra-chave por frase fica vermelha (faixa #d92020 a #e0201b), de 1,25 a 1,35 vez maior, com tremida de 0,25 s (2 a 3 quadros).
- Palavras de enchimento ficam pequenas (0,55 a 0,6 vez).
- A cada palavra vermelha ou grande, a câmera dá empurrão de 4,5 % que assenta em 0,3 s.
- O destaque vem de `public/emphasis.json` (índice da palavra -> `red`, `big`, `small` ou `redbig`).

## Regras
- Nunca cobrir rosto. Nunca texto longo na tela, só a legenda.
- O texto vem de `public/words.json`; a pontuação da palavra decide onde a página limpa.
- Palavra-chave = o que ameaça, surpreende ou fecha a piada (guia/storyboard.md, T4).
