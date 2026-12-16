# PANDORA (versão gratuita) - Copyright (C) 2026 Suavi
# SPDX-License-Identifier: LicenseRef-PANDORA-Gratuito
"""Voz do Edge TTS pelo idioma do projeto: mantém a voz escolhida se ela já é do idioma; senão troca e avisa no projeto."""
from __future__ import annotations

PRAZO_S = 30
REGIAO = {"pt": "pt-BR", "en": "en-US", "es": "es-ES", "fr": "fr-FR", "pl": "pl-PL", "ja": "ja-JP", "ko": "ko-KR", "zh": "zh-CN"}


def vozes_do_servico() -> list[dict]:
    """A lista de vozes que o serviço da voz da nuvem oferece agora, pela internet."""
    import asyncio

    import aiohttp
    import edge_tts
    try:
        return asyncio.run(asyncio.wait_for(edge_tts.list_voices(), PRAZO_S))
    except (asyncio.TimeoutError, OSError, aiohttp.ClientError, edge_tts.exceptions.EdgeTTSException) as e:
        raise ConnectionError(type(e).__name__) from e


def _candidata(lista: list[dict], atual: str, cod: str) -> str | None:
    do_idioma = [v for v in lista if str(v.get("Locale", "")).lower().startswith(cod + "-")]
    genero = next((v.get("Gender") for v in lista if v.get("ShortName") == atual), "Male")  # Male é o padrão (Antônio)
    do_genero = [v for v in do_idioma if v.get("Gender") == genero] or do_idioma
    # sem região anotada, a do próprio idioma (de-DE antes de de-AT, nl-NL antes de nl-BE)
    do_genero.sort(key=lambda v: (v.get("Locale") != REGIAO.get(cod, f"{cod}-{cod.upper()}"), v.get("ShortName", "")))
    return do_genero[0]["ShortName"] if do_genero else None


def escolher(p, atual: str, idioma: str) -> str:
    """A voz que vai narrar: a `atual` se já é do idioma do projeto; senão uma do idioma e do mesmo gênero, com aviso."""
    cod = str(idioma or "").lower().split("-")[0]
    cod = {"no": "nb"}.get(cod, cod)  # o norueguês do serviço se chama "nb" (bokmål)
    # projeto em português fica como sempre foi (nem vai à internet); a voz multilíngue lê qualquer idioma
    if cod in ("", "auto", "pt") or atual.lower().startswith(cod + "-") or "multilingual" in atual.lower():
        return atual
    try:
        nova = None if cod == "xx" else _candidata(vozes_do_servico(), atual, cod)  # "xx": idioma que o programa não sabe nomear
    except (ConnectionError, ImportError):  # sem internet ou sem o pacote (o gerador do Edge dá a pendência dele)
        nova = None
    if nova:
        p.aviso("VOZ_EDGE_IDIOMA", f"O projeto está em '{idioma}' e a voz do Edge TTS escolhida ({atual}) é de outro idioma: "
                f"a narração saiu com {nova}. Para usar outra, escolha em Conexões → Voz do Edge TTS ou na etapa Voz.")
        return nova
    if atual.lower().startswith("pt-") and cod != "pt":  # sem internet ou sem voz do idioma: nunca finge troca
        p.aviso("VOZ_EDGE_IDIOMA", f"O projeto está em '{idioma}', mas a voz do Edge TTS ({atual}) é de português do Brasil e não achei "
                "outra do idioma: a narração vai sair com sotaque e leitura erradas. Troque a voz em Conexões → Voz do Edge TTS "
                "ou escolha outra voz na etapa Voz.")
    return atual
