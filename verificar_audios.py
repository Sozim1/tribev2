"""Prepara os áudios e mede a qualidade de cada um: WER, duração e maior pausa entre palavras.

Cada audios/<en|pt>_<n> (gerado ou gravado por você, em wav, mp3 ou m4a) vira resultados/<en|pt>_<n>.wav
sem o silêncio das pontas. O original não muda. O WhisperX transcreve no idioma certo, e essa transcrição,
que é a mesma que vai para o LLaMA, é comparada com o texto original.

    python verificar_audios.py        todas as frases
    python verificar_audios.py 20     só as 20 primeiras
"""
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import jiwer
import pandas as pd

from frases import FRASES

AQUI = Path(__file__).parent
ORIGEM, SAIDA = AQUI / "audios", AQUI / "resultados"
IDIOMAS = {"en": "english", "pt": "portuguese"}
WER_MAX, PAUSA_MAX = 0.05, 0.3
CORTA_INICIO = "silenceremove=start_periods=1:start_silence=0.1:start_threshold=-40dB"


def nomes(lang, n):
    return [f"{lang}_{i}" for i in range(1, n + 1)]


def pasta(n):
    """Tabelas e figuras de cada tamanho ficam separadas; os arquivos de cada frase são comuns a todos."""
    destino = SAIDA / f"{n}_frases"
    destino.mkdir(parents=True, exist_ok=True)
    return destino


def quantas_frases():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else len(FRASES)
    if not 2 <= n <= len(FRASES):
        sys.exit(f"Escolha de 2 a {len(FRASES)} frases.")
    return n


def por_idioma(script, n, juntos):
    """Roda `script <n> en` e `script <n> pt` em processos separados: o tribev2 lê TRIBE_LANG só no import."""
    processos = []
    for lang, idioma in IDIOMAS.items():
        processos.append(subprocess.Popen([sys.executable, script, str(n), lang], env=os.environ | {"TRIBE_LANG": idioma}))
        if not juntos:
            processos[-1].wait()
    if any([p.wait() for p in processos]):
        sys.exit("Um dos idiomas falhou. Veja o erro acima.")


def preparar(nome):
    """Refaz o áudio limpo. Se ele mudou, apaga tudo que foi calculado a partir do antigo."""
    achados = list(ORIGEM.glob(f"{nome}.*"))
    if len(achados) != 1:
        sys.exit(f"Preciso de exatamente um arquivo {nome} em audios/, e achei {len(achados)}.")
    destino, novo = SAIDA / f"{nome}.wav", SAIDA / f"{nome}.novo.wav"
    filtro = f"{CORTA_INICIO},areverse,{CORTA_INICIO},areverse"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(achados[0]), "-af", filtro, "-ac", "1", "-ar", "24000",
                    str(novo)], check=True)
    if destino.exists() and destino.read_bytes() == novo.read_bytes():
        novo.unlink()
        return
    destino.with_suffix(".tsv").unlink(missing_ok=True)
    for velho in [*SAIDA.glob(f"{nome}.npy"), *SAIDA.glob(f"{nome}_*.npy")]:
        velho.unlink()
    if (AQUI / "cache").exists():  # a chave do cache de áudio é o caminho, não o conteúdo
        shutil.rmtree(AQUI / "cache")
    novo.replace(destino)  # por último: se a limpeza falhar, a próxima rodada tenta de novo


def transcrever(n, lang):
    """Grava o .tsv ao lado de cada áudio que ainda não tem um. É esse arquivo que o tribev2 lê depois."""
    faltam = [SAIDA / f"{nome}.wav" for nome in nomes(lang, n) if not (SAIDA / f"{nome}.tsv").exists()]
    if not faltam:
        return
    import teste_cpu  # noqa: F401  (põe o uvx no PATH)
    from tribev2.eventstransforms import DEFAULT_LANGUAGE, ExtractWordsFromAudio

    for wav, palavras in zip(faltam, ExtractWordsFromAudio._get_transcripts(faltam, DEFAULT_LANGUAGE)):
        palavras.to_csv(wav.with_suffix(".tsv"), sep="\t", index=False)


def normalizar(texto):
    return " ".join(re.sub(r"[^\w\s]", " ", texto.lower()).split())  # mantém os acentos


def medir(texto, palavras):
    """WER e maior pausa entre palavras, em segundos."""
    wer = jiwer.wer(normalizar(texto), normalizar(" ".join(palavras.text)))
    fim = palavras.start + palavras.duration
    return wer, float((palavras.start - fim.shift()).max())


def main(n):
    import soundfile

    SAIDA.mkdir(exist_ok=True)
    for lang in IDIOMAS:
        for nome in nomes(lang, n):
            preparar(nome)
    por_idioma(__file__, n, juntos=True)

    linhas = []
    for lang, coluna in zip(IDIOMAS, (0, 1)):
        for nome, par in zip(nomes(lang, n), FRASES):
            palavras = pd.read_csv(SAIDA / f"{nome}.tsv", sep="\t", keep_default_na=False)
            wer, pausa = medir(par[coluna], palavras)
            avisos = [f"WER acima de {WER_MAX:.0%}"] * (wer > WER_MAX) + [f"pausa acima de {PAUSA_MAX} s"] * (pausa > PAUSA_MAX)
            linhas.append({"áudio": nome, "idioma": lang, "frase": par[coluna], "WER": f"{wer:.1%}",
                           "duração (s)": round(soundfile.info(SAIDA / f"{nome}.wav").duration, 2),
                           "maior pausa (s)": round(pausa, 2), "aviso": "; ".join(avisos),
                           "ouvido": " ".join(palavras.text)})
    tabela = pd.DataFrame(linhas)
    tabela.to_csv(pasta(n) / "qualidade.csv", index=False, encoding="utf-8-sig")  # utf-8-sig: o Excel mostra os acentos
    print(tabela.drop(columns="ouvido").to_string(index=False))
    for r in tabela[tabela.aviso != ""].itertuples():
        print(f"AVISO {r.áudio}: {r.aviso}. O WhisperX ouviu: {r.ouvido}")
    return tabela


if __name__ == "__main__":
    transcrever(quantas_frases(), sys.argv[2]) if len(sys.argv) > 2 else main(quantas_frases())
