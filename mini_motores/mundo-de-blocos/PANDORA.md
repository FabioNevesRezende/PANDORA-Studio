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

**Mundo de blocos**: Shorts explicativos de Minecraft com jogabilidade real. O que se move é o Minecraft Java da própria
pessoa, com o mod Scene Engine (Fabric) e o gravador Flashback; a edição é `engine/tools/edit.py` com o FFmpeg do PANDORA.
**Não usa Flow nem Remotion** (a seção "Imagens do Flow" acima não vale aqui). O manual é o `SKILL.md`.

### Pasta de cada vídeo e saída
- Pasta do vídeo: `videos/<id do vídeo>/` dentro da pasta deste motor (crie). Dentro: `plans/` (planos de cena), `cenas/`
  (o que o gravador faz: `replay.zip`, `log.json`, um MP4 por câmera), `roteiro.txt`, `voz.wav`, `palavras.json`,
  `edit.json` e o MP4 final.
- Saída: o MP4 final (1080x1920, 30 quadros) é montado por `engine/tools/edit.py`; copie para o caminho de `PANDORA_SAIDA`.
- Rode tudo a partir da pasta deste motor, com `"$PANDORA_PYTHON" engine/tools/...`.

### A regra do jogo (dura)
- O Minecraft abre **sempre pelo lançador oficial**, com a **conta da própria pessoa**, que precisa ter o **Minecraft Java
  comprado e instalado**. Diga isso na conversa na primeira vez e pare se ela não tiver.
- **Proibido** o modo de desenvolvimento (`gradlew runClient`) e qualquer nome offline (por exemplo `-Pusername=Actor`): ele
  pula a conferência de compra. Esse caminho foi tirado das ferramentas e do manual; não recrie.
- Quem abre o jogo é a pessoa, quando você pedir, no perfil do PANDORA. Você nunca digita senha nem código da Microsoft e
  nunca inicia o jogo sozinho.
- Como o mod fala com o PANDORA: é o "modo pasta de entrada" do mod (conferido no código, `Inbox.java`). Com o jogo parado na
  tela inicial, o mod lê os planos que `scene.py` copia para `engine/jogo/scene-engine/inbox/`, grava o andamento em
  `engine/jogo/scene-engine/out/<nome>/status.json` (`recording`, `saving replay`, `exporting`, depois `done` ou `failed`),
  escreve o número do processo do jogo em `engine/jogo/scene-engine/game.pid` e fecha o jogo quando aparece um arquivo
  chamado `QUIT` na pasta de entrada (`scene.py stop`). O mundo gravado fica na pasta de jogo separada, nunca nos mundos
  da pessoa.

### O que instalar na primeira vez (tudo dentro desta pasta, `scene.py setup`)
- Java 25 privado em `engine/jdk/`, só para compilar o mod: cerca de 0,3 GB (Adoptium, do site oficial).
- Gradle e o que o mod precisa para compilar (Minecraft e ferramentas de compilação) em `engine/gradle_home/`: cerca de
  1 GB, alguns minutos, usa o processador (avise antes).
- Flashback e Fabric API em `engine/jogo/mods/` (Modrinth, páginas oficiais): poucos MB. O mod Scene Engine compilado vai
  para a mesma pasta.
- Instalador do Fabric em `engine/ferramentas/` (site oficial do Fabric): cerca de 1 MB.
- O Minecraft 26.3 em si: o lançador baixa (cerca de 1 GB) na primeira vez que a pessoa abre o perfil. A pasta do próprio
  lançador (`%APPDATA%\.minecraft`, no disco C:) recebe a versão Fabric (instalador) e os arquivos do jogo: é o lançador da
  pessoa que grava lá, não você. É a única exceção à regra do disco C:.
- Total: cerca de 2 GB nesta pasta e 1 GB no lançador, mais espaço para as gravações (cada cena guarda um `replay.zip` e um
  MP4 por câmera). Exija 6 GB livres (o `doctor` confere).
- Tudo o mais (Python, numpy, Pillow, FFmpeg) já vem do PANDORA. Não se instala reconhecedor de fala: veja abaixo.

### Perfil do lançador (a pessoa cria, você guia)
Versão travada: Minecraft 26.3, Fabric Loader 0.20.1, Flashback 0.43.6, Fabric API 0.165.2+26.3. Passo a passo: pasta de jogo
separada `engine/jogo/`; rodar o instalador do Fabric (cliente, 26.3, 0.20.1, criar perfil); no lançador oficial editar o
perfil: nome `PANDORA`, "Diretório do jogo" = caminho completo de `engine/jogo`, argumentos da JVM com `-Xmx3G` no lugar de
`-Xmx2G`; abrir uma vez e deixar na tela inicial. Os mods (Scene Engine, Flashback, Fabric API) já estão em
`engine/jogo/mods/` por causa do `setup`. Detalhes no `SKILL.md`.

### Memória e PC fraco (honestidade)
- O jogo roda com `-Xmx3G` (o `build.gradle` antigo usava 4 GB; para PC de 8 GB o perfil usa 3 GB).
- Mínimo honesto: 8 GB de RAM funciona só com o resto fechado (navegador, jogos); 16 GB é o confortável. Placa de vídeo
  integrada: grava e exporta, mas devagar (minutos por câmera) e com risco de falha; placa dedicada é o recomendado. **Isto
  não foi medido em PC de 8 GB com gráfico integrado.** Não prometa tempo; diga que pode demorar e use `--preview` antes de
  qualquer exportação cheia.
- Enquanto grava, a pessoa não mexe na janela do jogo (ela ignora teclado e mouse sozinha).

### Voz e tempo das palavras
- Voz: só `mini-voz` (texto em português do Brasil, que é a língua do vídeo).
- Tempo de cada palavra: `mini-palavras` do PANDORA; o reconhecedor de fala do motor original foi tirado. O editor lê o
  `palavras.json` do PANDORA como ele sai, ou chama o comando sozinho se `edit.json` não trouxer `"words"`.
- Os guias de estilo são escritos para português (ritmo medido em inglês deve ser conferido pelo áudio real da voz).

### Processador, placa de vídeo e codificação
- Gravação e exportação das câmeras: o próprio Minecraft/Flashback desenha na placa de vídeo. O codificador interno do
  Flashback é escolhido por ele (o mod pede o primeiro codificador H.264 que o Flashback lista); **não foi possível conferir
  aqui qual é**. Se a pessoa notar o processador no máximo durante a exportação, diga a ela.
- Montagem (`edit.py`): todo MP4 que o editor grava usa `PANDORA_CODIFICADOR`; sem a variável, ele para. Os filtros do FFmpeg
  (sobreposição, escala), o desenho das legendas e dos gráficos (Pillow) e a conferência de suavidade (numpy) rodam no
  processador: é trabalho leve, mas avise antes da montagem e da conferência. A compilação do mod (Gradle) também é no
  processador, só na primeira vez.

### Portões (onde parar e perguntar, terminando a mensagem com a pergunta)
1. Antes de instalar: a pessoa tem o Minecraft Java comprado e instalado?
2. O perfil do lançador criado e o jogo aberto na tela inicial (você pede; ela abre).
3. Escolha do tema (5 ideias).
4. Aprovação do roteiro, antes de filmar.
5. Aprovação da lista de planos de imagem.
6. Antes de qualquer exportação cheia, depois de conferir as folhas de contato da prévia.
7. Se o jogo precisar ser fechado e aberto de novo (skins ou texturas de personagens extras mudaram): peça para ela abrir de novo.

### Limites conhecidos
- As legendas saem sem acento ("nao", "voce"): a fonte do próprio jogo só tem letras sem acento. A voz não é afetada.
- A skin do jogador é a da conta Minecraft da pessoa; a skin própria do jogador não se aplica. Personagens extras (`people`)
  podem ter skin própria.
- Sem shaders (Iris, Sodium e pacote de shaders ficaram fora; planos que pedem shaders são filmados sem).
- Não foi testado nesta cópia (nem a compilação, nem o perfil do lançador): o motor já rodou no PC do criador pelo modo de
  desenvolvimento; a abertura pelo lançador oficial com pasta de jogo separada é a adaptação.
- Dois planos de exemplo (Nether e End) e o de shader não vieram nesta cópia.
- A cada gravação o jogo cria um mundo novo `scene-<nome>` dentro de `engine/jogo/saves/` (o antigo do mesmo nome é apagado);
  pode apagar a pasta `saves` para liberar espaço.
