"""Experimento: o TRIBE v2 prevê o mesmo padrão cerebral pra mesma frase em inglês e em português?

    python experimento_pt_en.py        todas as frases
    python experimento_pt_en.py 20     só as 20 primeiras

  1. verificar_audios.py prepara os áudios de audios/ e transcreve cada um com o tempo de cada palavra.
  2. O TRIBE v2 prevê o sinal BOLD (segundos x 20484 pontos) a partir do áudio, um processo por idioma.
  3. A média no tempo dá um "mapa" do córtex por frase.
  4. A matriz de correlação EN x PT sai em três versões. Toda fala ativa o córtex auditivo, então os mapas brutos
     são todos parecidos; subtrair uma média deixa só o que é próprio de cada frase.
  5. O teste de permutação compara a média da diagonal (mesma frase) com pareamentos embaralhados.

As previsões ficam em resultados/ e são reaproveitadas; as tabelas e figuras, em resultados/<n>_frases/.
A conta principal subtrai a média de cada idioma e foi escolhida antes de rodar os áudios do XTTS. Sozinha ela não serve de prova, porque
frases de mesma duração têm mapas parecidos: vale a versão "descontando o tamanho" (a partir de 20 frases). As outras são de apoio.
"""
import itertools
import math
import sys

import numpy as np
import pandas as pd

import verificar_audios
from frases import FRASES
from grafico import esperado_x_aconteceu
from verificar_audios import AQUI, IDIOMAS, SAIDA, nomes, pasta, por_idioma, quantas_frases

SORTEIOS = 10_000
ENTRADAS = {"": None, "_texto": "Audio", "_audio": "Word"}  # sufixo do arquivo: tipo de evento que o modelo deixa de receber


def prever(n, lang):
    """Só prevê o que falta. O verificar_audios.py já apagou o .npy de todo áudio que mudou."""
    def vale(nome):
        mapas = [SAIDA / f"{nome}{s}.npy" for s in ENTRADAS]
        transcrito = (SAIDA / f"{nome}.tsv").stat().st_mtime  # se alguém corrigir o .tsv à mão, o mapa é refeito
        return all(m.exists() and m.stat().st_mtime >= transcrito for m in mapas)

    faltam = [nome for nome in nomes(lang, n) if not vale(nome)]
    if not faltam:
        return
    import teste_cpu
    from tribev2.demo_utils import get_audio_and_text_events

    model = teste_cpu.carregar_modelo(AQUI / "cache")
    # Cada frase é uma "timeline" própria: o contexto de uma não vaza para a outra, e todas vão numa previsão só.
    eventos = pd.concat([get_audio_and_text_events(pd.DataFrame([{
        "type": "Audio", "filepath": str(SAIDA / f"{nome}.wav"), "start": 0, "timeline": nome, "subject": "default",
    }])) for nome in faltam], ignore_index=True)
    for sufixo, fora in ENTRADAS.items():
        preds, segmentos = model.predict(events=eventos[eventos.type != fora], verbose=False)
        assert preds.ndim == 2 and preds.shape[1] == 20484, preds.shape
        dono = np.array([s.ns_events[0].timeline for s in segmentos])
        for nome in faltam:
            assert (dono == nome).any(), f"{nome}{sufixo} ficou sem previsão"
            np.save(SAIDA / f"{nome}{sufixo}.npy", preds[dono == nome])
        print(f"{lang}{sufixo}: {len(faltam)} frases, {len(preds)} segundos previstos", flush=True)


def matrizes(en, pt):
    """Correlação de Pearson entre cada mapa EN (linhas) e cada mapa PT (colunas), nas três versões."""
    n, geral = len(en), np.vstack([en, pt]).mean(axis=0)
    versoes = {
        "bruta": ("mapas brutos", en, pt),
        "media_geral": ("menos a média de todas as frases", en - geral, pt - geral),
        "media_idioma": ("menos a média de cada idioma", en - en.mean(axis=0), pt - pt.mean(axis=0)),
    }
    return {k: (titulo, np.corrcoef(e, p)[:n, n:]) for k, (titulo, e, p) in versoes.items()}


def permutacao(matriz):
    """Média da diagonal, p e a média de cada pareamento embaralhado. Até 7 frases o p é exato; acima, por sorteio."""
    n = len(matriz)
    if math.factorial(n) <= SORTEIOS:
        linhas = np.array(list(itertools.permutations(range(n))))
    else:
        linhas = np.random.default_rng(0).permuted(np.tile(np.arange(n), (SORTEIOS + 1, 1)), axis=1)
        linhas[0] = np.arange(n)  # o pareamento verdadeiro também conta, senão o p poderia dar zero
    medias = matriz[linhas, np.arange(n)].mean(axis=1)
    diagonal = matriz.diagonal().mean()
    return diagonal, float(np.mean(medias >= diagonal - 1e-12)), medias


def sem_tamanho(mapas, tamanhos):
    """Tira de cada ponto do córtex o que uma reta sobre os tamanhos explica (a média sai junto)."""
    x = np.column_stack([np.ones(len(mapas)), tamanhos])
    return mapas - x @ np.linalg.lstsq(x, mapas, rcond=None)[0]


def carregar(n, sufixo=""):
    return [np.stack([np.load(SAIDA / f"{nome}{sufixo}.npy").mean(axis=0) for nome in nomes(lang, n)]) for lang in IDIOMAS]


def tamanhos(n, lang):
    """Duração do áudio, segundos previstos, palavras e letras de cada frase."""
    import soundfile

    coluna = list(IDIOMAS).index(lang)
    return np.array([[soundfile.info(SAIDA / f"{nome}.wav").duration, len(np.load(SAIDA / f"{nome}.npy")),
                      len(par[coluna].split()), len(par[coluna])] for nome, par in zip(nomes(lang, n), FRASES)])


def analisar(n):
    en, pt = carregar(n)
    destino = pasta(n)
    versoes = matrizes(en, pt)
    if n >= 20:  # com menos frases, a regressão consumiria quase todos os dados
        for sufixo, titulo in (("", "principal"), ("_texto", "só o texto"), ("_audio", "só o áudio")):
            limpos = [sem_tamanho(m, tamanhos(n, lang)) for m, lang in zip(carregar(n, sufixo), IDIOMAS)]
            versoes[f"sem_tamanho{sufixo}"] = (f"{titulo}, descontando o tamanho", np.corrcoef(*limpos)[:n, n:])
        versoes["novas"] = ("principal, sem as 5 frases já vistas", matrizes(en[5:], pt[5:])["media_idioma"][1])
    for sufixo, titulo in (("_texto", "só o texto"), ("_audio", "só o áudio")):
        versoes[sufixo[1:]] = (titulo, matrizes(*carregar(n, sufixo))["media_idioma"][1])
    resumo, testes = [], {}
    for nome, (titulo, matriz) in versoes.items():
        diagonal, p, embaralhadas = testes[nome] = permutacao(matriz)
        k = len(matriz)
        lugar = (matriz > matriz.diagonal()[:, None]).sum(axis=1) + 1  # 1 = a tradução foi a mais parecida
        resumo.append({"versão": titulo, "diagonal": diagonal, "fora": matriz[~np.eye(k, dtype=bool)].mean(), "p": p,
                       "acertos": int((lugar == 1).sum()), "lugar médio": lugar.mean()})
        frases = range(n - k + 1, n + 1)
        pd.DataFrame(matriz, index=[f"EN {i}" for i in frases], columns=[f"PT {i}" for i in frases]).round(3).to_csv(destino / f"matriz_{nome}.csv")
    tabela = pd.DataFrame(resumo)
    tabela.to_csv(destino / "resumo.csv", index=False, encoding="utf-8-sig")
    print(tabela.round(3).to_string(index=False))

    rotulos = {"media_idioma": "texto + áudio\n(principal)", "sem_tamanho": "texto + áudio,\nsem o tamanho",
               "sem_tamanho_texto": "só o texto,\nsem o tamanho", "sem_tamanho_audio": "só o áudio,\nsem o tamanho"}
    if n < 20:
        rotulos = {"media_idioma": "texto + áudio\n(principal)", "texto": "só o texto", "audio": "só o áudio"}
    esperado_x_aconteceu(versoes["media_idioma"][1], *testes["media_idioma"],
                         {rotulos[k]: testes[k] for k in rotulos if k in testes}, destino / "esperado_x_aconteceu.png")
    if n <= 5:  # com mais frases a figura fica ilegível
        cerebros(en, pt, destino)


def cerebros(en, pt, destino):
    from tribev2.plotting import PlotBrain

    fig = PlotBrain(mesh="fsaverage5").plot_timesteps(
        {"Inglês": en, "Português": pt}, cmap="fire", norm_percentile=99, vmin=0.6, alpha_cmap=(0, 0.2)
    )
    for i, t in enumerate((t for t in fig.texts if t.get_text().startswith("t=")), 1):
        t.set_text(f"frase {i}")  # o plot_timesteps rotula por segundo; aqui cada coluna é uma frase
    fig.savefig(destino / "cerebros_en_pt.png", dpi=120, bbox_inches="tight")


def main(n):
    verificar_audios.main(n)
    por_idioma(__file__, n, juntos=False)  # um de cada vez: cada processo carrega o LLaMA inteiro na memória
    analisar(n)


if __name__ == "__main__":  # obrigatório no Windows quando o PyTorch abre processos
    prever(quantas_frases(), sys.argv[2]) if len(sys.argv) > 2 else main(quantas_frases())
