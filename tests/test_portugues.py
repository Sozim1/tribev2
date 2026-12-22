"""Português no pipeline de texto, sem rodar o WhisperX. Uso: python tests/test_portugues.py"""

import inspect
import json
import os
import subprocess
import types
from pathlib import Path

os.environ["TRIBE_LANG"] = "portuguese"  # tem que vir antes do import do tribev2

import neuralset.utils as nsu

from tribev2.demo_utils import get_audio_and_text_events
from tribev2.eventstransforms import ExtractWordsFromAudio

TEXTO = "Minha mãe começou no verão."


def transcrever(idioma):
    """Troca o whisperx por um que só grava o JSON em UTF-8, como o de verdade faz."""
    comando = []

    def falso_whisperx(cmd, **_):
        comando.extend(cmd)
        palavras = [
            {"word": p, "start": i, "end": i + 0.5} for i, p in enumerate(TEXTO.split())
        ]
        saida = Path(cmd[cmd.index("--output_dir") + 1]) / "a.json"
        saida.write_text(
            json.dumps({"segments": [{"text": TEXTO, "words": palavras}]}, ensure_ascii=False),
            encoding="utf-8",
        )
        return types.SimpleNamespace(returncode=0)

    original, subprocess.run = subprocess.run, falso_whisperx
    try:
        tabela = ExtractWordsFromAudio._get_transcript_from_audio(Path("a.wav"), idioma)
    finally:
        subprocess.run = original
    return comando, tabela


def test_tribe_lang_vira_o_padrao():
    assert ExtractWordsFromAudio().language == "portuguese"
    padrao = inspect.signature(get_audio_and_text_events).parameters["language"].default
    assert padrao == "portuguese"


def test_acentos_e_comando_do_whisperx():
    comando, tabela = transcrever("portuguese")
    assert " ".join(tabela.text) == TEXTO  # no Windows virava "mÃ£e comeÃ§ou"
    assert comando[comando.index("--language") + 1] == "pt"
    assert "--align_model" not in comando
    assert "--align_model" in transcrever("english")[0]


def test_spacy_em_portugues():
    assert nsu.get_spacy_model(language="portuguese").lang == "pt"


if __name__ == "__main__":
    for nome, teste in list(globals().items()):
        if nome.startswith("test_"):
            teste()
            print("ok", nome)
