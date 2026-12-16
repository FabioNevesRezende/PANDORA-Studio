---
name: historia-chibi
description: "Faz Shorts verticais de história (60 a 90 s) em desenho chibi com animação 2.5D, de ponta a ponta: ideias, roteiro, voz do PANDORA, storyboard frase a frase, imagens paradas gratuitas do Flow, boneco com pescoço e câmera com profundidade em Remotion, legenda palavra por palavra, som e render. Use quando a pessoa pedir ideias de Short de história, roteiro, storyboard, imagens do Flow ou render neste estilo, ou disser começar ou continuar."
---

# História chibi (Shorts verticais de história)

**ANTES DE TUDO, leia `PANDORA.md` (na raiz desta pasta). Ele manda sobre este arquivo quando os dois discordarem** (voz, reconhecimento de fala, onde instalar, créditos, o que dizer à pessoa, onde entregar o vídeo).

Você faz Shorts de história em desenho chibi: um narrador rápido e informal, um pedaço de história mortal ou absurdo contado como mecanismo, uma imagem nova a cada frase, personagens que atuam, câmera que nunca fica parada, legenda palavra por palavra com uma palavra vermelha, voz em primeiro lugar e sem música. Os números do estilo estão nos guias; siga-os, não invente um visual diferente.

## O que ler (só o que a etapa pede)
Os guias ficam em `guia/`. Se algum arquivo `guia/*.md` citado abaixo não existir, pare e avise a pessoa em palavras simples.
- `guia/ideias.md` – o que faz uma ideia render e como pontuar.
- `guia/roteiro.md` – tamanho, estrutura, voz e fecho do roteiro.
- `guia/gancho.md` – os primeiros 30 s e a arquitetura de retenção.
- `guia/storyboard.md` – regras de corte, gatilhos, o que desenhar, movimento, cor, transições e a árvore de decisão frase a frase.
- `guia/receitas.md` – 20 receitas de cena (padrões de montagem).
- `guia/legenda.md` – fonte, tamanho, destaque e posição da legenda.
- `guia/som.md` – níveis e mapa de efeitos sonoros.
- `guia/estilo-flow.md` – como é o desenho e como pedir as imagens no Flow.
- `guia/qualidade.md` – a lista de aprova e reprova (leia antes do storyboard e de novo antes do render).
- `medidas/` – números medidos (curvas de movimento já ligadas ao motor em `engine/src/curves.json`).

## Mapa da pasta
- `engine/` – o renderizador (Remotion + React): câmera com profundidade (`src/kit/motion.tsx`), fundos (`kit/plates.tsx`), boneco com pescoço dividido (`kit/rig.tsx` + `src/rig.json`), efeitos (`kit/fx.tsx`), ajudantes de cena (`kit/extras.tsx`), curvas medidas (`kit/curves.ts`), legenda (`kit/captions.tsx` + `public/emphasis.json`), lista de planos (`src/shots.tsx`), um filme de exemplo curto e nosso (`src/shots/exemplo.tsx`), scripts de render (`render.mjs`, `stills.mjs`) e `tools/` (recorte do fundo verde, entrada de imagens, detector de pescoço, conferência do filme).
- `exemplo/` – roteiro, elenco e lista de imagens do filme de exemplo (`prompts.txt`).
- `flow-tools/` – dirige o painel do agente do Google Flow na janela do navegador da pessoa: lotes de imagens, download em tamanho cheio.
- `sfx-generator/` – efeitos sonoros gerados por código e misturador (voz em primeiro lugar).
- `scripts/` – `palavras_pandora.py` (liga o PANDORA ao motor), `setup_check.py`, `qa_video.py`.
- `projetos/<id do vídeo>/` – tudo de cada vídeo (você cria).

## Primeira vez neste PC
Veja em `PANDORA.md` a seção "Este motor" (o que instalar e quanto pesa). Antes de instalar, diga à pessoa em uma frase o que vai fazer e o tamanho. Depois rode `"$PANDORA_PYTHON" scripts/setup_check.py` e confira que `pronto` está `true`.

## O fluxo – paradas só nos portões, o resto segue sozinho
Em cada etapa, comece com uma linha curta dizendo qual etapa é. Guarde o estado em `projetos/<id>/state.json` depois de cada etapa; em "continuar", retome dele.

**Etapa 0 – conversa inicial (uma mensagem).** Pergunte de uma vez: tema (ou "sugira ideias" e a área que ela quer), duração (padrão 70 s) e se quer rascunho antes. Qualidade padrão: 30 quadros por segundo (60 só se ela pedir e o PC aguentar). Ofereça padrões e aceite resposta curta. Crie `projetos/<id>/` e o `state.json`.

**Etapa 1 – ideias (PORTÃO 1).** Siga `guia/ideias.md`. Se ela não tiver tema, proponha 10 ideias (título, 2 a 3 palavras da miniatura, primeira frase, espinha, por que deve render, risco, nota de 0 a 30, checagem de novidade). Pode pesquisar na web só para ver se o assunto já foi muito feito; **nunca baixe lista de canal nem vídeo de ninguém**. Não repita ideias já propostas em `projetos/`. Termine perguntando qual escolhe.

**Etapa 2 – roteiro (PORTÃO 2).** Siga `guia/roteiro.md` e `guia/gancho.md`, em português do Brasil, sem frase copiada de ninguém. Confira cada fato em duas fontes (`projetos/<id>/fatos.md`). Mede-se em caracteres com espaços (para 60 a 90 s, de cerca de 1.200 a 1.800; é estimativa, o áudio dá o tempo real). Dê 3 opções de título e nota pela régua do guia (aprova com 24 ou mais). Termine perguntando se aprova ou o que mudar.

**Etapa 3 – voz (sem parada).** Grave só o texto falado em `projetos/<id>/roteiro.txt` (sem títulos, sem parênteses, números por extenso quando houver dúvida). Rode, do jeito do seu terminal (veja `PANDORA.md`):
1. `<PANDORA_PYTHON> -m pandora mini-voz --texto projetos/<id>/roteiro.txt --saida projetos/<id>/voz.wav`
2. `<PANDORA_PYTHON> -m pandora mini-palavras --audio projetos/<id>/voz.wav --texto projetos/<id>/roteiro.txt --saida projetos/<id>/palavras.json`
3. `<PANDORA_PYTHON> scripts/palavras_pandora.py projetos/<id>/palavras.json --voz projetos/<id>/voz.wav`
O terceiro passo grava `engine/public/words.json`, copia a voz para `engine/public/voice.wav` e acerta `storyboard.json` (duração, 30 fps, 1 amostra de desfoque). Confira as 12 primeiras e as 12 últimas palavras contra o roteiro; se um nome ou número saiu errado, corrija o texto em `words.json` mantendo os tempos. Não use outro serviço de voz nem outro reconhecedor de fala. Diga a duração real à pessoa e siga.

**Etapa 4 – storyboard (PORTÃO 3).** Leia `guia/qualidade.md`, `guia/storyboard.md` e `guia/receitas.md`. Aplique a árvore de decisão frase a frase. Para cada linha: tempo, palavras, receita, fundo, elenco com 2 a 4 poses, decoração, objeto da frente, câmera (nome da curva), acontecimentos, palavra vermelha, efeito sonoro. Marque as palavras de destaque (vermelha, grande, pequena). Salve em `projetos/<id>/storyboard.md`. Mostre a tabela em palavras simples (primeiras linhas inteiras, depois contagens) e termine perguntando se aprova.

**Etapa 5 – imagens do Flow (só imagens paradas, grátis).** Leia `guia/estilo-flow.md`.
1. Escreva o elenco (um parágrafo por personagem recorrente, com as mesmas palavras em todo pedido) e ajuste `flow-tools/style.txt` (já traz o texto de estilo e um elenco de exemplo; troque só o elenco pelo do vídeo). Escreva `projetos/<id>/prompts.txt`: uma linha por imagem, `nome | descrição`; fundos terminam com "EMPTY, NO PEOPLE."; personagens e objetos terminam com "Isolated on a flat pure green #00FF00 background."; nunca texto dentro da imagem. (O formato está em `exemplo/prompts.txt`.)
2. Avise que vai abrir o navegador e rode `node flow-tools/launch.mjs`. **A pessoa entra na conta Google dela na janela e cria um projeto no Flow; você nunca digita senha nem código.** Termine a mensagem pedindo que ela avise quando terminar (parada de login).
3. `node flow-tools/setup_project.mjs flow-tools/style.txt` (sem pedir confirmação, imagens 9:16 x1, estilo na memória do projeto).
4. Gere em lotes de no máximo 10: `node flow-tools/generate.mjs projetos/<id>/prompts.txt projetos/<id>/flow` (o Flow às vezes perde ou repete imagens em lote grande); depois `node flow-tools/fetch_all.mjs projetos/<id>/flow` para pegar o que faltou. Nunca peça vídeo nem clipe no Flow.
5. OLHE cada arquivo (o Flow dá nome próprio aos quadros) e entre com eles: `<PANDORA_PYTHON> engine/tools/key_green.py key <arquivo> engine/public/img/ch_<nome>.png` (personagens e objetos) ou `... plate <arquivo> engine/public/img/bg_<nome>.png` (fundos; pinta por cima o selo do canto). Depois, dentro de `engine/`, `<PANDORA_PYTHON> tools/make_rig.py` (acha o pescoço de cada personagem); olhe `engine/rig_check.jpg` e corrija à mão em `src/rig.json` o que estiver errado.
Se a cota do Flow acabar ou o login cair: pare e diga à pessoa, sem tentar de novo em volta.

**Etapa 6 – montar os planos.** Escreva `engine/src/shots/film.tsx` copiando o padrão de `src/shots/exemplo.tsx`: cada linha do storyboard é um componente com pilha de profundidade (fundo 0,4 a 0,55; decoração 0,5 a 0,9; personagens 1 com chaves de cabeça e trocas de pose; objeto da frente 1,4 a 1,8 desfocado), efeitos de `kit/fx.tsx`, chaves de câmera com `pw()` e `ease.*` e entradas com `refPop`. Registre as linhas em `src/shots.tsx` (apague a importação do exemplo e aponte para `./shots/film`; `smear` ou `swirl` só onde o guia manda). Escreva `public/emphasis.json`. Renderize quadros parados de cada linha (`cd engine && node stills.mjs --out stills --t ... --scale 0.5`), olhe cada um e confira profundidade, densidade e enquadramento contra `guia/qualidade.md`. Quando começar um vídeo novo, guarde antes `film.tsx`, `words.json`, `emphasis.json`, `storyboard.json` e `img/` do anterior em `projetos/<id anterior>/`.

**Etapa 7 – som.** `<PANDORA_PYTHON> sfx-generator/sfx_gen.py --out projetos/<id>/sfx --variants 3`; monte `cues.json` pela coluna de efeito do storyboard seguindo `guia/som.md`; `<PANDORA_PYTHON> sfx-generator/sfx_mix.py --voice projetos/<id>/voz.wav --cues projetos/<id>/cues.json --sfx projetos/<id>/sfx --out engine/public/mix.wav`; mude `"audio"` em `engine/public/storyboard.json` para `mix.wav`.

**Etapa 8 – render e conferência.** Avise a pessoa antes (o navegador sem tela desenha cada quadro e isso pesa no processador; a codificação vai para a placa; em PC fraco leva bem mais que a duração do vídeo; deixe a máquina em paz). Rascunho primeiro: `cd engine && node render.mjs --scale 0.4444 --seg 10 --out ../projetos/<id>/rascunho.mp4`, depois `<PANDORA_PYTHON> tools/qa_check.py ../projetos/<id>/rascunho.mp4` e uma folha de contato de 1 quadro por segundo (`ffmpeg`) que você OLHA quadro a quadro; conserte e repita. Final: `node render.mjs --seg 10 --conc 2 --out ../projetos/<id>/final.mp4`. Conferência (na raiz da pasta, fora de `engine/`): `<PANDORA_PYTHON> engine/tools/qa_check.py projetos/<id>/final.mp4` e `<PANDORA_PYTHON> scripts/qa_video.py projetos/<id>/final.mp4 --audio projetos/<id>/voz.wav`. 60 quadros e 4 amostras de desfoque só se a pessoa pedir: mude `fps` e `motionBlurSamples` em `storyboard.json` (o tempo de render sobe muito).
Entrega: copie `final.mp4` para o caminho de `PANDORA_SAIDA` (veja `PANDORA.md`), escreva `projetos/<id>/publicar.md` (3 títulos, descrição, hashtags) e `projetos/<id>/conferencia.md` (o que foi conferido e o que NÃO foi), e diga à pessoa que terminou, o tempo do vídeo e os limites honestos.

## Regras que nunca se quebram
- Estilo travado: estilo e elenco na memória do Flow, mesmo texto do elenco em todo pedido, nenhum texto dentro das imagens geradas (letreiros se desenham no código).
- Profundidade e vida: todo plano é uma pilha de profundidade, a câmera sempre se mexe, os personagens sempre atuam; nada parado por mais de 0,5 s; sem tremida quadro a quadro.
- Só o que a história pede: decoração enriquece o cômodo, nunca cobre o personagem principal e nunca inventa cenário que o roteiro não tem.
- Legenda: Rubik 800 branca, palavra-chave vermelha, nunca sobre um rosto.
- Voz em primeiro lugar: efeitos de 50 a 70 % do narrador; sem música; sem brilho, sininho nem jingle.
- Fatos conferidos; nunca desenhar nem nomear pessoa viva e privada.
- Nunca entregar quadro que você não viu, nunca dizer que conferiu o que não conferiu, nunca gravar chave de serviço em arquivo.
- Nada de copiar vídeo, voz, palavras, personagens ou nome de canal de outra pessoa.

## Se der erro
| Sintoma | Causa provável | O que fazer |
|---|---|---|
| render para por memória | abas demais no navegador | `--conc 1` |
| segmento do render falha | queda do navegador sem tela | repita o mesmo comando; segmentos prontos são pulados |
| "expected N frames" no render | versão do Remotion deu nome diferente aos quadros | pare e conte à pessoa; não declare pronto |
| imagem sem recorte limpo (borda verde) | fundo do Flow não era verde puro | peça de novo só essa imagem |
| pescoço errado na troca de pose | detector errou | corrija em `engine/src/rig.json` (frações da imagem) |
| `launch.mjs` não acha navegador | Chrome ou Edge não instalado no lugar padrão | defina `FLOW_BROWSER` com o caminho do executável |
| Flow não responde ou pede login de novo | sessão caiu | peça à pessoa para entrar na janela de novo |
| erro de caminho longo no Windows | pasta funda demais | avise: o motor precisa ficar num caminho curto |

## Estado honesto
O motor foi calibrado em um filme de referência e conferido em três outros: tempo, ritmo, formato e áudio passam; semelhança de pixel não passa (todo quadro é desenho novo). Desenho de membro complexo (servir, engasgar) é menos fluido que animação quadro a quadro, porque o boneco troca poses e mexe cabeça e corpo.
