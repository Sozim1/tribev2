# TRIBE v2 em português: notas do experimento

Registro do que queríamos testar, do que deu errado, do que foi investigado e do que já está resolvido.
Última atualização: 27/12/2026.

## O que queríamos testar

O TRIBE v2 recebe texto, áudio ou vídeo e prevê a resposta de fMRI (sinal BOLD) em 20.484 pontos do córtex.
A pergunta é: **a mesma frase, dita em inglês e em português, gera mapas cerebrais previstos parecidos?**

Se o modelo capta o significado, "O cachorrinho correu pelo parque" deveria se parecer mais com
"The little dog ran across the park" do que com frases em inglês sobre outros assuntos.

As frases estão em [frases.py](frases.py), em três conjuntos aninhados: as 5 primeiras, as 20 primeiras e as 50.
O caminho é este:

1. Transforma cada frase em fala, com a mesma voz nas duas línguas.
2. Transcreve a fala com o WhisperX, que marca o tempo de cada palavra.
3. Prevê o sinal BOLD com o TRIBE v2 e tira a média no tempo: um mapa por frase.
4. Monta a matriz de correlação EN × PT. A diagonal é a mesma frase nas duas línguas.
5. Faz um teste de permutação com pareamentos embaralhados, para ver se a diagonal se destaca do acaso.

## Primeiro resultado

Não apareceu efeito: p = 0,442. **Esse número não vale mais como referência:** ele saiu de vetores de texto errados, como explicado abaixo.

Esse valor subtrai de cada mapa a média do seu idioma. A primeira versão da análise subtraía a média única das
10 frases e dava p = 0,225. A conta foi trocada depois de ver esse resultado, então é justo mostrar sempre as duas.

## O que foi visto de problema e o que a investigação mostrou

| Suspeita ou problema | O que a investigação mostrou | Situação |
|---|---|---|
| O WhisperX transcrevia o português como se fosse inglês | Vale para o código original da Meta, que não tem português. Nas nossas execuções o idioma já ia como `pt` | Resolvido |
| O LLaMA recebia texto errado | Sim, mas por causa dos **acentos**. O JSON do WhisperX é UTF-8 e o Windows o lia como cp1252: "mãe está" virava "mÃ£e estÃ¡". Afetou 3 das 5 frases em português (2, 3 e 4) | Resolvido |
| Os vetores do LLaMA não correspondiam às palavras | Este foi o **maior problema**, e atingia as duas línguas. Ele aparece com a cópia do LLaMA que usamos, `unsloth/Llama-3.2-3B`: em lote, ela completa as frases curtas com um símbolo que o neuralset não reconhece como preenchimento. Nada era descartado, e o vetor da palavra virava uma média com esse símbolo e com palavras anteriores. Não testamos se isso acontece com o modelo original da Meta. Agora processamos uma palavra por vez (`batch_size = 1` no `teste_cpu.py`) | Resolvido |
| `TRIBE_LANG=portuguese` sozinho dava erro | O neuralset não tem modelo spaCy para português. O remendo só existia no script do experimento e agora está no `tribev2` | Resolvido |
| Fora do inglês, o WhisperX recusava o comando | O código deixava `--align_model` sem valor. Agora a opção só vai em inglês, e nos outros idiomas o WhisperX escolhe o modelo | Resolvido |
| Erros no Windows e sem placa NVIDIA | `float16` não roda em CPU, `facebook/tribev2` virava `facebook\tribev2`, o config trazia caminhos de Linux e as figuras reabriam um arquivo temporário | Resolvido |
| Voz do gTTS com qualidade baixa | Trocada pelo XTTS v2, com a mesma voz nas duas línguas. Cada áudio passa por WER e por maior pausa, e o reprovado é refeito com outra semente | Resolvido, com avisos em algumas frases |
| Pausas dentro da frase | O WER não percebe silêncio, e duas pausas de 0,5 s já mudam o mapa. Por isso há um limite de 0,3 s | Resolvido |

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
- Os resultados com os áudios novos devem ser comparados com a linha em negrito, e não com 0,442.

## Resultados com a mesma voz nas duas línguas

- [Relatório 1: 5 frases](relatorios/5_frases.md)
- [Relatório 2: 20 frases](relatorios/20_frases.md)
- [Relatório 3: 50 frases, o resultado principal](relatorios/50_frases.md)
- [Régua: o que muda o mapa e o que não muda](relatorios/regua.md)
- [Plano registrado antes das rodadas de 20 e 50](relatorios/plano_20_e_50.md)

**Resumo:** com 50 frases, o mapa previsto de uma frase em inglês se parece mais com o da sua tradução do que com o de outra frase (p = 0,0001, já
descontando o tamanho das frases). O efeito é pequeno, vem com o texto e não foi detectado só com o áudio. São previsões de um modelo, não medidas de
cérebros reais.

**Problemas encontrados:** frases diferentes também têm mapas parecidos quando têm a mesma duração ou a mesma estrutura (tipo de sujeito e tempo verbal).

- **Duração:** sem descontar o tamanho, o teste se engana em 22 a 84% das vezes. Descontando, 5%. Use sempre a conta que desconta o tamanho.
- **Estrutura:** explica uma parte da semelhança, mas não toda. Comparando só frases de mesma estrutura, a tradução ainda ganha (p = 0,009).

## Como refazer o experimento

```powershell
python gerar_e_escolher.py 50
```

```powershell
python experimento_pt_en.py 50
```

```powershell
python robustez.py 50
```

O primeiro gera só os áudios que faltam em `audios/` e refaz os reprovados. O segundo prevê e monta tabelas e figura em
`resultados/50_frases/`. O terceiro tenta derrubar o resultado. Para usar gravações suas, ponha em `audios/` arquivos com os mesmos nomes (`en_1.wav`, `pt_1.m4a`...):
o programa percebe a troca e refaz só o que depende deles.

A voz é do XTTS v2, cuja licença (CPML) só permite uso não comercial. Por isso os áudios não estão no repositório.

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
O `experimento_pt_en.py` já cuida disso sozinho.

Para conferir a parte de português sem rodar os modelos pesados:

```powershell
python tests/test_portugues.py
```

```powershell
python tests/test_analise.py
```
