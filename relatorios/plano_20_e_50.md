# Plano das rodadas de 20 e 50 frases

Escrito em 22/12/2026, **antes** de prever qualquer mapa das frases 6 a 50. Serve para ninguém, nem a gente, escolher a conta depois de ver o resultado.

## O que decide

- **Conta principal:** a mesma do relatório de 5 frases. Texto e áudio juntos, menos a média de cada idioma, média da diagonal, teste de permutação.
- **Resultado principal:** o conjunto de 50. O de 20 sai antes, mas está contido nele e não é uma prova separada.
- **Há efeito se** p ficar até 0,05 na conta principal **e também** na conta que desconta o tamanho da frase.

## O controle de tamanho

Frase longa costuma ter tradução longa. Com regressão, tiramos de cada mapa o que se explica por duração do áudio, segundos previstos,
número de palavras e número de letras. Vale a partir de 20 frases; com 5 não sobra dado para isso.

## O que explica

Repetimos a conta com o modelo recebendo **só o texto** e **só o áudio**. Isso mostra de onde vem o efeito, mas não decide se ele existe.

## O que já sabemos, de um piloto

Um piloto com outros 50 pares, sem nenhuma frase daqui, e vozes simples do Windows deu:

| Conta | p com 50 pares |
|---|---|
| Texto e áudio | 0,0001 |
| Descontando o tamanho | 0,0001 |
| Só texto | 0,0001 |
| Só áudio | 0,39 |
| Pares falsos, com a mesma duração e outro significado | nenhum efeito |

Então o que esperamos aqui é: **efeito com texto, nenhum efeito só com áudio**. Se não der isso, a surpresa também será relatada.
Sorteando grupos menores do piloto, a chance de enxergar o efeito foi de cerca de 41% com 5 frases, 72% com 10 e 90% com 20. São estimativas largas
(22 a 58%, 33 a 97% e 69 a 100%) e supõem que frases e vozes novas se comportem como as do piloto.

## O que vamos poder dizer

- Se der efeito: "o mapa previsto de uma frase em inglês se parece mais com o da **sua tradução** do que com o de outra frase".
- Não vamos dizer que o modelo "entende o significado", que os mapas são iguais nem que o cérebro responde assim. O LLaMA, que lê o texto dentro do
  modelo, já aproxima traduções por conta própria, e o efeito é compatível só com isso.

## Áudios

Voz XTTS nas duas línguas. Áudio com WER acima de 5% ou pausa acima de 0,3 s é refeito, com no máximo 5 tentativas no total. Se nenhuma passar, fica a de menor WER
entre as que têm pausa boa, com aviso. Se as 5 tentativas trocarem uma palavra importante (e não só um artigo), a frase é ambígua no ouvido e é
substituída nas duas línguas, **antes** de prever qualquer mapa. Foi o caso da frase 10: "está varrendo" soa igual a "estava rendo".
Nenhuma frase sai do conjunto por causa do resultado dos mapas. Uma linha de apoio mostra a conta sem as 5 frases que já tínhamos visto.

## Nota acrescentada depois do resultado

O plano acima não foi alterado depois de ver os mapas das frases 6 a 50. No piloto, pares falsos de mesma duração não davam efeito. Nas nossas 50 frases,
eles dão, se o tamanho não for descontado (22 a 84% das vezes, contra 5% com o desconto). A exigência das duas contas pegou esse problema.
O plano não previa outro: frases de mesma estrutura também se parecem. Veja o [relatório das 50](50_frases.md).
