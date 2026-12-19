# PANDORA (versão gratuita) - Copyright (C) 2026 Suavi
# SPDX-License-Identifier: LicenseRef-PANDORA-Gratuito
"""PANDORA: título/ideia/roteiro → vídeo faceless pronto."""
import sys

__version__ = "0.1.0"

if sys.platform == "win32":  # beta F02: programa quebrado vira erro calado (os filhos herdam), nunca aviso do Windows na tela
    import ctypes
    ctypes.windll.kernel32.SetErrorMode(0x0001 | 0x0002 | 0x8000)  # FAILCRITICALERRORS | NOGPFAULTERRORBOX | NOOPENFILEERRORBOX
    import os
    # o compilador da AMD dentro do PyTorch (comgr) mede o disco da pasta de cache dele com a função antiga do Windows, que
    # estraga o acento: com o usuário do Windows acentuado ("João") a placa caía em "LLVM ERROR: Can't get available size"
    # (17/12). Sem o cache ele compila de novo quando precisa; nome sem acento não muda nada. Os filhos herdam.
    if not os.environ.get("LOCALAPPDATA", "").isascii():
        os.environ.setdefault("AMD_COMGR_CACHE", "0")
