# Qualidade: padrão mensurável e checagem quadro a quadro

## Formato e tempo
- 1080x1920, 30 fps, 50 a 90 s. Prévia 480x852 a 30 fps; final 1080x1920 a 30 fps.
- Narração ~235 palavras por minuto (medida em inglês; em português, meça no áudio), nenhuma pausa maior que 0,35 s; volume ~-14 LUFS, voz em primeiro.
- Narrado: um corte seco a cada 2,3 a 2,8 s (janela medida: 22 cortes em 60 s, mediana 2,5 s, maior 5,4 s). Esquete: um corte a cada 1,5 a 2,0 s, cada fala um plano.
- Eventos visuais (corte, mudança de estado, rabisco, entrada; troca de legenda não conta): pelo menos um a cada 1,2 s.
- Sem transição de editor. As "transições" são só movimentos de câmera: abertura com recuo (1,33 para 1,0 em 0,2 s), recuo (~1,2 para 1,0 em 0,25 s), passagem de câmera (0,28 s com borrão).

## Câmera
Todo plano se move. Empurrões de 4 a 11% na curva medida. Tremor de busca e de impacto conforme `camera-e-movimento.md`. Distância de câmera pelo papel do plano: close em retrato para o "você" na cama, plano aberto para escala, visto de cima para multidões. Desfoque de 1 a 3 px no cenário quando o sujeito está perto.

## Quadro
Pilha 2,5D (cenário, vida ao fundo, apresentador, sujeito, oclusor, no máximo um rabisco, legenda). Um ponto focal. Rosto do sujeito abaixo da faixa da legenda (y > 330). Apresentador nunca cobre o sujeito. Ordem física: cobertor sobre as pernas, gente atrás de grade, barco atrás de amurada.

## Personagens
Corpos fotorrealistas com rosto de mascote plano (bege uniforme, contorno muito grosso, cabelo plano, olhos brancos de pupila pequena); nunca rosto realista nem borda branca; de costas, nuca plana de desenho. Expressões trocam na palavra. Quem está parado respira e balança. Quem anda segue um caminho, olha para onde anda e entra e sai fora da tela ou atrás de oclusor. Ninguém some, repete ou anda de costas.

## Mundo
Pelo menos um movimento do mundo em todo plano sem ação de personagem (água subindo, onda, algo descendo em cordas, objeto inclinando, balanço, multidão empurrando).

## Legenda
Uma palavra por vez, maiúsculas, branca, Montserrat Bold, contorno ~22 px, altura ~60 px, centro em y ~284. Números em dígitos.

## Saída limpa
Sem borda verde, sem marca do gerador, sem duplicatas, sem objeto cortado pela metade ou flutuando; todo mundo apoiado num chão.

## Roteiro
Rubrica de `voz-do-roteiro.md` com nota mínima 8 em cada item; fatos conferidos em duas fontes; a última linha paga o gancho; sem saudação, sem nome de canal, sem chamada.

## Checagem quadro a quadro
Escreva `qa/QA.md` com uma linha por item, PASS ou FAIL e o segundo em que ocorre.
1. Ninguém some, aparece de repente ou pisca (troca de pose mais próxima que 0,4 s conta como pisca).
2. Ninguém anda de costas: direção da caminhada = direção do olhar.
3. Ninguém vai e volta em laço.
4. Ordem física correta (pernas, grade, barco; oclusores na frente).
5. Sem duplicatas, sem objeto cortado ou flutuando, todos no chão.
6. Rosto de mascote em todo o elenco; sem rosto realista, sem borda verde, sem marca do gerador.
7. Distância de câmera e desfoque conforme o papel do plano.
8. Algo se mexe em todo segundo; impactos tremem; legenda na palavra certa.
9. Final: última palavra, última imagem, sem encerramento.
Se algum item falhar: conserte e confira de novo. Quem aprova é você, antes da pessoa ver; a pessoa nunca deve ser a primeira a achar um erro.

## Exemplo inventado de linhas do QA
- 1 PASS (nenhuma troca de pose abaixo de 0,4 s)
- 2 FAIL 23,4 s: o carteiro anda para a direita olhando para a esquerda; espelhar a imagem.
