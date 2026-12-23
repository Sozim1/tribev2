"""WER, pausas e teste de permutação. Uso: python tests/test_analise.py"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parents[1]))

from experimento_pt_en import matrizes, permutacao, sem_tamanho
from gerar_e_escolher import escolher
from verificar_audios import medir


def palavras(texto, pausa=0.1):
    p = texto.split()
    return pd.DataFrame({"text": p, "start": [i * (0.4 + pausa) for i in range(len(p))], "duration": 0.4})


def test_wer_ignora_pontuacao_mas_nao_acento():
    assert medir("Pague antes de sexta-feira.", palavras("pague antes de sexta feira"))[0] == 0
    assert medir("O sol é quente.", palavras("O sol Ã© quente."))[0] > 0
    um_a_mais = medir("Ele tocou violão e todo mundo começou a cantar.", palavras("Ele tocou o violão e todo mundo começou a cantar."))
    assert np.isclose(um_a_mais[0], 1 / 9)


def test_maior_pausa():
    assert np.isclose(medir("a b c", palavras("a b c", pausa=0.5))[1], 0.5)


def test_permutacao():
    assert permutacao(np.eye(5))[:2] == (1.0, 1 / 120)
    assert permutacao(np.eye(20))[1] == 1 / 10_001  # acima de 7 frases o p é por sorteio e nunca dá zero
    assert permutacao(np.ones((5, 5)))[1] == 1.0
    rng = np.random.default_rng(0)
    frases = rng.normal(size=(5, 2000))
    en, pt = frases + 3 * rng.normal(size=2000), frases + 3 * rng.normal(size=2000)
    assert all(permutacao(m)[1] == 1 / 120 for _, m in matrizes(en, pt).values())


def test_controle_tira_o_tamanho_e_poupa_o_significado():
    rng = np.random.default_rng(0)
    n, tamanho = 20, rng.normal(size=(20, 1))
    ruido = lambda: rng.normal(size=(n, 500))
    p = lambda en, pt: permutacao(np.corrcoef(en, pt)[:n, n:])[1]
    eixo, frase = 3 * rng.normal(size=500), ruido()
    en, pt = tamanho * eixo + ruido(), tamanho * eixo + ruido()  # só o tamanho em comum: alarme falso sem o controle
    assert p(en - en.mean(0), pt - pt.mean(0)) < 0.01
    assert p(sem_tamanho(en, tamanho), sem_tamanho(pt, tamanho)) > 0.05
    assert p(sem_tamanho(en + frase, tamanho), sem_tamanho(pt + frase, tamanho)) < 0.01


def test_analise_de_ponta_a_ponta():
    """Frases falsas com o mesmo mapa nas duas línguas: a conta inteira roda e acha todas."""
    import tempfile

    import soundfile

    import experimento_pt_en as e
    import verificar_audios as v

    guardado = e.SAIDA
    with tempfile.TemporaryDirectory() as pasta_temp:
        e.SAIDA = v.SAIDA = Path(pasta_temp)
        try:
            rng = np.random.default_rng(0)
            for i in range(1, 21):
                frase = rng.normal(size=300)
                for lang in e.IDIOMAS:
                    soundfile.write(e.SAIDA / f"{lang}_{i}.wav", np.zeros(rng.integers(8000, 24000)), 8000)
                    for sufixo in e.ENTRADAS:
                        np.save(e.SAIDA / f"{lang}_{i}{sufixo}.npy", frase + rng.normal(size=(2, 300)))
            e.analisar(20)
            resumo = pd.read_csv(e.pasta(20) / "resumo.csv", encoding="utf-8-sig").set_index("versão")
            assert "só o texto, descontando o tamanho" in resumo.index and (resumo.p < 0.001).all() and resumo.acertos["principal, sem as 5 frases já vistas"] == 15
            assert (e.pasta(20) / "esperado_x_aconteceu.png").exists()
        finally:
            e.SAIDA = v.SAIDA = guardado


def test_pares_falsos_acusam_a_duracao():
    """Mapas que só dependem da duração enganam a conta principal; descontando o tamanho, o engano some."""
    from robustez import pares_falsos

    rng = np.random.default_rng(0)
    eixo, duracoes = rng.normal(size=300), [rng.uniform(1, 3, 40) for _ in range(2)]
    mapas = [np.outer(d, eixo) + 0.5 * rng.normal(size=(40, 300)) for d in duracoes]
    diferenca = np.abs(duracoes[0][:, None] - duracoes[1][None])
    limpos = [sem_tamanho(m, d[:, None]) for m, d in zip(mapas, duracoes)]
    assert pares_falsos(matrizes(*mapas)["media_idioma"][1], diferenca, rng)[1] > 0.9
    assert pares_falsos(matrizes(*limpos)["media_idioma"][1], diferenca, rng)[1] < 0.3


def test_escolha_da_semente():
    assert escolher([(0, 0, 0.8), (1, 0, 0.1), (2, 0, 0.1)]) == 1  # a primeira que passa
    assert escolher([(0, 0.29, 0.14), (1, 0.14, 0.2), (2, 0, 0.4)]) == 1  # nenhuma passa: menor WER com pausa boa
    assert escolher([(0, 0.12, 0.12), (1, 0.12, 0.1)]) == 0  # empate
    assert escolher([(0, 0, 0.9), (1, 0.2, 0.5)]) == 1  # todas com pausa longa: a menor


if __name__ == "__main__":
    for nome, teste in list(globals().items()):
        if nome.startswith("test_"):
            teste()
            print("ok", nome)
