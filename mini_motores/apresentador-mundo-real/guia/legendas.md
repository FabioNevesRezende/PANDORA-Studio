# Legendas

## Narrado: uma palavra por vez
- Uma palavra falada por vez, EM MAIÚSCULAS, branca, sans geométrica em negrito. A fonte do motor é a Montserrat Bold (licença livre SIL OFL 1.1; já está em `template/public/fonts/`).
- Altura das maiúsculas ~60 px num vídeo de 1080 de largura. Centro horizontal em x = 540. Centro vertical da faixa em y ~284 de 1920 (faixa de 254 a 314).
- Contorno escuro bem grosso (~22 px) com sombra suave, para ler sobre céu claro.
- A palavra troca na hora em que é dita, sem animação ou com um estalo de 1 a 2 quadros. Sem apagar entre palavras: segura a última palavra em pausas curtas (menores que 0,6 s).
- A pontuação fica ("POR QUÊ?"). Números sempre em dígitos ("20", "2:18", "28"); horário como é falado.
- Rostos do sujeito ficam abaixo de y 330, para nunca ficarem sob a legenda.
- Os instantes das trocas vêm do tempo das palavras (`words.clean.json`).

## Esquete: frase digitada
- Caixa normal (não maiúsculas), branca com contorno preto de 3 a 4 px, cerca de 38 a 42 px, centralizada em y ~1210 (terço de baixo); no máximo duas linhas.
- As palavras entram acumulando conforme são faladas. A grafia e a censura de quem fala ficam (asteriscos).
- **Etiqueta de título**, só no esquete: texto preto numa caixa branca de cantos arredondados, no centro do alto, nos primeiros 8 a 10 s, escrita como a pergunta do vídeo.

## Cartões de fato
Número gigante branco com sombra (porcentagem, por exemplo) e, no fim, título vermelho em negrito sobre foto em preto e branco. Só no desfecho. É o único texto além da legenda e da etiqueta.

## Conferência rápida
- Uma palavra só na tela (narrado)? Maiúscula? Branca com contorno?
- Centro em y ~284 e x 540? Nenhum rosto acima de y 330 invadindo a faixa?
- Números em dígitos? Palavrão com asteriscos?
- A troca bate com a palavra falada (erro menor que 0,1 s)?

## Exemplo inventado
Fala: "Eram 14 padeiros, mas só um tinha a chave."
Telas em sequência: ERAM, 14, PADEIROS, MAS, SÓ, UM, TINHA, A, CHAVE. (cada uma entra no instante da palavra falada.)
