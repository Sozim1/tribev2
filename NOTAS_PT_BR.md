# TRIBE v2 em português: notas do experimento

Registro do que queríamos testar, do que deu errado, do que foi investigado e do que já está resolvido.
Última atualização: 22/12/2026.

## O que queríamos testar

O TRIBE v2 recebe texto, áudio ou vídeo e prevê a resposta de fMRI (sinal BOLD) em 20.484 pontos do córtex.
A pergunta é: **a mesma frase, dita em inglês e em português, gera mapas cerebrais previstos parecidos?**

Se o modelo capta o significado, "O cachorrinho correu pelo parque" deveria se parecer mais com
"The little dog ran across the park" do que com frases em inglês sobre outros assuntos.

São 5 pares de frases, e o [experimento_pt_en.py](experimento_pt_en.py) faz o seguinte:

1. Transforma cada frase em fala.
2. Transcreve a fala com o WhisperX, que marca o tempo de cada palavra.
3. Prevê o sinal BOLD com o TRIBE v2 e tira a média no tempo: um mapa por frase.
4. Monta a matriz de correlação EN × PT. A diagonal é a mesma frase nas duas línguas.
5. Faz um teste de permutação com os 120 pareamentos possíveis, para ver se a diagonal se destaca do acaso.

## Primeiro resultado

Não apareceu efeito: p = 0,442.

Esse valor subtrai de cada mapa a média do seu idioma. A primeira versão da análise subtraía a média única das
10 frases e dava p = 0,225. A conta foi trocada depois de ver esse resultado, então é justo mostrar sempre as duas.

## O que foi visto de problema e o que a investigação mostrou

| Suspeita ou problema | O que a investigação mostrou | Situação |
|---|---|---|
| O WhisperX transcrevia o português como se fosse inglês | Vale para o código original da Meta, que não tem português. Nas nossas execuções o idioma já ia como `pt` | Resolvido |
| O LLaMA recebia texto errado | Sim, mas por causa dos **acentos**. O JSON do WhisperX é UTF-8 e o Windows o lia como cp1252: "mãe está" virava "mÃ£e estÃ¡". Afetou 3 das 5 frases em português (2, 3 e 4) | Resolvido |
| `TRIBE_LANG=portuguese` sozinho dava erro | O neuralset não tem modelo spaCy para português. O remendo só existia no script do experimento e agora está no `tribev2` | Resolvido |
| Fora do inglês, o WhisperX recusava o comando | O código deixava `--align_model` sem valor. Agora a opção só vai em inglês, e nos outros idiomas o WhisperX escolhe o modelo | Resolvido |
| Erros no Windows e sem placa NVIDIA | `float16` não roda em CPU, `facebook/tribev2` virava `facebook\tribev2`, o config trazia caminhos de Linux e as figuras reabriam um arquivo temporário | Resolvido |
| Voz do gTTS com qualidade baixa | Na frase 4 o WhisperX ouviu "tocou **o** violão". Nas outras nove frases, fora os acentos, a transcrição bateu com o texto | Em aberto |

Como confirmamos o caso dos acentos:

- Os bytes de "mãe" no `audio.tsv` estavam codificados duas vezes (`c3 83 c2 a3` em vez de `c3 a3`).
- O texto corrompido aparecia nas chaves do cache do LLaMA, ou seja, chegou ao modelo.
- Com a correção, o WhisperX nos mesmos áudios devolveu as frases 2, 3 e 4 com os acentos certos.

## Resultado depois de corrigir os acentos

Refizemos só as previsões em português, com os **mesmos áudios** de antes, para medir apenas o efeito dos acentos.

| Versão da matriz | Diagonal antes → depois | Fora da diagonal antes → depois | p antes → depois |
|---|---|---|---|
| Mapas brutos | 0,877 → 0,888 | 0,848 → 0,859 | 0,192 → 0,183 |
| Menos a média das 10 frases | −0,060 → −0,034 | −0,240 → −0,211 | 0,225 → 0,217 |
| Menos a média de cada idioma | 0,006 → 0,013 | −0,006 → −0,003 | 0,442 → 0,483 |

- **A conclusão não mudou:** nenhuma versão mostra que a tradução se parece mais com a frase original do que o acaso.
- **O efeito dos acentos foi pequeno:** a correlação entre o mapa antigo e o novo foi 0,988 na frase 2, 0,996 na 3 e 0,998 na 4.
- **Controle:** as frases 1 e 5, que não têm acento, deram mapas idênticos aos antigos.

Cuidado ao ler: são só 5 pares de frases curtas, então o teste tem pouca força. Não achar efeito aqui não prova que ele não existe.

## O que ainda falta

- Gerar os 10 áudios com a **mesma voz** nas duas línguas (XTTS v2) ou gravar as frases.
- Medir a qualidade de cada áudio com o WER. Com frases de 5 a 9 palavras, um único erro já passa de 10%.
- Refazer as previsões com os áudios novos e gerar as matrizes de novo.

## Como usar em português

Defina `TRIBE_LANG` **antes** de importar o `tribev2`, e use um processo por idioma. No PowerShell:

```powershell
$env:TRIBE_LANG = "portuguese"
```

```python
import teste_cpu  # configuração para rodar sem placa NVIDIA

model = teste_cpu.carregar_modelo("cache")
eventos = model.get_events_dataframe(audio_path="audios/pt_1.wav")
previsao, segmentos = model.predict(events=eventos)
```

Se trocar um áudio, apague o `.tsv` ao lado dele. Senão a transcrição antiga é reaproveitada.

Para conferir a parte de português sem rodar os modelos pesados:

```powershell
python tests/test_portugues.py
```
