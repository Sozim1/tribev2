"""Gera os áudios que faltam e refaz os reprovados, com a mesma regra para as duas línguas.

    python gerar_e_escolher.py 20

Um áudio passa se o WER for até 5% e a maior pausa até 0,3 s. Quem não passa é refeito com as sementes 1 a 4, e fica
a primeira que passar. Se nenhuma passar, fica a de menor WER entre as que têm a pausa dentro do limite, com aviso.
Só mexe nos áudios que ele mesmo gerou nesta execução: gravações suas em audios/ nunca são refeitas.
"""
import shutil
import subprocess
import sys
from pathlib import Path

import pandas as pd

import verificar_audios as v

SEMENTES = 5
TENTATIVAS = v.AQUI / "tentativas"


def gerar(nomes, semente):
    uv = shutil.which("uv", path=str(Path(sys.executable).parent)) or "uv"  # o uv fica na pasta Scripts do venv
    lotes = [[x for x in nomes if x.startswith(lang)] for lang in v.IDIOMAS]  # as duas línguas ao mesmo tempo
    processos = [subprocess.Popen([uv, "run", "gerar_audios.py", *lote, "--semente", str(semente)], cwd=v.AQUI)
                 for lote in lotes if lote]
    if any([p.wait() for p in processos]):
        sys.exit("A geração dos áudios falhou. Veja o erro acima.")


def escolher(tentativas):
    """Recebe [(semente, WER, pausa)] em ordem e devolve a semente escolhida. No empate, fica a primeira."""
    curtas = [t for t in tentativas if t[2] <= v.PAUSA_MAX]
    return min(curtas, key=lambda t: t[1] if t[1] > v.WER_MAX else 0)[0] if curtas else min(tentativas, key=lambda t: t[2])[0]


def main(n):
    # shortcut: se for interrompido, apague os áudios que ele já tinha criado, senão ficam sem avaliação
    pendentes = [x for lang in v.IDIOMAS for x in v.nomes(lang, n) if not list(v.ORIGEM.glob(f"{x}.*"))]
    if not pendentes:
        return v.main(n)
    TENTATIVAS.mkdir(exist_ok=True)
    historico = {x: [] for x in pendentes}
    for semente in range(SEMENTES):
        if not pendentes:
            break
        gerar(pendentes, semente)
        tabela = v.main(n).set_index("áudio")
        for x in pendentes:
            shutil.copy(v.ORIGEM / f"{x}.wav", TENTATIVAS / f"{x}_s{semente}.wav")
            historico[x].append((semente, float(tabela.WER[x].rstrip("%")) / 100, tabela["maior pausa (s)"][x]))
        pendentes = [x for x in pendentes if tabela.aviso[x]]
        print(f"Semente {semente}: faltam {len(pendentes)} {pendentes}", flush=True)
    escolhas = {x: escolher(h) for x, h in historico.items()}
    for x in pendentes:  # nenhuma semente passou: volta para a melhor delas
        shutil.copy(TENTATIVAS / f"{x}_s{escolhas[x]}.wav", v.ORIGEM / f"{x}.wav")
    arquivo = v.SAIDA / "sementes.csv"
    antigas = pd.read_csv(arquivo).set_index("audio").semente.to_dict() if arquivo.exists() else {}
    pd.Series(antigas | escolhas, name="semente").rename_axis("audio").to_csv(arquivo)
    return v.main(n)


if __name__ == "__main__":
    main(v.quantas_frases())
