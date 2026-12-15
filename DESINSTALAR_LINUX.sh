#!/usr/bin/env bash
# Desinstala a PANDORA (espelho do INSTALAR_PANDORA_LINUX.sh): remove runtime, .venv e o atalho do menu.
# Projetos, config.json (chaves) e biblioteca FICAM, por padrão. --tudo apaga tudo (pede confirmação).
cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")"
exec bash instalador_linux/desinstalar_linux.sh "$@"
