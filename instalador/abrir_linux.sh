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

vivo_nosso() {  # o PID gravado é mesmo um servidor do PANDORA desta pasta? (nunca matar de outro programa)
    [ -r "$PID_ARQ" ] || return 1
    local pid; pid=$(cat "$PID_ARQ" 2>/dev/null); [ -n "$pid" ] && kill -0 "$pid" 2>/dev/null || return 1
    [ -d "/proc/$pid" ] || return 1
    tr '\0' ' ' < "/proc/$pid/cmdline" | grep -q "pandora web" || return 1
    [ "$(readlink "/proc/$pid/cwd" 2>/dev/null)" = "$RAIZ" ]
}

case "${1:-abrir}" in
    stop)
        if vivo_nosso; then
            PID=$(cat "$PID_ARQ")
            echo "Parando o PANDORA (PID $PID)…"
            kill "$PID" 2>/dev/null || true
            for _ in $(seq 1 20); do kill -0 "$PID" 2>/dev/null || break; sleep 0.5; done
            kill -9 "$PID" 2>/dev/null || true
            rm -f "$PID_ARQ"
            echo "✓ PANDORA parado."
        else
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
        if e_o_pandora; then echo "O PANDORA já está ligado em $URL — abrindo a interface."
            xdg-open "$URL" 2>/dev/null || echo "  sem navegador para abrir; o endereço é $URL"
            exit 0
        fi
        nohup setsid "$PY" -m pandora web >> "$RAIZ/cache/logs/servidor.log" 2>&1 &
        echo $! > "$PID_ARQ"
        for _ in $(seq 1 60); do
            e_o_pandora && { echo "✓ PANDORA ligado em $URL (PID $(cat "$PID_ARQ"); para com: $(basename "$0") stop)"; exit 0; }
            sleep 0.5
        done
        echo "✗ O estúdio não ligou em 30 s. Veja o motivo em cache/logs/servidor.log"; exit 1
        ;;
    abrir|""|--sem-navegador)
        if e_o_pandora; then
            echo "O PANDORA já está ligado em $URL — abrindo a interface."
            xdg-open "$URL" 2>/dev/null || echo "  sem navegador para abrir; o endereço é $URL"
            exit 0
        fi
        if [ "${1:-}" = "--sem-navegador" ]; then exec "$PY" -m pandora web --sem-navegador
        else exec "$PY" -m pandora web; fi  # o servidor é este processo: Ctrl+C encerra tudo, sem órfãos
        ;;
    *)
        echo "Uso: $(basename "$0") [--sem-navegador | --segundo-plano | stop | status]"; exit 1 ;;
esac
