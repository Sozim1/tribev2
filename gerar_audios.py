# /// script
# requires-python = "==3.12.*"
# dependencies = ["coqui-tts==0.29.0", "torch==2.8.0", "torchaudio==2.8.0"]
# ///
"""Gera audios/en_1.wav ... audios/pt_5.wav com a mesma voz nas duas línguas (XTTS v2).

    uv run gerar_audios.py                     gera só os que faltam
    uv run gerar_audios.py pt_3 --semente 1    refaz um áudio com outra semente

Para usar a sua voz, troque o arquivo por uma gravação com o mesmo nome (wav, mp3 ou m4a) e apague o wav gerado.
A licença do modelo (CPML) só permite uso não comercial. Na primeira vez o programa pede para você aceitá-la.
"""
import argparse
from pathlib import Path

import torch
from TTS.api import TTS

from frases import FRASES

VOZ = "Ana Florence"
PASTA = Path(__file__).parent / "audios"

args = argparse.ArgumentParser()
args.add_argument("nomes", nargs="*")
args.add_argument("--semente", type=int, default=0)
args = args.parse_args()

textos = {f"{lang}_{n}": t for n, par in enumerate(FRASES, 1) for lang, t in zip(("en", "pt"), par)}
if errados := set(args.nomes) - set(textos):
    raise SystemExit(f"Não conheço {sorted(errados)}. Use nomes de en_1 a pt_{len(FRASES)}.")
PASTA.mkdir(exist_ok=True)
fazer = args.nomes or [nome for nome in textos if not list(PASTA.glob(f"{nome}.*"))]
if fazer:
    tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2")
for nome in fazer:
    torch.manual_seed(args.semente)  # por frase, para cada áudio não depender dos anteriores
    # Sem o ponto final: em frase curta, o XTTS às vezes inventa som depois dele.
    tts.tts_to_file(text=textos[nome].rstrip("."), speaker=VOZ, language=nome[:2], split_sentences=False,
                    file_path=str(PASTA / f"{nome}.wav"))
    print("gerado", nome, "semente", args.semente, flush=True)
