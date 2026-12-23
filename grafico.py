"""Figura do relatório: o esperado, o que aconteceu, se pode ser acaso e o motivo."""
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap

TINTA, TINTA_2, GRADE = "#191919", "#666666", "#e4e4e4"
AZUL, CINZA = "#257de0", "#bdbdbd"
DIVERGENTE = LinearSegmentedColormap.from_list("azul_vermelho", ["#ec4647", "#f3f3f3", "#257de0"])  # azul = parecido


def _titulo(ax, titulo, texto):
    ax.set_title(titulo, loc="left", fontsize=13, fontweight="bold", color=TINTA, pad=44)
    ax.text(0, 1.02, texto, transform=ax.transAxes, fontsize=9.5, color=TINTA_2, va="bottom", linespacing=1.35,
            in_layout=False)  # senão o texto espreme o painel


def _matriz(ax, matriz):
    n = len(matriz)
    im = ax.imshow(matriz, cmap=DIVERGENTE, vmin=-1, vmax=1)
    passo = 1 if n <= 10 else 5
    marcas = [i for i in range(n) if n <= 10 or (i + 1) % passo == 0]
    ax.set_xticks(marcas, [i + 1 for i in marcas])
    ax.set_yticks(marcas, [i + 1 for i in marcas])
    ax.set_xlabel("frase em português", color=TINTA_2)
    ax.set_ylabel("frase em inglês", color=TINTA_2)
    if n <= 10:
        for (r, c), v in np.ndenumerate(matriz):
            ax.text(c, r, f"{v:.2f}".replace(".", ","), ha="center", va="center", fontsize=9,
                    color="white" if abs(v) > 0.7 else TINTA)
        for i in range(n):  # contorna a diagonal, que é a mesma frase nas duas línguas
            ax.add_patch(plt.Rectangle((i - 0.46, i - 0.46), 0.92, 0.92, fill=False, ec=TINTA, lw=1.6))
    ax.tick_params(length=0, colors=TINTA_2)
    ax.spines[:].set_visible(False)
    return im


def esperado_x_aconteceu(matriz, diagonal, p, trocas, entradas, arquivo):
    """trocas: média da diagonal em cada pareamento embaralhado. entradas: {rótulo: (diagonal, p, trocas)}."""
    n = len(matriz)
    virgula = lambda v, casas=2: f"{v:.{casas}f}".replace(".", ",")
    texto_p = lambda v: virgula(v, 4 if v < 0.001 else 3)
    fig, eixos = plt.subplots(2, 2, figsize=(13, 12.5), facecolor="white", layout="constrained")
    fig.get_layout_engine().set(h_pad=0.2, w_pad=0.2)

    ideal = np.where(np.eye(n, dtype=bool), 0.6, -0.6 / (n - 1))
    _titulo(eixos[0, 0], "1. O esperado", "Ilustração, não é dado. No caso ideal, cada frase se pareceria\nsó com a sua tradução: diagonal azul, resto apagado.")
    _matriz(eixos[0, 0], ideal)
    _titulo(eixos[0, 1], "2. O que aconteceu", f"Semelhança entre os mapas previstos, sem a média de cada língua.\nMédia da diagonal: {virgula(diagonal)}.")
    im = _matriz(eixos[0, 1], matriz)
    fig.colorbar(im, ax=eixos[0, 1], shrink=0.8, label="correlação (azul = parecido, vermelho = oposto)",
                 format=lambda v, _: virgula(v)).outline.set_visible(False)

    ax = eixos[1, 0]
    corte = np.sort(trocas)[::-1][int(0.05 * len(trocas)) - 1]  # os 5% maiores pareamentos começam aqui
    _titulo(ax, "3. Pode ser acaso?", f"Média da diagonal ao embaralhar os pares. O acaso chega a um valor\nigual ou maior em {virgula(100 * p, 1 if p >= 0.001 else 2)}% das vezes (p = {texto_p(p)}). Na faixa azul, p seria até 0,05.")
    alturas, _, _ = ax.hist(trocas, bins=24, color=CINZA, edgecolor="white", linewidth=1)
    topo = alturas.max() * 1.3
    ax.axvspan(corte, max(trocas.max(), diagonal, corte) * 1.08, color=AZUL, alpha=0.12, lw=0)
    ax.axvline(diagonal, color=AZUL, lw=2.5)
    ax.text(diagonal, topo * 0.98, f"par verdadeiro: {virgula(diagonal)} ", color=TINTA, fontsize=11, fontweight="bold", ha="right", va="top")
    ax.set(ylim=(0, topo), xlabel="média da diagonal", ylabel="pareamentos embaralhados")
    ax.xaxis.set_major_formatter(lambda v, _: virgula(v, 1))
    ax.yaxis.set_major_locator(plt.MaxNLocator(integer=True))

    ax = eixos[1, 1]
    _titulo(ax, "4. O motivo", "De onde vem a semelhança. A barra cinza é onde caem 95% dos embaralhamentos;\nponto à direita dela fica acima do acaso.")
    for y, (rotulo, (real, p_linha, embaralhadas)) in enumerate(reversed(entradas.items())):
        ax.plot([embaralhadas.min(), np.quantile(embaralhadas, 0.95)], [y, y], color=CINZA, lw=12, solid_capstyle="butt")
        ax.scatter(real, y, s=110, color=AZUL, edgecolor="white", linewidth=2, zorder=3)
        ax.text(real, y + 0.17, f"{virgula(real)} (p = {texto_p(p_linha)})", ha="center",
                va="bottom", fontsize=10, color=TINTA)
    ax.set_yticks(range(len(entradas)), list(reversed(entradas)))
    ax.set(ylim=(-0.5, len(entradas) - 0.4), xlabel="média da diagonal")
    ax.margins(x=0.15)
    ax.xaxis.set_major_formatter(lambda v, _: virgula(v, 1))

    for ax in eixos[1]:
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.spines["bottom"].set_color(GRADE)
        ax.tick_params(length=0, colors=TINTA_2)
        ax.grid(axis="x", color=GRADE, lw=0.8)
        ax.set_axisbelow(True)
    fig.savefig(arquivo, dpi=150)
    plt.close(fig)
