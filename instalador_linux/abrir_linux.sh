#!/usr/bin/env bash
# Lançador da PANDORA no Linux: liga o servidor (que já abre a interface no navegador em
# http://127.0.0.1:4330) sem processo duplicado. O servidor continua vivo se a janela do navegador fechar.
# Uso:
#   ABRIR_ESTUDIO_LINUX.sh                  abre em primeiro plano (Ctrl+C encerra o servidor)
#   ABRIR_ESTUDIO_LINUX.sh --segundo-plano  liga e solta o terminal (PID em runtime/pandora.pid)
#   ABRIR_ESTUDIO_LINUX.sh stop             para SÓ o servidor que este lançador abriu
#   ABRIR_ESTUDIO_LINUX.sh status           diz se está ligado e em que endereço
#   ABRIR_ESTUDIO_LINUX.sh --sem-navegador  liga o servidor sem abrir o navegador
set -Eeuo pipefail

RAIZ="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
PID_ARQ="$RAIZ/runtime/pandora.pid"
URL="http://127.0.0.1:4330/"

PY="$RAIZ/.venv/bin/python"
[ -x "$PY" ] || { echo "A PANDORA ainda não foi instalada nesta pasta (falta .venv)."; echo "Rode INSTALAR_PANDORA_LINUX.sh primeiro: ele continua de onde parou."; exit 1; }
export PYTHONIOENCODING=utf-8
export PATH="$RAIZ/runtime/ffmpeg${PATH:+:$PATH}"  # como o Windows: o FFmpeg do PANDORA vai na frente

e_o_pandora() {  # porta aberta não basta: pergunta quem é (a mesma prova do PANDORA.pyw)
    "$PY" -c "
import json, sys, urllib.request
from pandora.nucleo.credencial import cabecalho
try:
    d = json.load(urllib.request.urlopen(urllib.request.Request('$URL' + 'api/versao', headers=cabecalho()), timeout=3))
    sys.exit(0 if 'inicio' in d else 1)
except Exception:
    sys.exit(1)
" 2>/dev/null
}

. "$RAIZ/instalador_linux/comum.sh"  # vivo_nosso e parar_nosso: as mesmas do desinstalador

ja_ligado_abre() {  # já ligado (por este lançador, pelo atalho ou por outro terminal): só abre a interface
    e_o_pandora || return 1
    echo "O PANDORA já está ligado em $URL — abrindo a interface."
    xdg-open "$URL" 2>/dev/null || echo "  sem navegador para abrir; o endereço é $URL"
}

case "${1:-abrir}" in
    stop)
        if ! parar_nosso; then
            echo "Nenhum servidor aberto por este lançador (o atalho ou um terminal aberto por ele é quem guarda o PID)."
            echo "Servidor em primeiro plano: encerre no terminal dele (Ctrl+C). Servidor de outro programa nesta porta: mate pelo nome."
        fi
        ;;
    status)
        if vivo_nosso; then echo "PANDORA ligado em $URL (PID $(cat "$PID_ARQ"), segundo plano)"
        elif e_o_pandora; then echo "PANDORA ligado em $URL (aberto por outro terminal ou pelo atalho)"
        else echo "PANDORA desligado."; fi
        ;;
    --segundo-plano)
        mkdir -p "$RAIZ/runtime" "$RAIZ/cache/logs"
        ja_ligado_abre && exit 0
        nohup setsid "$PY" -m pandora web >> "$RAIZ/cache/logs/servidor.log" 2>&1 &
        echo $! > "$PID_ARQ"
        for _ in $(seq 1 60); do
            e_o_pandora && { echo "✓ PANDORA ligado em $URL (PID $(cat "$PID_ARQ"); para com: $(basename "$0") stop)"; exit 0; }
            sleep 0.5
        done
        echo "✗ O estúdio não ligou em 30 s. Veja o motivo em cache/logs/servidor.log"; exit 1
        ;;
    abrir|""|--sem-navegador)
        ja_ligado_abre && exit 0
        if [ "${1:-}" = "--sem-navegador" ]; then exec "$PY" -m pandora web --sem-navegador
        else exec "$PY" -m pandora web; fi  # o servidor é este processo: Ctrl+C encerra tudo, sem órfãos
        ;;
    *)
        echo "Uso: $(basename "$0") [--sem-navegador | --segundo-plano | stop | status]"; exit 1 ;;
esac
