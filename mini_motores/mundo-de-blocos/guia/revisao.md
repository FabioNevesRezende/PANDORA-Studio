# Guia do passo 9: lista de conferência antes de mostrar

Rode esta lista no roteiro e no plano de imagens ANTES de mostrá-los à pessoa, e de novo no corte final. Marque cada item; o
que falhar, conserte antes de mostrar.

## Tema
- [ ] Um jogador normal quer isso ou discute isso (não é só um fato esperto).
- [ ] A resposta não se adivinha pelo título.
- [ ] Não repete o ângulo de um vídeo já conhecido; se o tema já foi feito, a virada é outra.

## Roteiro
- [ ] A frase um tem o número ou a curiosidade, sem preâmbulo.
- [ ] O ritmo combina com a duração planejada (a estimativa de palavras por segundo foi conferida contra o áudio real) e
      `scripts/check_script.py` passa sem nenhum FAIL.
- [ ] Toda afirmação tem fonte registrada, é verdadeira como escrita, para a edição e a versão informadas.
- [ ] Sem palavras de hesitação, sem inícios de frase repetidos, muletas no máximo duas vezes.
- [ ] Termina em virada ou piada com soco físico; sem despedida.

## Imagem
- [ ] Quadro 0: a voz começa, o sujeito está grande e livre, algo se move em até 0,5 s.
- [ ] A imagem de cada frase mostra exatamente o que ela diz, naquele momento.
- [ ] Toda afirmação tem uma visualização que a mostra. Toda coluna "o que é construído" está preenchida e a coisa aparece;
      se a pessoa pediu props ou gráficos, toda linha tem um.
- [ ] Toda frase que descreve uma ação mostra essa ação, na palavra. Ações nomeadas aparecem inteiras (causa e resultado,
      com som).
- [ ] Nenhuma ação antes da frase dela e nenhuma uma batida atrasada; sem tempo morto no início de nenhum plano.
- [ ] A lógica fecha: sem itens vindos do nada, sem buracos em espaços "fechados", sem teleporte, sem atravessar parede.
- [ ] Nenhum gráfico repete as palavras. Nada de interface genérica que não é do jogo, caixas de arame grossas ou pausas do
      jogo. Gráficos na fonte do jogo, no código de cor, cada um na palavra ou até 0,25 s antes.
- [ ] Cortes a cada 1,5 a 2 s em mudanças de ideia. Transições abaixo de cerca de 10 % dos cortes (giros no máximo cerca de
      3; flash = tempo passa; borrão de zoom = mergulho num detalhe). Uma câmera por ação (a mesma ação nunca aparece duas
      vezes).
- [ ] Câmera: ou se move (cerca de 0,45 s, suavização igual, quase sempre aproximar ou afastar) ou trava. Sem deriva lenta. O
      gancho tem o movimento mais rápido.
- [ ] Enquadramento: sujeito com cerca de 30 a 40 % da altura, centrado, gráfico acima, legenda abaixo. 60 % ou mais só em
      cerca de 1 plano em 5 (mais o gancho). Contadores mudam no evento físico.
- [ ] O final mostra o personagem ou a piada, e o último quadro É a piada.
- [ ] Tudo que a pessoa pediu (estilo, props, duração) foi atendido; os padrões nunca passam por cima do pedido dela.

## Somente no corte final
- [ ] Cada câmera exportada disse OK ou WARN na linha `smooth:` (nenhum FAIL), e cada segundo com WARN foi visto quadro a
      quadro.
- [ ] `engine/tools/check_smooth.py <video>.mp4` passa: sem quadros congelados, sem quadro voltando, sem câmera aos trancos. Se
      algo for marcado, anote os segundos.
- [ ] Olhou o `<saida>_cuts.png` e viu o primeiro segundo quadro a quadro.
- [ ] Loudness perto de -14 LUFS; última frase tão alta quanto as outras.
- [ ] Sem flashes pretos, travadas ou quadros perdidos no fim.
- [ ] Legendas legíveis no celular, nunca cobrindo a ação-chave.
- [ ] Título curto: o desejo mais o gancho, sem isca que o vídeo não paga.

## Como reportar à pessoa
1. Os **três piores problemas primeiro**, cada um com a correção que você fez ou propõe.
2. Depois o resto da lista.
3. Nunca diga "ficou ótimo". A resposta útil é a lista do que ainda está fraco, e os limites conhecidos (legendas sem acento,
   máquina fraca lenta, recurso experimental usado).

Ordem de conserto: ajuste de câmera com `--export`; problema de tempo com novo corte; regravar a cena só quando nada mais
resolver.
