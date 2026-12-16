#!/usr/bin/env bash
# Desinstala a PANDORA no Linux: remove o runtime e os atalhos que o instalador criou.
# Seus projetos, config.json (com as chaves de API) e a biblioteca ficam NO LUGAR por padrão.
# Uso: DESINSTALAR_LINUX.sh [--tudo]   (--tudo apaga TUDO, inclusive projetos e chaves: pede confirmação)
set -Eeuo pipefail

RAIZ="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
# só apaga dentro de uma pasta do PANDORA: o script copiado para outro lugar não remove nada
[ -f "$RAIZ/pandora/__main__.py" ] || { echo "Esta não é a pasta do PANDORA ($RAIZ): nada foi removido."; exit 1; }
TUDO=""
[ "${1:-}" = "--tudo" ] && TUDO=1

# para o servidor aberto por este lançador (o PID gravado só vale o desta pasta)
if [ -r "$RAIZ/runtime/pandora.pid" ]; then
    PID=$(cat "$RAIZ/runtime/pandora.pid" 2>/dev/null || true)
    if [ -n "$PID" ] && kill -0 "$PID" 2>/dev/null && tr '\0' ' ' < "/proc/$PID/cmdline" 2>/dev/null | grep -q "pandora web"; then
        echo "Parando o servidor (PID $PID)…"; kill "$PID" 2>/dev/null || true; sleep 1
    fi
    rm -f "$RAIZ/runtime/pandora.pid"
fi

echo "O que sai:"
for p in runtime .venv; do [ -e "$RAIZ/$p" ] && echo "  $RAIZ/$p"; done
APPS="${XDG_DATA_HOME:-$HOME/.local/share}/applications"
ICONS="${XDG_DATA_HOME:-$HOME/.local/share}/icons/pandora-estudio.png"
# o atalho e o ícone só saem se o atalho for desta pasta (outra instalação do PANDORA pode usar os dois)
[ -f "$APPS/pandora-estudio.desktop" ] && grep -q "^Exec=\"$RAIZ/" "$APPS/pandora-estudio.desktop" && echo "  $APPS/pandora-estudio.desktop" \
    && [ -f "$ICONS" ] && echo "  $ICONS"
if [ -z "$TUDO" ]; then
    echo ""
    echo "O que fica (seus dados): projetos/, config.json (com as chaves), biblioteca/, cache/, referencias/."
    [ -e "$RAIZ/config.json" ] && echo "  $RAIZ/config.json"
    [ -e "$RAIZ/projetos" ] && echo "  $RAIZ/projetos"
fi
echo ""
if [ -z "$TUDO" ]; then
    read -r -p "Remover o runtime e os atalhos? (s/N) " RESP
    case "$RESP" in s|S) ;; *) echo "Nada foi removido."; exit 0 ;; esac
else
    read -r -p "APAGAR TUDO desta pasta do PANDORA (projetos, chaves e vídeos inclusos)? Escreva APAGAR para confirmar: " RESP
    [ "$RESP" = "APAGAR" ] || { echo "Nada foi removido."; exit 0; }
fi

[ -f "$APPS/pandora-estudio.desktop" ] && grep -q "^Exec=\"$RAIZ/" "$APPS/pandora-estudio.desktop" && rm -f "$APPS/pandora-estudio.desktop" "$ICONS" \
    && { command -v update-desktop-database >/dev/null && update-desktop-database "$APPS" || true; }
rm -rf "$RAIZ/runtime" "$RAIZ/.venv"
if [ -n "$TUDO" ]; then
    rm -rf "$RAIZ/projetos" "$RAIZ/biblioteca" "$RAIZ/cache" "$RAIZ/referencias" "$RAIZ/pessoal" "$RAIZ/vozes"
    rm -f "$RAIZ/config.json"
fi
echo "✓ Desinstalado. Para reinstalar depois: INSTALAR_PANDORA_LINUX.sh (ele reinstala sem mexer no que ficou)."
