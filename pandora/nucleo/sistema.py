# PANDORA (versão gratuita) - Copyright (C) 2026 Suavi
# SPDX-License-Identifier: LicenseRef-PANDORA-Gratuito
"""O que muda com o sistema operacional, num ponto só.

O PANDORA nasceu no Windows (PowerShell, registro, msvcrt). Este módulo guarda as respostas
de fora dele (Linux, no porte) para o que o resto do código pergunta: nomes das placas de
vídeo, memória livre da placa, abrir pasta no gerenciador e arquivo de fonte. No Windows
nada daqui roda: util.py chama o que cabe em cada sistema (padrão `if os.name == "nt"`).
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
from pathlib import Path


def placas_linux() -> tuple[str, ...]:
    """Nomes das placas de vídeo que o Linux enxerga: do lspci (pciutils); sem ele, do driver
    vinculado à placa em /sys (o driver já diz a marca: amdgpu, nvidia...). Nunca levanta."""
    if os.name == "nt":
        return ()
    try:
        p = subprocess.run(["lspci"], capture_output=True, text=True, timeout=10)
        nomes = [l.split(":", 2)[-1].strip() for l in p.stdout.splitlines()
                 if " VGA compatible" in l or " 3D controller" in l or " Display controller" in l]
        return tuple(n for n in nomes if n)
    except (OSError, subprocess.TimeoutExpired):
        pass
    try:
        achados = set()
        for u in Path("/sys/class/drm").glob("card*/device/uevent"):
            try:
                texto = u.read_text()
            except OSError:
                continue
            d = next((l.split("=", 1)[1].strip() for l in texto.splitlines() if l.startswith("DRIVER=")), "")
            if d and d != "simpledrm":  # display sem placa real (mais de um card por placa): fora
                achados.add(d)
        return tuple(sorted(achados))
    except OSError:
        return ()


def vram_livre_linux() -> float | None:
    """VRAM livre da placa inteira (todos os programas), em MB, pelo nvidia-smi (NVIDIA) ou
    rocm-smi (AMD). None sem ferramenta de medição ou com saída que não decifra (o chamador
    espera como se fosse incerto, o mesmo contrato da medição do Windows)."""
    if os.name == "nt":
        return None
    try:
        p = subprocess.run(["nvidia-smi", "--query-gpu=memory.total,memory.used", "--format=csv,noheader,nounits"],
                           capture_output=True, text=True, timeout=10)
        if p.returncode == 0 and p.stdout.strip():
            total, usado = p.stdout.strip().splitlines()[0].split(",")[:2]
            return float(total) - float(usado)
    except (OSError, subprocess.TimeoutExpired, ValueError):
        pass
    try:  # rocm-smi: CSV com vram.total e vram.used em bytes
        p = subprocess.run(["rocm-smi", "--showmeminfo", "vram", "--csv"], capture_output=True, text=True, timeout=10)
        if p.returncode == 0:
            vals = {}
            for linha in p.stdout.splitlines():
                if "vram" not in linha.lower():
                    continue
                for chave, padrao in (("total", r"vram\.total\D+(\d+)"), ("used", r"vram\.used\D+(\d+)")):
                    if m := re.search(padrao, linha.lower()):
                        vals[chave] = int(m.group(1))
            if "total" in vals and "used" in vals:
                return (vals["total"] - vals["used"]) / 2**20
    except (OSError, subprocess.TimeoutExpired, ValueError):
        pass
    return None


def abrir_pasta_linux(caminho) -> bool:
    """Abre no gerenciador de arquivos pelo xdg-open. False sem nenhum (nada calado de erro)."""
    if os.name == "nt":
        return False
    exe = shutil.which("xdg-open")
    if not exe:
        return False
    subprocess.Popen([exe, str(caminho)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)  # noqa: S606
    return True


def fonte_linux(nomes: list[str]) -> str:
    """Arquivo .ttf/.otf para desenhar texto no Linux: o fontconfig acha a família pedida (ou
    uma equivalente). Nunca devolve caminho de arquivo que não existe: quem desenha (render,
    satelite) passa o caminho direto ao FFmpeg. Sem fonte nenhuma no sistema: "" (vazio)."""
    if os.name == "nt":
        return ""
    for n in nomes:
        try:
            p = subprocess.run(["fc-match", "-f", "%{file}", n], capture_output=True, text=True, timeout=10)
        except (OSError, subprocess.TimeoutExpired):
            break
        f = p.stdout.strip()
        if p.returncode == 0 and f and Path(f).suffix.lower() in (".ttf", ".otf", ".ttc") and Path(f).is_file():
            return f
    try:  # fc-match ausente ou sem resposta: qualquer fonte que exista serve (o texto continua legível)
        pastas = (Path("/usr/share/fonts"), Path.home() / ".local/share/fonts", Path.home() / ".fonts")
        return next(str(f) for pasta in pastas if pasta.is_dir() for f in sorted(pasta.rglob("*.[to]tf")))
    except StopIteration:
        return ""


# --------------------------------------------- camada de compatibilidade do registro (winreg) ------------------------------------
# O Windows guarda no registro o que o Linux diz por arquivos e comandos do usuário (XDG, /proc). A camada abaixo é o
# ÚNICO lugar que sabe a diferença: cada uso do winreg no código passa por aqui, e cada consulta tem a resposta que o
# sistema da pessoa realmente tem. No Windows, nada muda (o winreg de lá é o mesmo de sempre).


def winreg():
    """O módulo do registro de Windows; None fora dele (o chamador trata como "sem registro")."""
    if os.name != "nt":
        return None
    import winreg
    return winreg


def pasta_downloads_linux() -> Path:
    """A pasta Downloads de verdade no Linux: o que o ambiente do usuário diz (xdg-user-dirs),
    e não a aposta ~/Downloads (a pasta pode ter outro nome, ex. "Transferências")."""
    try:
        p = subprocess.run(["xdg-user-dir", "DOWNLOAD"], capture_output=True, text=True, timeout=5)
        f = p.stdout.strip()
        if p.returncode == 0 and f and Path(f) != Path.home():
            return Path(f)  # sem pasta própria o xdg responde a pasta de casa: vale a aposta ~/Downloads
    except (OSError, subprocess.TimeoutExpired):
        pass
    cfg = Path(os.environ.get("XDG_CONFIG_HOME", str(Path.home() / ".config"))) / "user-dirs.dirs"
    try:  # XDG_DOWNLOAD_DIR="$HOME/Downloads" (pode ser outro nome ou outro disco)
        for linha in cfg.read_text(encoding="utf-8", errors="replace").splitlines():
            if linha.strip().startswith("XDG_DOWNLOAD_DIR"):
                t = linha.split("=", 1)[-1].strip().strip('"').replace("$HOME", str(Path.home()))
                return Path(t)
    except OSError:
        pass
    return Path.home() / "Downloads"


def nome_do_processador() -> str | None:
    """O nome do processador pelo /proc (o registro do Windows é que é o exótico aqui); None se não der para ler."""
    try:
        for linha in Path("/proc/cpuinfo").read_text(encoding="utf-8", errors="replace").splitlines():
            if linha.lower().startswith("model name") and ":" in linha:
                nome = linha.split(":", 1)[1].strip()
                return nome or None
    except OSError:
        pass
    return None
