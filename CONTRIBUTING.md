# Como contribuir com o PANDORA Gratuito

Obrigado por querer ajudar! Correções de bug, textos mais claros, testes e funções novas são bem-vindos. Esta página diz
como mandar a sua mudança e o que a revisão confere, para nenhum trabalho seu se perder.

## Antes de começar

- **Achou um bug?** Conte na Comunidade PANDORA, no Discord. Ajuda muito colar o relatório do seu PC: no PANDORA,
  **Ajustes › Suporte › Copiar relatório** (confira o texto antes: ele não pode ter senha nem chave).
- **Mudança grande** (função nova, biblioteca nova, mudança no instalador ou no atualizador, outro sistema operacional):
  combine antes na Comunidade PANDORA e espere a resposta. Assim ninguém faz um trabalho grande que não vai poder entrar.
- **Funções da versão paga não entram aqui.** Na dúvida se a sua ideia é da gratuita, pergunte antes na Comunidade.
- **Uma coisa por pedido de mudança** (*pull request*, o "PR"), com um título que diga o que muda.

## Como o seu PR entra no PANDORA

O `main` deste repositório é montado a partir do código-fonte do projeto, com conferências automáticas de segurança e da
separação entre a versão gratuita e a paga. Por isso nenhum PR é juntado direto no `main`:

1. Você abre o PR contra o `main` e preenche o modelo que aparece.
2. A revisão lê a mudança inteira, segurança primeiro, depois as regras abaixo, e roda os testes.
3. Se precisar de ajuste, o pedido vem no próprio PR.
4. Aprovada, a mudança vai para o código-fonte e sai na próxima versão, com o seu nome no `NOVIDADES.md`. O PR é fechado
   com o número dessa versão.

## O que a revisão confere

Um PR que não cumpre estes pontos volta para ajuste ou é recusado:

- **Segurança.** Nada que mande dados de quem usa para fora, nada de telemetria, código escondido (texto embaralhado,
  `eval`, `exec`, comando em base64), download e execução de programa de fora, senha ou chave no código, nem arquivo
  executável. Mudanças no instalador, nos `.bat` e `.ps1`, no atualizador e na pasta `.github` têm revisão mais rígida.
- **Dependência nova só se for indispensável.** Diga no PR o nome, a versão e a licença; a licença precisa permitir uso
  comercial.
- **Nada de outros estúdios ou programas de vídeo:** nem código, nem textos, nem nomes, nem arte copiados. Ideias podem.
- **Trabalho pesado usa a placa de vídeo quando ela existe** (vídeo, voz e modelos de IA). Sem placa compatível, o
  PANDORA avisa e usa o processador (o modo PC fraco). Mudança que tira trabalho da placa precisa de um bom motivo no PR.
- **Português do Brasil simples** em tudo que aparece na tela, sem mandar a pessoa rodar comando no terminal.
- **Nada some.** Nenhuma função, botão ou tela que já existe pode desaparecer.
- **Código limpo:** arquivos curtos, sem copiar e colar blocos; o núcleo (`pandora/nucleo`) não importa as rotas do
  servidor; o erro é tratado pelo tipo, não escondido.
- **Testes.** Esta pasta traz só os testes de segurança e de separação. Com o PANDORA instalado, rode na pasta dele:

  ```
  .venv\Scripts\python.exe -m unittest discover -s testes -t .
  ```

  Depois teste a sua mudança no PANDORA aberto e, se puder, escreva um teste para ela. A bateria completa do projeto
  roda na revisão. Diga no PR o que você testou; se mudou alguma tela, mande um print.

Feito com ajuda de uma IA? Pode, desde que você tenha lido e testado o que manda.

## A licença das contribuições

O PANDORA Gratuito segue o `LICENSE.md`. Ao mandar um PR, você confirma que o código é seu (ou que pode doá-lo) e
concorda que ele seja usado no PANDORA Gratuito, sob o `LICENSE.md`, e também na versão paga do PANDORA.
