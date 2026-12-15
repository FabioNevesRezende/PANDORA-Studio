#!/usr/bin/env bash
# Instala a PANDORA neste computador (Linux). Espelho do INSTALAR_PANDORA.bat de Windows.
# Baixa uns 10 GB das fontes oficiais; pode levar de 10 min a 1 h. Se a internet cair, rode de novo: ele continua de onde parou.
cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")"
bash instalador_linux/instalar_linux.sh "$@"
CODIGO=$?
echo ""
if [ "$CODIGO" = 0 ]; then
    echo "Para abrir a PANDORA, use o atalho 'PANDORA' no menu de aplicações ou ./ABRIR_ESTUDIO_LINUX.sh nesta pasta."
else
    echo "A instalação parou. Rode INSTALAR_PANDORA_LINUX.sh de novo: ele continua de onde parou."
    echo "Se repetir, guarde o arquivo runtime/instalar.log e use-o ao pedir ajuda."
fi
exit $CODIGO
