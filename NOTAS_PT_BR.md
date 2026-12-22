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

Não apareceu efeito: p = 0,442. **Esse número não vale mais como referência:** ele saiu de vetores de texto errados, como explicado abaixo.

Esse valor subtrai de cada mapa a média do seu idioma. A primeira versão da análise subtraía a média única das
10 frases e dava p = 0,225. A conta foi trocada depois de ver esse resultado, então é justo mostrar sempre as duas.

## O que foi visto de problema e o que a investigação mostrou

| Suspeita ou problema | O que a investigação mostrou | Situação |
|---|---|---|
| O WhisperX transcrevia o português como se fosse inglês | Vale para o código original da Meta, que não tem português. Nas nossas execuções o idioma já ia como `pt` | Resolvido |
| O LLaMA recebia texto errado | Sim, mas por causa dos **acentos**. O JSON do WhisperX é UTF-8 e o Windows o lia como cp1252: "mãe está" virava "mÃ£e estÃ¡". Afetou 3 das 5 frases em português (2, 3 e 4) | Resolvido |
| Os vetores do LLaMA não correspondiam às palavras | Este foi o **maior problema**, e vale também para o inglês. Em lote, o tokenizador do `unsloth/Llama-3.2-3B` preenche as frases curtas à esquerda, mas o neuralset corta à direita. A palavra acabava com o vetor de outra posição. Agora processamos uma palavra por vez (`batch_size = 1` no `teste_cpu.py`) | Resolvido |
| `TRIBE_LANG=portuguese` sozinho dava erro | O neuralset não tem modelo spaCy para português. O remendo só existia no script do experimento e agora está no `tribev2` | Resolvido |
| Fora do inglês, o WhisperX recusava o comando | O código deixava `--align_model` sem valor. Agora a opção só vai em inglês, e nos outros idiomas o WhisperX escolhe o modelo | Resolvido |
| Erros no Windows e sem placa NVIDIA | `float16` não roda em CPU, `facebook/tribev2` virava `facebook\tribev2`, o config trazia caminhos de Linux e as figuras reabriam um arquivo temporário | Resolvido |
| Voz do gTTS com qualidade baixa | Na frase 4 o WhisperX ouviu "tocou **o** violão". Nas outras nove frases, fora os acentos, a transcrição bateu com o texto | Em aberto |

Como confirmamos o caso dos acentos:

- Os bytes de "mãe" no `audio.tsv` estavam codificados duas vezes (`c3 83 c2 a3` em vez de `c3 a3`).
- O texto corrompido aparecia nas chaves do cache do LLaMA, ou seja, chegou ao modelo.
- Com a correção, o WhisperX nos mesmos áudios devolveu as frases 2, 3 e 4 com os acentos certos.

## Resultado depois das correções

Refizemos as 10 previsões com os **mesmos áudios** de antes, para separar o efeito das correções do efeito de trocar a voz.

| Etapa | p, mapas brutos | p, menos a média das 10 frases | p, menos a média de cada idioma |
|---|---|---|---|
| Original | 0,192 | 0,225 | 0,442 |
| Só os acentos corrigidos | 0,183 | 0,217 | 0,483 |
| **Acentos e vetores corrigidos** | **0,558** | **0,092** | **0,100** |

- **Ainda não há efeito significativo:** nenhum p ficou abaixo de 0,05.
- **Conferência palavra a palavra:** comparando com o LLaMA rodado direto na frase, só 23 de 75 palavras tinham o vetor certo no cache antigo. Agora são 75 de 75.
- **Os vetores errados pesavam muito:** a correlação entre o mapa errado e o certo da mesma frase ficou entre 0,70 e 0,99.
- **Os acentos pesavam pouco:** com os vetores certos, corrigir os acentos dá correlação entre 0,972 e 1,000 com o mapa sem a correção.

Correção de uma conclusão anterior: a primeira versão destas notas dizia que as frases 1 e 5 idênticas serviam de controle.
Não serviam. Elas saíram iguais porque reaproveitaram do cache os mesmos vetores errados.

### Cuidados ao ler

- São só 5 pares de frases curtas. O menor p possível é 1/120 = 0,008, e um p alto não prova que o efeito não existe.
- As três versões da matriz usam os mesmos dados, então não contam como três evidências. É preciso escolher a principal **antes** de rodar os áudios novos.
- O resultado com áudios novos deve ser comparado com a linha em negrito, e não com 0,442.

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

Se trocar um áudio, apague o `.tsv` ao lado dele e a pasta `cache`. Senão a transcrição e os vetores antigos são reaproveitados.
O `experimento_pt_en.py` também reaproveita os `previsao.npy` da pasta `experimento`: enquanto os antigos estiverem lá, ele repete o p = 0,442.

Para conferir a parte de português sem rodar os modelos pesados:

```powershell
python tests/test_portugues.py
```
