# PANDORA (versão gratuita) - Copyright (C) 2026 Suavi
# SPDX-License-Identifier: LicenseRef-PANDORA-Gratuito
"""Whisper com tempo por palavra na GPU (PyTorch ROCm), sem pipeline do transformers.

Uso: python whisper_gpu.py <narracao.wav> <saida.json> <modelo hf>
Roda no Python com torch ROCm (config: python_gpu). Aborta se a GPU não estiver
disponível; o processador só no modo PC fraco ou, com aviso, se a memória da placa não couber (o Whisper pequeno).
"""
import json
import os
import sys
import wave

import numpy as np
import torch
import render_gpu  # noqa: E402,F401  (ao importar: espera a GPU dormindo, sem girar um núcleo)

JANELA_S = 28.0  # janela < 30 s do Whisper, cortada no ponto mais silencioso


# cópia de pandora/nucleo/perfil_maquina.piso_de_memoria (este script roda fora do pacote): as duas mudam juntas
def piso_de_memoria(repo: str) -> int:
    pequeno = any(p in repo.lower() for p in ("small", "base", "tiny"))
    return int(1.2 * 2**30) if pequeno else 3 * 2**30


def onde_rodar(repo: str, dev: str, livre: int, piso) -> tuple[str, str]:
    """(modelo, dispositivo). Sem memória na placa para o modelo pedido: o pequeno; nem para ele: o processador."""
    if dev == "cuda" and livre < piso(repo):
        repo = repo if piso(repo) <= piso("openai/whisper-small") else "openai/whisper-small"
        dev = "cuda" if livre >= piso(repo) else "cpu"
    return repo, dev


def para_mono(pcm, canais: int):
    """WAV estéreo vem intercalado (E, D, E, D...): lido como mono, a voz dura o dobro e o Whisper ouve lixo."""
    return pcm.reshape(-1, canais).mean(axis=1).astype(pcm.dtype) if canais > 1 else pcm


def cortes_em_silencio(a16: torch.Tensor, janela: float = JANELA_S) -> list[tuple[int, int]]:
    """Janelas de até `janela` s terminando no trecho de menor energia (calculado na GPU)."""
    n, sr = a16.shape[0], 16000
    energia = torch.nn.functional.avg_pool1d((a16 ** 2)[None, None], 320, 160)[0, 0]  # 20 ms / passo 10 ms
    janelas, ini = [], 0
    while ini < n:
        fim = min(n, ini + int(janela * sr))
        if fim < n:
            a, b = (ini + int(max(1.0, janela - 8) * sr)) // 160, fim // 160
            fim = (a + int(torch.argmin(energia[a:b]))) * 160
        janelas.append((ini, fim))
        ini = fim
    return janelas


def palavras_dos_tokens(seq, ts, decodificar, eos, desloc, sem_espaco=False):
    """Tokens → palavras com tempo. O texto de cada palavra sai da lista de tokens INTEIRA dela: um ideograma pode vir
    partido em dois tokens, e decodificar um token por vez deixava U+FFFD (o caractere quebrado) no japonês. Em japonês e chinês
    (sem espaço) cada token completo vira uma unidade, para o tempo não ficar em uma "palavra" do tamanho da janela."""
    out, atual = [], None
    for k, t_id in enumerate(seq):
        if t_id >= eos:  # tokens especiais
            continue
        pedaco = decodificar([t_id])
        t0 = ts[k - 1] if k > 0 else ts[k]
        if atual is None or pedaco.startswith(" ") or (sem_espaco and not atual["t"].endswith(chr(0xFFFD))):
            if atual and atual["t"].strip():
                out.append({x: atual[x] for x in ("t", "ini", "fim")})
            atual = {"ids": [t_id], "t": pedaco.strip(), "ini": desloc + t0, "fim": desloc + ts[k]}
        else:
            atual["ids"].append(t_id)
            atual["t"] = decodificar(atual["ids"]).strip()
            atual["fim"] = desloc + ts[k]
    if atual and atual["t"].strip():
        out.append({x: atual[x] for x in ("t", "ini", "fim")})
    return out


def main():
    wav, saida, repo = sys.argv[1], sys.argv[2], sys.argv[3]
    idioma = sys.argv[4] if len(sys.argv) > 4 else "pt"  # versões do Short em outros idiomas
    idioma = None if idioma in ("", "auto") else idioma  # None: o Whisper detecta o idioma sozinho
    janela = float(sys.argv[5]) if len(sys.argv) > 5 else JANELA_S  # nova escuta dos tempos: janelas menores
    pedido, dev = repo, render_gpu.DEV
    livre, _ = torch.cuda.mem_get_info() if dev == "cuda" else (2**40, 0)
    repo, dev = onde_rodar(repo, dev, livre, piso_de_memoria)  # "cpu": modo PC fraco, ou a memória da placa não coube
    if (repo, dev) != (pedido, render_gpu.DEV):
        print(f"Aviso: só {livre // 2**20} MB livres na GPU para {pedido}; rodando {repo} "
              + ("no processador" if dev == "cpu" else "na placa"), file=sys.stderr, flush=True)
    if dev != render_gpu.DEV:
        torch.set_num_threads(min(4, max(2, (os.cpu_count() or 4) // 2)))
    tipo = torch.float16 if dev == "cuda" else torch.float32  # meia precisão é da placa; no processador ela é lenta
    from transformers import WhisperForConditionalGeneration, WhisperProcessor

    with wave.open(wav, "rb") as w:
        sr, canais = w.getframerate(), w.getnchannels()
        pcm = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)
    pcm = para_mono(pcm, canais)

    def _rodar(d_alvo: str, t_alvo, r_alvo: str):
        a = torch.from_numpy(pcm.astype(np.float32) / 32768.0).to(d_alvo)
        a16 = torch.nn.functional.interpolate(a[None, None], size=int(len(pcm) * 16000 / sr), mode="linear")[0, 0]
        pasta = render_gpu.pasta_do_modelo(r_alvo)  # a pasta já baixada: pelo nome o transformers consulta o site até sem internet
        proc = WhisperProcessor.from_pretrained(pasta)
        modelo = WhisperForConditionalGeneration.from_pretrained(
            pasta, dtype=t_alvo, attn_implementation="eager").to(d_alvo).eval()
        tok = proc.tokenizer
        palavras, ouvido = [], None  # ouvido: o idioma que o Whisper marcou (<|pl|>), para o idioma da tela sem configuração
        for ini, fim in cortes_em_silencio(a16, janela):
            trecho = a16[ini:fim].float().cpu().numpy()
            feats = proc(trecho, sampling_rate=16000, return_tensors="pt").input_features.to(d_alvo, t_alvo)
            with torch.inference_mode():
                out = modelo.generate(feats, language=idioma, task="transcribe", return_token_timestamps=True)
            seq, ts = out["sequences"][0].tolist(), out["token_timestamps"][0].tolist()
            for t_id in seq:
                if t_id >= tok.eos_token_id and ouvido is None:  # tokens especiais
                    marca = tok.decode([t_id])
                    if len(marca) in (6, 7) and marca.startswith("<|") and marca.endswith("|>") and marca[2:-2].isalpha():
                        ouvido = marca[2:-2]
            palavras += palavras_dos_tokens(seq, ts, tok.decode, tok.eos_token_id, ini / 16000,
                                            (idioma or ouvido or "") in ("ja", "zh"))
            print(json.dumps({"progresso_s": round(fim / 16000, 1)}), flush=True)  # sinal de vida para o vigia da trava
        return palavras, ouvido

    try:
        palavras, ouvido = _rodar(dev, tipo, repo)
    except RuntimeError as e:
        if dev == "cuda" and any(k in str(e).lower() for k in ("out of memory", "cuda", "hip", "alloc")):
            print(f"Aviso: Whisper na GPU falhou por memória ({str(e)[:120]}); repetindo no processador com openai/whisper-small", file=sys.stderr, flush=True)
            torch.cuda.empty_cache()
            dev, tipo, repo = "cpu", torch.float32, "openai/whisper-small"
            torch.set_num_threads(min(4, max(2, (os.cpu_count() or 4) // 2)))
            palavras, ouvido = _rodar(dev, tipo, repo)
        else:
            raise
    for p in palavras:
        p["ini"], p["fim"] = round(p["ini"], 3), round(max(p["fim"], p["ini"] + 0.05), 3)
    with open(saida, "w", encoding="utf-8") as f:
        json.dump({"palavras": palavras, "idioma": idioma or ouvido,
                   "gpu": torch.cuda.get_device_name(0) if dev == "cuda" else "processador", "rebaixado": repo != pedido,
                   "vram_pico_mb": int(torch.cuda.max_memory_allocated() / 2**20) if dev == "cuda" else 0}, f, ensure_ascii=False)



def _encerrar(codigo: int = 0):
    """Fecha o processo sem passar pela finalização do driver ROCm (que às vezes pendura no Windows)."""
    import ctypes
    import os
    import sys
    print('{"fim_worker": %d}' % codigo, flush=True)  # o rodar_gpu encerra de fora se a saída do ROCm pendurar
    sys.stdout.flush()
    sys.stderr.flush()
    if os.name == "nt":
        k = ctypes.windll.kernel32
        k.TerminateProcess(k.GetCurrentProcess(), codigo)
    os._exit(codigo)

if __name__ == "__main__":
    try:
        main()
    except BaseException:  # inclusive sys.exit("ERRO_VRAM"): fecha sem a finalização do ROCm, que pendura
        import traceback
        traceback.print_exc()
        _encerrar(1)
    _encerrar(0)
