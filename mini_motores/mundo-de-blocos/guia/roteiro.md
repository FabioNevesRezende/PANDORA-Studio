# Guia dos passos 2 a 4: fatos, roteiro e revisão do texto

O roteiro é em português do Brasil e é lido pela voz do PANDORA. Siga as três partes, nesta ordem.

## Parte 1 (passo 2): fatos
1. **Toda afirmação e todo número tem fonte**: a página da wiki do jogo com a seção, ou um teste dentro do jogo com os
   comandos usados. Resultado de busca ou resposta de fórum é pista, não fonte (muitas vezes é de versão antiga).
2. **Anote edição e versão** a que cada fato se aplica. Java e Bedrock diferem em várias regras, e a dificuldade (fácil,
   normal, difícil) também muda números: diga qual.
3. **Faça a conta e mostre.** Exemplo: chance de 1 em 20 duas vezes seguidas = 1 em 400.
4. **O que não foi confirmado** fica marcado como NÃO CONFIRMADO e fica fora da narração.
5. **Prove no jogo o que der**: escreva um plano pequeno de teste, grave com `scene.py run <plano> --record` e leia o
   `log.json` (níveis de xp, durabilidade, vida, distâncias e tempo de pavio estão no log). Número que o jogo não confirmou
   não entra no roteiro.

Entregue uma lista curta: afirmação, número, fonte, versão, como foi provado.

## Parte 2 (passo 3): escrita
**Abertura**
- O gancho é a primeira frase, sem silêncio antes, sem cumprimento e sem apresentação.
- A primeira frase leva o número chocante ou a curiosidade em aberto.
- Os primeiros 0,7 s decidem a retenção: voz no quadro 0, personagem grande, algo acontecendo cedo (algo visível em até
  0,5 s; isso é planejado no passo das imagens).

**Tamanho e ritmo**
- Em inglês, 3,8 a 4,0 palavras por segundo (50 s dão cerca de 200 palavras; 30 s, cerca de 115). **Para português esse
  número NÃO foi medido.** Use a estimativa de cerca de 3 palavras por segundo e corrija pelo áudio real que a voz do PANDORA
  gerar. O áudio final manda nos tempos.
- Um fato simples pede 80 a 95 palavras (cerca de 25 s). Mito ou história pedem 100 a 200. Passou de 95 palavras: cada
  frase precisa de uma imagem nova.
- Pausas entre palavras de no máximo cerca de 0,35 s. O vídeo acaba até 0,5 s depois da última palavra.

**Estilo da frase**
- Uma ideia por frase. Frases curtas e planas. Números que dá para imaginar. Lista de três itens pode ir rápido.
- Escreva para o ouvido: sem dois-pontos, sem ponto e vírgula, sem parênteses.
- Fale com "você". Nos roteiros que funcionam, "você" ocupa cerca de 4 a 8 % das palavras.
- A cada 4 a 6 s, uma virada ("mas...", "só que..."), e cada uma inverte o que o espectador acabou de pensar.
- Só afirmação segura: nada de "talvez", "acho que", "ainda não se sabe". Sem certeza, corte a linha.
- **Toda frase dita é literalmente verdadeira.** Exagero só na imagem, e a descrição do vídeo diz que é recriação.
- Sem fato lateral (outra mecânica que não é o ponto) e sem passeio por biomas ou estruturas.
- Números e unidades: escreva como a voz deve FALAR ("três mil e duzentos", não "3.200" se a voz tropeçar). Algarismos
  romanos confundem a voz: escreva por extenso. Faça um teste curto de como a voz lê números antes do roteiro todo.

**Final**
- Uma virada ou piada que muda o sentido do vídeo, de preferência seguida de um soco físico (a última palavra cai junto com
  algo na tela). A última imagem é a piada. Sem despedida e sem pedir inscrição.

**Estruturas por formato**
| Formato | Esqueleto |
|---|---|
| Passo a passo | gancho, passo 1, passo 2, passo 3, resultado com o número, virada final |
| Escada | gancho, "você faz X", "mas jogadores melhores...", contra-ataque com uma mecânica; repete 4 a 5 vezes; final de piada |
| Preso com um item só | "você está preso em [lugar], só tem [coisa]", problema, mecânica surpreendente, novo problema; no fim uma linha curta com o custo |
| Mais raro | gancho com o número final, subida do comum ao raro, virada: é mais raro do que se imaginava |
| Mito | "você acha X", "na verdade é Y", prova, virada |

O espectador DENTRO do problema (cair, ficar preso, ser atacado) funciona melhor que lista de curiosidades ou história só
assistida. Um quebra-cabeça em que o espectador pode discordar gera comentários.

**Exemplo inventado de abertura (só para calibrar o tom):** "Você cai de duzentos blocos e sobra meio coração. O truque
dura um segundo, e quase ninguém o usa." (duas frases, número na primeira, curiosidade em aberto, "você" logo de início).

## Parte 3 (passo 4): revisão do texto
1. Salve como `roteiro.txt`, uma frase por linha, e rode `"$PANDORA_PYTHON" scripts/check_script.py videos/<id>/roteiro.txt`.
   Corrija todo FAIL e pense em todo WARN.
2. Depois confira à mão e registre o que achou e corrigiu em `4-revisao.md` (arquivo que você cria por vídeo):
   1. Duas frases seguidas não começam com a mesma palavra. Palavras muleta ("mas", "então", "agora", "na verdade") no
      máximo uma ou duas vezes no roteiro todo.
   2. Nenhuma palavra repetida na mesma frase sem motivo.
   3. Cada afirmação é verdadeira exatamente como escrita (nada de "mais rápido que tudo" se existe algo mais rápido).
   4. Cada instrução diz COMO (quantidade e posição), não "construa o golem".
   5. Leia em voz alta na velocidade da narração. O que trava você, trava a voz.
3. Cada vez que o roteiro mudar, mostre de novo **como um bloco único**, nunca "a versão de 8 linhas" nem só o trecho
   alterado.
4. **A pessoa aprova o roteiro antes de qualquer filmagem.** Termine a mensagem com a pergunta.
