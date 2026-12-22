"""Experimento: o TRIBE v2 prevê o mesmo padrão cerebral pra mesma frase em inglês e em português?

Pra cada frase, em cada idioma (tudo fica em experimento/<idioma>_<n>/):
  1. gTTS transforma o texto em fala                      -> audio.mp3  (dá pra ouvir)
  2. whisperx transcreve e marca o tempo de cada palavra  -> audio.tsv  (dá pra abrir no Excel)
  3. TRIBE v2 prevê o sinal BOLD (segundos x 20484 pontos) -> previsao.npy
  4. média no tempo -> um "mapa" do córtex por frase

Comparação (correlação de Pearson entre os 20484 pontos):
  Toda fala ativa o córtex auditivo, então quaisquer duas frases já saem parecidas.
  Por isso subtraímos o mapa médio de cada idioma e comparamos só o que é próprio
  de cada frase. Pergunta: a frase 1 em PT se parece mais com a frase 1 em EN do que
  com as outras frases em EN? O teste de permutação diz se isso pode ser só acaso.
"""
import itertools
from pathlib import Path

import teste_cpu  # ajusta PATH/symlinks do Windows e traz a config de CPU

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from gtts import gTTS

from tribev2.demo_utils import get_audio_and_text_events

FRASES = [  # (inglês, português) — pode editar à vontade
    ("The little dog ran across the park.", "O cachorrinho correu pelo parque."),
    ("My mother is cooking dinner in the kitchen.", "Minha mãe está cozinhando o jantar na cozinha."),
    ("The sun is very hot in the summer.", "O sol é muito quente no verão."),
    ("He played the guitar and everyone started to sing.", "Ele tocou violão e todo mundo começou a cantar."),
    ("I need to pay the bill before Friday.", "Preciso pagar a conta antes de sexta-feira."),
]
IDIOMAS = {"en": ("english", "com"), "pt": ("portuguese", "com.br")}  # nome no whisperx, sotaque do gTTS


def prever(model, texto, lang, pasta):
    """Texto -> fala -> palavras com tempo -> previsão BOLD. Reaproveita o que já foi calculado."""
    pasta.mkdir(parents=True, exist_ok=True)
    frase_txt = pasta / "frase.txt"
    if frase_txt.exists() and frase_txt.read_text(encoding="utf-8") != texto:
        for f in pasta.iterdir():  # a frase mudou: refaz tudo dessa pasta
            f.unlink()
    saida = pasta / "previsao.npy"
    if saida.exists():
        return np.load(saida)
    frase_txt.write_text(texto, encoding="utf-8")

    idioma, sotaque = IDIOMAS[lang]
    audio = pasta / "audio.mp3"
    gTTS(texto, lang=lang, tld=sotaque).save(str(audio))
    evento = {"type": "Audio", "filepath": str(audio), "start": 0, "timeline": "default", "subject": "default"}
    eventos = get_audio_and_text_events(pd.DataFrame([evento]), language=idioma)
    palavras = eventos.loc[eventos.type == "Word", "text"].tolist()
    print(f"  [{lang}] o whisperx ouviu: {' '.join(palavras)}")

    preds, _ = model.predict(events=eventos, verbose=False)
    assert preds.ndim == 2 and preds.shape[1] == 20484, preds.shape
    np.save(saida, preds)
    return preds


def correlacao(a, b):
    return float(np.corrcoef(a, b)[0, 1])


def main():
    aqui = Path(__file__).parent
    base = aqui / "experimento"
    model = teste_cpu.carregar_modelo(aqui / "cache")

    mapas = {"en": [], "pt": []}
    for i, par in enumerate(FRASES, 1):
        print(f"Frase {i}:")
        for lang, texto in zip(("en", "pt"), par):
            preds = prever(model, texto, lang, base / f"{lang}_{i}")
            print(f"  [{lang}] previsão: {preds.shape[0]} s x {preds.shape[1]} pontos do córtex")
            mapas[lang].append(preds.mean(axis=0))
    en, pt = np.stack(mapas["en"]), np.stack(mapas["pt"])
    n = len(FRASES)

    # Sem tirar a média: tudo parecido, porque toda fala ativa o córtex auditivo.
    bruto = np.array([[correlacao(e, p) for p in pt] for e in en])
    # Tirando o mapa médio de cada idioma: sobra só o que é específico de cada frase.
    # (Separado por idioma pra diferença geral EN x PT — voz, língua — não contaminar a comparação.)
    matriz = np.array([[correlacao(e, p) for p in pt - pt.mean(axis=0)] for e in en - en.mean(axis=0)])

    certos = np.diag(matriz).mean()
    trocados = matriz[~np.eye(n, dtype=bool)].mean()
    # Teste de permutação exato: embaralha qual frase PT casa com qual EN (5! = 120 jeitos).
    perms = [matriz[np.arange(n), list(p)].mean() for p in itertools.permutations(range(n))]
    p_valor = float(np.mean(np.array(perms) >= certos - 1e-12))
    assert matriz.shape == (n, n) and 0 < p_valor <= 1

    rot_en, rot_pt = [f"EN {i}" for i in range(1, n + 1)], [f"PT {i}" for i in range(1, n + 1)]
    pd.DataFrame(matriz, index=rot_en, columns=rot_pt).round(3).to_csv(base / "matriz_correlacao.csv")
    pd.DataFrame(bruto, index=rot_en, columns=rot_pt).round(3).to_csv(base / "matriz_correlacao_bruta.csv")

    print("\n=== RESULTADO ===")
    print(f"Sem tirar a média, mesma frase EN x PT: r = {np.diag(bruto).mean():.2f} "
          f"(frases diferentes: r = {bruto[~np.eye(n, dtype=bool)].mean():.2f})")
    print("Tirando a média (só o que é próprio de cada frase):")
    print(pd.DataFrame(matriz, index=rot_en, columns=rot_pt).round(2))
    print(f"Mesma frase (diagonal):      r médio = {certos:.2f}")
    print(f"Frases trocadas (fora dela): r médio = {trocados:.2f}")
    print(f"p-valor (permutação, 120 combinações) = {p_valor:.3f}")
    print("p < 0.05 -> a tradução se parece mais com a original do que o acaso explicaria.")

    # Figura 1: a matriz.
    fig, ax = plt.subplots(figsize=(5, 4.5))
    im = ax.imshow(matriz, cmap="RdBu_r", vmin=-1, vmax=1)
    for (r, c), v in np.ndenumerate(matriz):
        ax.text(c, r, f"{v:.2f}", ha="center", va="center", fontsize=9)
    ax.set_xticks(range(n), rot_pt)
    ax.set_yticks(range(n), rot_en)
    ax.set_title(f"EN x PT (diagonal = mesma frase)\np = {p_valor:.3f}")
    fig.colorbar(im, ax=ax, label="correlação (r)")
    fig.savefig(base / "matriz_correlacao.png", dpi=120, bbox_inches="tight")

    # Figura 2: o mapa médio de cada frase no córtex, inglês em cima e português embaixo.
    from tribev2.plotting import PlotBrain

    fig = PlotBrain(mesh="fsaverage5").plot_timesteps(
        {"Inglês": en, "Português": pt}, cmap="fire", norm_percentile=99, vmin=0.6, alpha_cmap=(0, 0.2)
    )
    titulos = [t for t in fig.texts if t.get_text().startswith("t=")]
    for i, t in enumerate(titulos, 1):  # o plot_timesteps rotula por segundo; aqui cada coluna é uma frase
        t.set_text(f"frase {i}")
    fig.savefig(base / "cerebros_en_pt.png", dpi=120, bbox_inches="tight")
    print(f"\nArquivos em {base}")


if __name__ == "__main__":  # obrigatório no Windows quando o PyTorch abre processos
    main()
