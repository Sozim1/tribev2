# Relatório 2: 20 frases em inglês e português

22/12/2026. Mesma voz nas duas línguas (XTTS v2). A conta que decide foi [registrada antes](plano_20_e_50.md) de ver o resultado.

## Resposta curta

**Com 20 frases, o efeito apareceu.** O mapa previsto de uma frase em inglês se parece mais com o da sua tradução do que com o de outra frase:
p = 0,026 na conta principal e p = 0,007 descontando o tamanho das frases. As duas precisavam ficar até 0,05.

**Mas ele é pequeno e, com 20 frases, ainda frágil.** Só 3 das 20 frases têm a própria tradução em 1º lugar. O acaso daria 1.

![Esperado, acontecido, acaso e motivo](20_frases.png)

## Esperado, acontecido e motivo

| | O que é |
|---|---|
| **Esperado** | Cada frase parecida só com a sua tradução: uma diagonal azul (painel 1) |
| **Aconteceu** | A diagonal é mais azul que o resto em média (0,21 contra -0,01), mas não salta aos olhos (painel 2) |
| **Pode ser acaso?** | O acaso chega a esse valor em 2,6% das vezes (painel 3) |
| **Motivo** | A semelhança aparece com o texto (p = 0,030) e não foi detectada só com o áudio (p = 0,572), já descontando o tamanho (painel 4). Com 20 frases, essa separação ainda não é conclusiva |

Por que apareceu agora e não com 5 frases: a diagonal média é quase a mesma (0,23 com 5 e 0,21 com 20). O que mudou foi a margem de erro. Com 5
frases, o acaso passava de 0,47 em 5% das vezes. Com 20, ele só passa de 0,18.

## As contas

| Conta | Diagonal | Outros pares | p | Tradução em 1º |
|---|---|---|---|---|
| **Principal** (texto e áudio, menos a média de cada idioma) | 0,208 | -0,008 | **0,026** | 3 de 20 |
| **Principal, descontando o tamanho** | 0,236 | -0,011 | **0,007** | 2 de 20 |
| Só com o texto, descontando o tamanho | 0,173 | -0,004 | 0,030 | 1 de 20 |
| Só com o áudio, descontando o tamanho | -0,018 | 0,002 | 0,572 | 0 de 20 |
| Só com o texto | 0,228 | 0,001 | 0,023 | 3 de 20 |
| Só com o áudio | -0,094 | 0,006 | 0,781 | 1 de 20 |
| Sem as 5 frases que já tínhamos visto | 0,191 | -0,013 | 0,057 | 2 de 15 |
| Mapas brutos | 0,911 | 0,892 | 0,058 | 4 de 20 |
| Menos a média de todas as frases | 0,089 | -0,147 | 0,006 | 2 de 20 |

Só as duas primeiras decidem. A linha sem as 5 frases antigas fica um pouco acima de 0,05, com o efeito quase do mesmo tamanho. Com 15 frases sobra menos
força para enxergar, então o conjunto de 50 é que vai dizer.

**Aviso acrescentado depois das 50 frases:** a conta principal é inflada pela duração. Pares falsos, de frases diferentes com duração parecida, também dão
"efeito" em 29% das vezes. Descontando o tamanho, isso cai para 6%, perto do normal. Então o número confiável aqui é o p = 0,007. Com 20 frases o resultado ainda é frágil:
sem os 5 pares mais fortes, ele some (p = 0,153). Veja o [relatório das 50](50_frases.md).

## Frases que deram certo e que não deram

Lugar da tradução entre as 20 opções. O 1º é o ideal, e o acaso daria em média 10,5.

| Situação | Frase | Do inglês para o português | Do português para o inglês |
|---|---|---|---|
| ✅ | 2. Minha mãe está cozinhando o jantar na cozinha | 1º | 2º |
| ✅ | 6. O caminhão ficou atolado na lama | 1º | 2º |
| ✅ | 19. Ela tem medo de andar no escuro | 1º | 2º |
| ✅ | 3. O sol é muito quente no verão | 2º | 3º |
| ✅ | 7. A ponte velha caiu dentro do rio | 3º | 2º |
| ✅ | 16. O médico me mandou descansar um pouco | 2º | 4º |
| ✅ | 20. O bolo queimou enquanto eu tomava banho | 8º | 2º |
| ⚠️ | 10. Meu vizinho varreu a calçada hoje de manhã | 7º | 4º |
| ⚠️ | 15. Meu avô já está quase careca | 5º | 9º |
| ⚠️ | 1. O cachorrinho correu pelo parque | 6º | 9º |
| ⚠️ | 13. Ele quebrou a perna jogando futebol | 8º | 11º |
| ⚠️ | 14. O passarinho fez um ninho na nossa janela | 8º | 11º |
| ❌ | 8. Ela perdeu as chaves na praia | 11º | 11º |
| ❌ | 17. Ela cochichou alguma coisa no meu ouvido | 12º | 10º |
| ❌ | 18. O vento derrubou as árvores da minha rua | 12º | 15º |
| ❌ | 4. Ele tocou violão e todo mundo começou a cantar | 13º | 15º |
| ❌ | 5. Preciso pagar a conta antes de sexta-feira | 16º | 12º |
| ❌ | 11. O avião atrasou por causa da tempestade | 14º | 14º |
| ❌ | 9. A professora escreveu a resposta no quadro | 15º | 15º |
| ❌ | 12. As crianças estão escondidas embaixo da cama | 14º | 16º |

✅ média dos dois lugares até 5. ⚠️ melhor que o acaso. ❌ igual ou pior que o acaso.

**Essa lista descreve, não explica.** Mesmo sem efeito nenhum, algumas frases ficariam nos primeiros lugares por sorte. Não dá para dizer, só com ela, que
um tipo de frase funciona e outro não. O que tem valor é o conjunto.

## Qualidade dos áudios

38 dos 40 áudios passaram: WER de 0% e pausa até 0,3 s. Os outros dois são os das frases 2 e 4 em português, com um artigo errado cada. Na [régua](regua.md),
esses dois erros quase não mudam o mapa (notas 94 e 93).

A frase 10 foi trocada antes de prever qualquer mapa, porque "está varrendo" era ouvido como "estava rendo" nas 5 tentativas.

## Cuidados

- São previsões de um modelo, não medidas de cérebros reais.
- O LLaMA, que lê o texto dentro do modelo, já aproxima traduções por conta própria. O efeito pode vir só disso, então não prova que o modelo "entende o
  significado".
- Este conjunto está dentro do de 50, então os dois resultados não são provas independentes.
