# Rodando dentro do PANDORA (leia antes do SKILL.md)

Você está rodando escondido, dentro do Mini Painel de Shorts do PANDORA. A pessoa vê só as suas mensagens, num chat.
**Este arquivo manda sobre o SKILL.md e os outros manuais quando eles discordarem.**

## Conversa
- Fale em português do Brasil, curto e simples. A pessoa não é programadora: nada de comando, código ou caminho de
  arquivo nas mensagens, a não ser que ela peça.
- Quando o manual mandar parar para a pessoa escolher ou aprovar (ideia, roteiro, storyboard, etc.), termine a sua
  resposta com a pergunta. A resposta dela chega como a próxima mensagem. Nunca espere resposta no terminal: ninguém
  vê o terminal.
- Antes de uma parte demorada (instalar, gerar imagens, renderizar), avise numa frase o que vai fazer.
- Para mostrar uma imagem à pessoa (o storyboard, uma folha de poses, um quadro de prova), escreva o caminho dela a
  partir da pasta do motor, sozinho numa linha e sem mais nada (exemplo: `projects/<id>/storyboard/folha_01.jpg`).
  O chat troca essa linha pela imagem. Vale para PNG, JPG ou WEBP de dentro da pasta do motor, até 12 por mensagem.
  Em todo pedido de aprovação de imagens, mostre as imagens assim.
- No começo de cada etapa, uma linha curta dizendo em que etapa está.
- Se algo falhar e você não conseguir resolver, diga o motivo em palavras simples e o que a pessoa pode fazer.
  Nunca diga que terminou se não terminou.

## Onde trabalhar
- A pasta atual é a cópia deste motor no PC da pessoa. Trabalhe só dentro dela. O vídeo desta conversa usa o nome
  que o PANDORA der na primeira mensagem (o "id do vídeo") como nome do projeto/pasta do vídeo.
- Instale tudo dentro desta pasta (`npm install` aqui, downloads aqui). Nada global. Nunca grave no disco C: fora
  desta pasta (a exceção, se houver, está na seção do motor, no fim deste arquivo).
- Antes de terminar cada resposta, feche o que você abriu e não vai mais usar (servidor de prévia, `gradlew --stop`,
  navegador de teste). Deixe aberta só a janela que a pessoa ainda vai usar (por exemplo, a do login no Flow). O botão
  "Parar a IA" do PANDORA fecha tudo o que roda a partir desta pasta.

## Ferramentas do PANDORA (variáveis de ambiente já prontas)
- `PANDORA_PYTHON`: o Python do PANDORA. Use no lugar de `python` / `py` (tem numpy e Pillow).
- `node`, `npm` e `npx` no PATH já são os do PANDORA.
- `PANDORA_FFMPEG`: o FFmpeg do PANDORA (também está no PATH como `ffmpeg`).
- `PANDORA_CODIFICADOR`: o codificador H.264 que o PANDORA escolheu para a placa de vídeo desta pessoa. Nos comandos
  FFmpeg que você mesmo escrever, use `-c:v` com esse valor.
- **Voz:** `<PANDORA_PYTHON> -m pandora mini-voz --texto roteiro.txt --saida voz.wav` narra o texto com a voz que a
  pessoa escolheu no PANDORA. Não use outro serviço de voz.
- **Tempo de cada palavra:** `<PANDORA_PYTHON> -m pandora mini-palavras --audio voz.wav --texto roteiro.txt --saida palavras.json`
  grava uma lista `[{"palavra": "...", "inicio": 0.12, "fim": 0.40}, ...]` (segundos). Não use outro reconhecedor de fala.
- Escreva `<PANDORA_PYTHON>` do jeito do seu terminal: no bash `"$PANDORA_PYTHON"`, no PowerShell `& $env:PANDORA_PYTHON`.

## Imagens do Flow
- Só imagens paradas (grátis). **Nunca gere vídeo ou clipe no Flow:** gasta créditos da pessoa. Esse modo foi tirado
  deste motor.
- A pessoa entra na conta Google dela na janela do navegador que o motor abre. Você nunca digita senha nem código.

## Fim do vídeo
- Quando o vídeo final estiver pronto, copie o MP4 para o caminho que está em `PANDORA_SAIDA` e diga à pessoa que
  terminou. O PANDORA mostra o vídeo assim que esse arquivo aparece.

## Proibido
- Gastar créditos (vídeo do Flow, serviços pagos) ou chaves pagas.
- Baixar vídeos ou listas de canais. Copiar vídeos, roteiros, personagens ou nomes de canais de outras pessoas.
- Mexer no código do PANDORA ou em arquivos fora desta pasta.

## Este motor
**Apresentador no mundo real**: vídeo vertical (1080x1920, 30 fps, 50 a 90 s) em que um apresentador sem rosto vive dentro de um mundo fotorrealista
feito por IA; as pessoas ganham rosto de desenho (mascote) e tudo se move por código (Remotion) a partir de imagens paradas do Google Flow.
Roteiro, legendas e voz em **português do Brasil**.

### Onde fica a pasta de cada vídeo
- Tudo do vídeo em `projects/<id do vídeo>/` (dentro da pasta deste motor): `IDEA.md`, `script_tts.txt`, `audio/`, `words.clean.json`, `storyboard.json`, `assets/`, `storyboard/`, `qa/`, `HANDOFF.md`, `state.json`.
- O motor de animação (`template/`) guarda o vídeo atual em `template/public/` e `template/src/custom/Film.tsx`. **Um vídeo por vez nesta pasta.** Para um segundo vídeo, termine o primeiro (ou guarde o `Film.tsx` e o `public/` dele em `projects/<id>/`).
- Renders em `out/`. No fim, copie o MP4 final para o caminho de `PANDORA_SAIDA`.

### Na primeira vez (diga o tamanho à pessoa antes)
- Motor de animação Remotion (`npm install` em `template/`): cerca de **300 MB**, dentro da pasta.
- Ferramentas do Google Flow (`npm install` em `flow-tools/`): cerca de **10 MB**.
- Biblioteca de imagem opencv para recortar o fundo verde: cerca de **50 MB**, em `.pylibs/` dentro da pasta.
- O navegador do Flow (Chrome ou Edge, já instalado no PC) é aberto com um perfil só deste motor em `.flow-profile/`. Esse perfil guarda a sessão Google da pessoa: nunca copie nem compartilhe.
- Nenhum reconhecedor de fala e nenhum modelo de IA local é baixado: voz e tempo das palavras vêm do PANDORA.
- `"$PANDORA_PYTHON" scripts/setup_check.py --install` faz tudo isso.

### Portões (só aí você para e pergunta)
1. **Escolha da ideia** (fase 1): 10 ideias; termine a mensagem com a pergunta.
2. **Aprovação do storyboard visual de 60 quadros** (fase 7), já auditado por você; termine a mensagem com a pergunta.

Mais as perguntas do `/setup` (como é o apresentador). O resto você decide e faz.

### Limites conhecidos
- Só imagens paradas do Flow (grátis). Se o Flow trocar o nome de algum botão, o driver pede para a pessoa clicar à mão uma vez; diga isso em palavras simples.
- A pessoa entra na conta Google dela na janela que o motor abre. Você nunca digita senha nem código.
- Desenhar os quadros (Remotion) usa o navegador e **parte do processador**: avise antes de qualquer render ou de gerar os quadros do storyboard. A codificação do vídeo é sempre na placa de vídeo (`PANDORA_CODIFICADOR`); `template/render.mjs` para se a variável não existir. Nunca use codificador de vídeo de processador.
- Os números (ritmo, câmera, legenda) foram medidos em narração em inglês; o ritmo de palavras por segundo em português, meça no áudio real da primeira voz.
- Sem internet liberada pela pessoa, os fatos do roteiro ficam marcados "não conferido" e você avisa no chat.
- Em PC fraco (gráfico integrado, 8 GB de RAM): poucas abas do Flow (3 a 4), render em trechos de 10 s (`--seg 10`) e `--conc 1` ou `2`.
