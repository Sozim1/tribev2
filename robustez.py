"""Tenta derrubar o resultado do experimento_pt_en.py. Rode depois dele: python robustez.py [n]

Estas checagens foram escolhidas depois de ver o resultado. Quem decide são as duas contas do relatorios/plano_20_e_50.md.
"""
import sys

import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment

from experimento_pt_en import IDIOMAS, carregar, matrizes, pasta, permutacao, quantas_frases, sem_tamanho, tamanhos
from frases import FRASES

# Estrutura de cada frase, classificada à mão: sujeito (T artigo + nome, P pronome, M possessivo, O outro),
# tipo do sujeito (h pessoa, a animal, o coisa) e tempo do verbo (p passado, r presente, g em andamento).
ESTRUTURA = ("Tap Mhg Tor Php Phr Top Top Php Thp Mhp Top Thg Php Tap Mhr Thp Php Top Phr Top Thp Mop Thp Php Thp "
             "Top Php Thp Tag Php Top Thp Thp Mor Thr Top Php Tog Mhp Tar Tor Thp Oor Tor Php Ohp Oar Thp Oop Thp").split()
assert len(ESTRUTURA) == len(FRASES)


def matriz(mapas, quais):
    return matrizes(*[m[quais] for m in mapas])["media_idioma"][1]


def dentro_do_grupo(m, grupos, rng, vezes=10_000):
    """Permutação que só troca frases do mesmo grupo."""
    grupos = np.asarray(grupos)
    ordens = np.tile(np.arange(len(m)), (vezes, 1))
    for g in np.unique(grupos):
        do_grupo = np.flatnonzero(grupos == g)
        ordens[:, do_grupo] = rng.permuted(np.tile(do_grupo, (vezes, 1)), axis=1)
    medias = m[np.arange(len(m)), ordens].mean(1)
    return (1 + (medias >= m.diagonal().mean() - 1e-12).sum()) / (vezes + 1)


def casar(custo, folga, rng):
    """Dá a cada frase uma que não é a sua tradução, com o menor custo. Quanto maior a folga, mais frouxo."""
    return linear_sum_assignment(custo + folga * rng.random(custo.shape) + 1e6 * np.eye(len(custo)))[1]


def folga_das_traducoes(duracoes, diferenca, rng):
    """A folga em que os pares falsos têm durações tão parecidas quanto as das traduções verdadeiras."""
    en, pt = duracoes
    def distancia(folga):
        falsos = [np.corrcoef(en, pt[casar(diferenca, folga, rng)])[0, 1] for _ in range(200)]
        return abs(np.mean(falsos) - np.corrcoef(en, pt)[0, 1])
    return min((0.3, 1, 2, 4, 8, 12, 16), key=distancia)


def pares_falsos(m, custo, rng, folga=0.3, vezes=2000):
    """Diagonal média dos pares falsos e quantas vezes o teste se engana, dando p até 0,05 para eles."""
    diagonais, alarmes = [], []
    for _ in range(vezes):
        falsa = m[:, casar(custo, folga, rng)]
        medias = rng.permuted(np.tile(np.arange(len(m)), (300, 1)), axis=1)
        medias = falsa[np.arange(len(m)), medias].mean(1)
        diagonais.append(falsa.diagonal().mean())
        alarmes.append((1 + (medias >= diagonais[-1] - 1e-12).sum()) / 301 <= 0.05)
    return np.mean(diagonais), np.mean(alarmes)


def intervalo(valores, rng):
    medias = valores[rng.integers(0, len(valores), (10_000, len(valores)))].mean(1)
    return f"{valores.mean():.3f} (IC95 {np.quantile(medias, 0.025):.3f} a {np.quantile(medias, 0.975):.3f})"


def trigramas(frase):
    palavras = "".join(c for c in frase.lower() if c.isalpha() or c == " ").split()
    return {p[i:i + 3] for p in palavras for i in range(len(p) - 2)}


def main(n):
    if n < 20:
        sys.exit("O desconto do tamanho precisa de pelo menos 20 frases.")
    rng = np.random.default_rng(0)
    todas, medidas = np.arange(n), [tamanhos(n, lang) for lang in IDIOMAS]
    diferenca = np.abs(medidas[0][:, :1] - medidas[1][:, :1].T)
    comeco = [f"{en.split()[0] in ('He', 'She')}{en.split()[0] == 'The'}{pt.split()[0] in ('O', 'A', 'Os', 'As')}"
              for en, pt in FRASES[:n]]
    estrutura = np.array(ESTRUTURA[:n])
    repete = np.array([i for i in todas if (estrutura == estrutura[i]).sum() > 1])  # têm outra de mesma estrutura
    outra_estrutura = 1000 * (estrutura[repete][:, None] != estrutura[repete])
    folga = folga_das_traducoes([t[:, 0] for t in medidas], diferenca, rng)
    sem_cognato = np.array([i for i, (en, pt) in enumerate(FRASES[:n]) if not trigramas(en) & trigramas(pt)])
    linhas, vantagem = [], {}
    for entrada, sufixo in {"texto + áudio": "", "só o texto": "_texto", "só o áudio": "_audio"}.items():
        brutos = carregar(n, sufixo)
        for controle, mapas in {"não": brutos, "sim": [sem_tamanho(m, t) for m, t in zip(brutos, medidas)]}.items():
            m = matriz(mapas, todas)
            fora = (m.sum(0) + m.sum(1) - 2 * m.diagonal()) / (2 * n - 2)
            vantagem[entrada, controle] = m.diagonal() - fora
            ordem, parte = np.argsort(-m.diagonal()), m[np.ix_(repete, repete)]
            quase, frouxo = pares_falsos(m, diferenca, rng), pares_falsos(m, diferenca, rng, folga)
            sorteado = pares_falsos(parte, outra_estrutura, rng, folga=1)
            igual = pares_falsos(parte, diferenca[np.ix_(repete, repete)] + outra_estrutura, rng)
            linhas.append({
                "entrada": entrada, "desconta o tamanho": controle, "diagonal": intervalo(m.diagonal(), rng), "p": permutacao(m)[1],
                "falsos, quase a mesma duração: diagonal": quase[0], "falsos, quase a mesma duração: engano": quase[1],
                "falsos, duração como nas traduções: diagonal": frouxo[0], "falsos, duração como nas traduções: engano": frouxo[1],
                "falsos, mesma estrutura: diagonal": sorteado[0], "falsos, mesma estrutura: engano": sorteado[1],
                "falsos, mesma estrutura e duração: diagonal": igual[0], "falsos, mesma estrutura e duração: engano": igual[1],
                "traduções dessas mesmas frases: diagonal": parte.diagonal().mean(),
                "p trocando só frases de mesma estrutura": dentro_do_grupo(m, estrutura, rng),
                "p sem os 5 pares mais fortes": permutacao(matriz(mapas, np.sort(ordem[5:])))[1],
                "p sem os 10 mais fortes": permutacao(matriz(mapas, np.sort(ordem[10:])))[1],
                "p trocando só frases com o mesmo começo": dentro_do_grupo(m, comeco, rng),
                "p sem palavras parecidas": permutacao(matriz(mapas, sem_cognato))[1],
                "p sem as 5 já vistas": permutacao(matriz(mapas, todas[5:]))[1],
                "p só das frases 21 em diante": permutacao(matriz(mapas, todas[20:]))[1] if n > 25 else None})
    tabela = pd.DataFrame(linhas).set_index(["entrada", "desconta o tamanho"]).T
    tabela.to_csv(pasta(n) / "robustez.csv", encoding="utf-8-sig")
    print(tabela.to_string(float_format=lambda v: f"{v:.4f}"))
    for controle in ("não", "sim"):
        print(f"texto menos áudio (desconta o tamanho: {controle}):",
              intervalo(vantagem["só o texto", controle] - vantagem["só o áudio", controle], rng))
    print("frases sem palavras parecidas:", len(sem_cognato), "| com outra de mesma estrutura:", len(repete), "| folga:", folga)


if __name__ == "__main__":
    main(quantas_frases())
