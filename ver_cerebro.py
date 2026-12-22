"""Desenha a previsão do TRIBE v2 (previsao.npy) no córtex, um painel por segundo -> cerebro.png."""
from pathlib import Path

import numpy as np

from tribev2.plotting import PlotBrain

aqui = Path(__file__).parent
preds = np.load(aqui / "previsao.npy")
print("previsão:", preds.shape, "(segundos, vértices)")

plotter = PlotBrain(mesh="fsaverage5")
# Mesmos parâmetros do tribe_demo.ipynb oficial.
fig = plotter.plot_timesteps(preds, cmap="fire", norm_percentile=99, vmin=0.6, alpha_cmap=(0, 0.2))
fig.savefig(aqui / "cerebro.png", dpi=120, bbox_inches="tight")
print("salvo em cerebro.png")
