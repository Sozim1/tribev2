"""Teste do TRIBE v2 em CPU: texto -> fala -> previsão da resposta fMRI (BOLD) no fsaverage5."""
import os
import sys
from pathlib import Path

# O whisperx roda via "uvx", que fica na pasta Scripts do venv: assim funciona sem ativar o venv.
os.environ["PATH"] = str(Path(sys.executable).parent) + os.pathsep + os.environ["PATH"]

# Windows sem Modo de Desenvolvedor não cria symlinks no cache do Hugging Face (WinError 1314).
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS", "1")

import numpy as np

from tribev2 import TribeModel

# O config publicado fixa device=cuda nos extratores; aqui não tem GPU NVIDIA.
CONFIG_CPU = {f"data.{f}.device": "cpu" for f in ["text_feature", "audio_feature"]}
CONFIG_CPU |= {f"data.{f}.image.device": "cpu" for f in ["video_feature", "image_feature"]}
# Mesmos pesos do meta-llama/Llama-3.2-3B, sem precisar de aprovação da Meta (licença Llama 3.2 continua valendo).
CONFIG_CPU["data.text_feature.model_name"] = "unsloth/Llama-3.2-3B"
# O config usa 20 processos auxiliares; no Windows cada um reexecuta o script. Pra um texto curto, 0 basta.
CONFIG_CPU["data.num_workers"] = 0
# Uma palavra por vez: em lote, o neuralset corta o preenchimento do lado errado e troca os vetores das palavras.
CONFIG_CPU["data.text_feature.batch_size"] = 1


def carregar_modelo(cache_folder):
    return TribeModel.from_pretrained("facebook/tribev2", cache_folder=cache_folder, config_update=CONFIG_CPU)


def main():
    aqui = Path(__file__).parent
    texto = aqui / "teste.txt"
    texto.write_text(
        "The little dog ran across the park. It stopped near the old tree and barked at a bird. "
        "Then it heard its owner calling, turned around, and ran back home for dinner.",
        encoding="utf-8",
    )

    model = carregar_modelo(aqui / "cache")
    df = model.get_events_dataframe(text_path=str(texto))
    print(df[["type", "start", "duration"]].head(20))

    preds, segments = model.predict(events=df)
    print("previsões:", preds.shape)  # (n_TRs, n_vértices)
    assert preds.shape[1] == 20484, "fsaverage5 tem 10242 vértices por hemisfério"
    np.save(aqui / "previsao.npy", preds)
    print("salvo em previsao.npy")


if __name__ == "__main__":  # obrigatório no Windows quando o PyTorch abre processos
    main()
