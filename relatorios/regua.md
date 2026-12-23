# Régua: o que muda o mapa e o que não muda

22/12/2026. Serve para saber o que conferir em cada áudio e quanto cada defeito pesa.

Pegamos as 5 frases, em inglês e português, e mudamos **uma coisa por vez**. A nota compara o mapa novo com o original:

A nota de cada mudança é a **mediana** dos 10 áudios.

- **100 é o melhor possível:** mapa idêntico. Repetir o mesmo áudio dá exatamente 100.
- **0 é o pior:** o mapa ficou tão diferente quanto o de outra frase. Pode ficar negativo, se ficar ainda mais diferente.
- **79 é a referência prática:** é o que dá regravar a mesma frase com a mesma voz. Acima disso, a mudança pesa menos que a variação natural.

![Quanto cada mudança altera o mapa](regua.png)

"Reconhece" é em quantos dos 10 áudios o mapa mudado ainda se parece mais com a própria frase do que com as outras 4 da mesma língua.

## O que aprendemos

1. **Tom de voz, volume e ruído de fundo quase não pesam** (95 a 100). Voz masculina no lugar da feminina costuma pesar pouco (85),
   mas em 3 dos 10 áudios pesou bastante (22 a 46).
2. **Ritmo e pausa pesam mais** (78 a 83), no nível de uma regravação.
3. **Trocar de programa de voz pesa muito** (41). Isso junta voz, ritmo e silêncio nas pontas, e não dá para saber quanto é de cada um.
4. **O texto pesa mais que o áudio.** Sem o áudio a nota cai para 45; sem o texto, despenca para -262. Mas o áudio também conta: só com o texto,
   o mapa já não fica igual ao completo.
5. **Um artigo errado costuma pesar pouco** (94), mas em 3 dos 10 áudios derrubou a nota (-28, 57 e 66). O pior caso foi tirar o "O" do começo de
   "O cachorrinho correu pelo parque": a primeira palavra tem um peso exagerado dentro do modelo.
   Os dois erros reais dos nossos áudios, nas frases 2 e 4 em português, deram 94 e 93.
6. **Mudar de língua pesa muito** (36). Por isso o efeito é pequeno e precisa de muitas frases para aparecer.

## O que conferir em cada áudio

| Ponto | Bom | Refazer |
|---|---|---|
| Palavras (WER) | 0% | Acima de 5%, principalmente se o erro for no começo da frase |
| Maior pausa no meio | Até 0,3 s | Acima de 0,3 s |
| Silêncio nas pontas | Cortado | O programa já corta sozinho |
| Programa de voz | O mesmo nas duas línguas | Um para inglês e outro para português |
| Ritmo | Parecido entre as frases | Frase arrastada ou corrida, 15% ou mais fora do normal |
| Tom, volume, ruído leve | Tanto faz | Não precisa |

## O que conferir no experimento

| Pergunta | Como testamos | Melhor | Pior | O que deu |
|---|---|---|---|---|
| O método acha a mesma frase quando ela está lá? | Mesma língua, vozes diferentes | p até 0,05 | p alto | **0,008** nas duas línguas |
| Ele dá alarme falso? | Pares falsos com a mesma duração | Até 5% das vezes | Muito acima de 5% | Sem descontar o tamanho, **22 a 84%**. Descontando, **5%** ([50 frases](50_frases.md)) |
| É só o tamanho da frase? | Descontar duração, palavras e letras | O efeito continua | O efeito some | **Continua** (p = 0,0001) |
| São só palavras parecidas nas duas línguas? | Só pares sem trechos em comum | O efeito continua | O efeito some | **Continua** (p = 0,013) |
| É só a estrutura da frase? | Comparar só com frases de mesma estrutura | O efeito continua | O efeito some | **Continua, mais fraco** (p = 0,009, 50 frases) |
| Há frases suficientes? | Sortear grupos menores | Chance acima de 80% | Abaixo de 50% | 5 frases: **cerca de 41%**. 10: 72%. 20: 90% |

A primeira linha usa as 5 frases deste projeto; as do alarme falso e da estrutura, as 50. As outras vêm de um piloto com 50 pares diferentes dos nossos e vozes simples do Windows.

## Cuidados

- São só 10 áudios por mudança, e os valores variam bastante de frase para frase. Diferenças pequenas entre as notas não significam nada.
- "Uma palavra trocada" foi quase sempre perto do fim da frase. O modelo lê da esquerda para a direita, então um erro no começo pode pesar mais.
- Só usamos vozes sintéticas. Uma gravação humana ainda não foi testada.

As notas de cada áudio estão em [regua.csv](regua.csv).
