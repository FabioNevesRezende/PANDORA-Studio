# PANDORA no Linux — instalar, abrir e desinstalar

Porte nativo para Linux do PANDORA (a versão de Windows continua a de sempre, intocada: `.bat`,
`PANDORA.pyw`, `instalador/*.ps1`). Estes scripts próprios fazem no Linux o que aqueles fazem no
Windows: instalar tudo dentro da pasta do programa, das fontes oficiais, sem administrador.

## O que é testado de verdade

| | Testado |
|---|---|
| Distribuição | Fedora Linux 45 (KDE Plasma), kernel 7.3.8-300.fc45.x86_64 |
| Placa | AMD Radeon RX 7600 XT (Navi 33) — PyTorch ROCm 7.0 (`torch 2.10.0+rocm7.0`) |
| Codificador de vídeo | VAAPI/AV1 da Mesa (`av1_vaapi`) — H.264/HEVC de hardware não aparece nesta placa no Linux |
| Node | 22.23.4 (o do sistema ou o de dentro da pasta) |
| Python | 3.12.16 (python-build-standalone/Astral, dentro de `runtime/python312`) |

Outras distribuições, placas e drivers **não foram testadas**: não são anunciadas como suportadas
até serem validadas no hardware correspondente. O instalador confere tudo com provas de verdade
(3 quadros de teste do codificador, kernel de teste do PyTorch) e grava o resultado no `config.json`.

## Instalar

```bash
./INSTALAR_PANDORA_LINUX.sh
```

Baixa uns 10 GB (Python, PyTorch da placa, Node, navegador sem janela, modelos) e ocupa uns 17 GB depois de
instalado (medido numa instalação com NVIDIA). Pode levar de 10 min a 1 h. Se a internet cair, rode de novo: continua
de onde parou, e nada de seu é apagado.

Opções:

- `--placa amd|nvidia` — força a instalação completa mesmo com a placa fora do mínimo (só com o "sim" de quem pediu);
- `--leve` — PyTorch do processador, sem voz local (o modo PC fraco);
- `--so-conferir` — roda o instalador de novo sem perguntar: Python, PyTorch, Node e modelos já prontos são pulados; os pacotes (pip e npm) são conferidos de novo e podem baixar outra vez;
- `--sem-desktop` — não criar o atalho no menu de aplicações;
- `--sim` — responder "sim" às perguntas (uso desacompanhado).

O instalador **nunca roda `sudo`**: se faltar ferramenta do sistema (curl, tar, xz), ele mostra o
comando de instalação da sua distribuição e para — você instala uma vez e roda de novo.

### Requisitos

- Linux x86_64, Bash 4+.
- Placa: AMD Radeon RX 7000/9000 (ROCm) ou NVIDIA GeForce GTX 1050 Ti 4 GB ou melhor (driver
  proprietário ≥ 551.76). Fora do mínimo, a instalação segue no **modo PC fraco** (grava no
  processador, bem mais devagar) e avisa.
- 16 GB de RAM (com menos de 13 GB grava com aperto), 25 GB livres no disco.
- Instale uma **IA de texto** (Claude Code, Codex, OpenCode...) e faça o login: sem ela o estúdio
  abre, mas não escreve roteiro.

## Abrir

```bash
./ABRIR_ESTUDIO_LINUX.sh            # primeiro plano (Ctrl+C encerra o servidor)
./ABRIR_ESTUDIO_LINUX.sh --segundo-plano   # liga e solta o terminal (PID em runtime/pandora.pid)
./ABRIR_ESTUDIO_LINUX.sh stop       # para SÓ o servidor que este lançador abriu
./ABRIR_ESTUDIO_LINUX.sh status
```

A interface abre no navegador em `http://127.0.0.1:4330` (a porta sobe até a 4339 se estiver
ocupada). O servidor fica preso no localhost: nada é exposto à rede. Fechar o navegador não para o
servidor. O atalho **PANDORA** no menu de aplicações (KDE e outros desktops que seguem o XDG) faz o
mesmo; para fixá-lo no painel, use o menu de aplicações do seu desktop.

## Desinstalar

```bash
./DESINSTALAR_LINUX.sh        # remove runtime/, .venv e o atalho; projetos, config.json (chaves) e biblioteca FICAM
./DESINSTALAR_LINUX.sh --tudo # apaga TUDO (projetos e chaves inclusos); pede a palavra APAGAR para confirmar
```

## Onde mora o quê

Tudo dentro da pasta do PANDORA, como no Windows (o programa decide isso em `pandora/nucleo/caminhos.py`;
`PANDORA_DADOS` ou a chave `pasta_dados` do config.json mudam a pasta dos dados, igual no Windows):

- `runtime/` — Python, PyTorch/ROCm, Node, FFmpeg, modelos, ambientes de placa e voz (fora do git);
- `.venv/` — o Python da interface e das ferramentas;
- `projetos/`, `biblioteca/`, `cache/`, `config.json` — seus dados, sem chaves no git;
- `runtime/instalar.log`, `runtime/relatorio_instalacao.txt`, `cache/logs/servidor.log` — diagnósticos.

## Diferenças do Linux, honestas

- **Codificador de vídeo**: a AMF (AMD no Windows) não funciona no Linux sem a biblioteca do
  fabricante (`libamfrt64.so.1`, que não vem nos repositórios). Nas RX 7000/9000 com o driver Mesa,
  o hardware exposto é o codificador de **AV1** — o PANDORA grava por ele (VAAPI), conferido com
  quadros de teste no fim da instalação. O FFmpeg de dentro do pacote (`imageio-ffmpeg`) não traz
  VAAPI nesta versão: quando a placa tem caminho de hardware, o instalador grava o FFmpeg do
  sistema no config.json (`ffmpeg_exe`). NVIDIA segue o NVENC. Se nenhum hardware abrir, o
  instalador grava `codificador_linux: "cpu"` e o vídeo sai codificado no processador (com aviso
  claro; o cálculo de cena, voz e juiz continuam na placa).
- **Leitura de vídeo** (decodificação): no Windows vai pela placa; no Linux, nesta versão, é feita no processador
  (a gravação continua pela placa).
- **Detecção de cabeças** (DirectML no Windows): sem caminho na placa no Linux; o vídeo sai sem a
  proteção de enquadramento com o aviso próprio na tela.
- **Teto de processador/memória** (Job Object do Windows): sem equivalente sem privilégios no Linux;
  o `limitar_recursos` fica sem operação fora do Windows.
- **Janela própria** (WebView2) e atalhos `.lnk`: são do Windows; no Linux a interface abre no
  navegador e o atalho é `.desktop`.

## Migração Windows ↔ Linux

Projetos, config.json e biblioteca são portáveis (arquivos de dados normais). **Não** copie
`runtime/`, `.venv/` nem cache de modelos entre sistemas: binários de um não rodam no outro. Copie
só o que é seu, reinstale do zero e aponte `pasta_dados`/`PANDORA_DADOS` para os dados se quiser
mantê-los fora da pasta do programa.
