# Relatório 1: 5 frases em inglês e português

22/12/2026. Áudios gerados com a mesma voz nas duas línguas (XTTS v2, "Ana Florence").

## Resposta curta

**Com 5 frases, não dá para dizer que o TRIBE v2 prevê o mesmo padrão para a mesma frase nas duas línguas (p = 0,175).**
A mesma frase saiu um pouco mais parecida com a própria tradução do que com as outras, mas um embaralhamento ao acaso
faz igual ou melhor em 17,5% das vezes. O costume é só falar em efeito abaixo de 5%.

Isso também não prova que o efeito não existe: 5 frases são poucas para enxergar um efeito pequeno.

![Esperado, acontecido, acaso e motivo](5_frases.png)

## O que era esperado

Se o modelo captasse o significado, "O cachorrinho correu pelo parque" se pareceria com "The little dog ran across the park"
e não com as outras quatro frases. No painel 1, isso é uma diagonal azul com o resto apagado.

## O que aconteceu

No painel 2 não há uma diagonal que se destaque:

| Frase | Semelhança com a própria tradução | Foi a mais parecida entre as 5? |
|---|---|---|
| 1. cachorrinho no parque | 0,19 | Não |
| 2. mãe fazendo o jantar | 0,66 | Não, perdeu para a frase 5 (0,71) |
| 3. sol no verão | 0,78 | **Sim** |
| 4. violão e cantoria | -0,34 | Não |
| 5. pagar a conta | -0,16 | Não |

Só 1 das 5 frases em inglês teve a própria tradução como a mais parecida, que é o que o acaso daria em média.

## O motivo

*Seção corrigida no mesmo dia, depois da [régua](regua.md) e de um piloto com outros 50 pares de frases.*

1. **São poucas frases, e esta é a causa principal.** Com 5 frases, a chance de enxergar um efeito do tamanho do que apareceu no piloto é de
   cerca de 41%. Ou seja, era mais provável não ver nada, mesmo com o efeito existindo. Com 50 pares, o piloto deu p = 0,0001.
2. **Mudar de língua mexe muito no mapa.** Na régua, a mesma frase na outra língua tem nota 36, quando regravar a mesma frase dá 79. A semelhança entre
   traduções existe, mas é pequena perto dessa diferença.
3. **O que ajuda é o texto.** Com estas mesmas 5 frases, o modelo recebendo só o texto dá p = 0,033; só o áudio, p = 0,758 (painel 4). É só um
   indício: com 5 frases não dá para descontar a duração, que sozinha já aproxima os mapas. Quem confirma são as [50 frases](50_frases.md).
4. **Uma frase destoa e pesa muito.** A frase 5 em português ficou bem diferente de todas (0,65 com a sua tradução, quando a média é 0,88). Com só 5
   frases, uma que destoa já muda o resultado.

**O que estava errado na primeira versão:** dizíamos que a voz pesa tanto quanto a frase. A comparação era entre dois programas de voz, que também mudam o
ritmo e as pausas. Medindo uma coisa por vez, tom, volume e troca para voz masculina pesam pouco.

## O que mudou em relação ao p = 0,442

| Rodada | Voz | p (mapas brutos) | p (menos a média geral) | **p (menos a média de cada idioma)** |
|---|---|---|---|---|
| Original | gTTS | 0,192 | 0,225 | **0,442** |
| Com acentos e vetores de texto corrigidos | gTTS | 0,558 | 0,092 | **0,100** |
| **Final** | XTTS, mesma voz | 0,342 | 0,117 | **0,175** |

- O 0,442 saiu de vetores de texto errados e não serve de referência. As [notas](../NOTAS_PT_BR.md) explicam o defeito.
- A conclusão é a mesma nas três rodadas: sem efeito significativo.
- A coluna em negrito é a principal, escolhida antes de rodar os áudios do XTTS. As outras usam os mesmos dados e não contam como provas a mais.

## Qualidade dos áudios

| Frase | WER em inglês | WER em português | Duração EN / PT |
|---|---|---|---|
| 1 | 0% | 0% | 1,74 / 1,46 s |
| 2 | 0% | **12,5%** | 1,78 / 2,31 s |
| 3 | 0% | 0% | 1,94 / 1,93 s |
| 4 | 0% | **11,1%** | 2,37 / 2,85 s |
| 5 | 0% | 0% | 2,10 / 2,85 s |

**Aviso de WER acima de 5% em duas frases.** O erro é de um único artigo em cada: "cozinhando [o] jantar" e "tocou [o] violão".
Com frases de até 9 palavras, um erro já passa de 10%. Refizemos os dois áudios cinco vezes e nenhuma tentativa passou no WER e na pausa ao
mesmo tempo. O sentido não muda, por isso seguimos com eles. Nenhum áudio tem pausa interna maior que 0,3 s.

## Os mapas

São **previsões do modelo**, não medidas de cérebros reais.

![Mapas previstos das 5 frases](5_frases_cerebros.png)

## Próximo passo

Repetir com 20 e com 50 frases. A conta que decide foi [registrada antes](plano_20_e_50.md) de ver os resultados.
