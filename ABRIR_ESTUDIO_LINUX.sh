#!/usr/bin/env bash
# Abre a PANDORA (espelho do ABRIR_ESTUDIO.bat de Windows): liga o servidor e abre a interface no navegador.
# O servidor continua vivo se a janela do navegador fechar. Sem servidor de duplicado: já ligado, só abre.
cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")"
exec bash instalador_linux/abrir_linux.sh "$@"
