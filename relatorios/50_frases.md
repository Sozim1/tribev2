# Relatório 3: 50 frases em inglês e português

22/12/2026. Este é o resultado principal. Mesma voz nas duas línguas (XTTS v2), e a regra de decisão foi [registrada antes](plano_20_e_50.md).

## Resposta curta

**Sim, o efeito existe.** O mapa previsto de uma frase em inglês se parece mais com o da sua tradução em português do que com o de outra frase. As duas
contas combinadas deram p = 0,0001, o menor valor possível com 10 mil sorteios.

**Mas é um efeito médio, não um reconhecimento.** Descontando o tamanho, só 4 das 50 frases têm a própria tradução em 1º lugar
(7 sem descontar). O acaso daria 1.

![Esperado, acontecido, acaso e motivo](50_frases.png)

## Esperado, acontecido e motivo

| | O que é |
|---|---|
| **Esperado** | Cada frase parecida só com a sua tradução: uma diagonal azul (painel 1) |
| **Aconteceu** | A diagonal é mais azul que o resto em média (0,27 contra 0,00), mas é difícil de ver a olho (painel 2) |
| **Pode ser acaso?** | Em 10 mil sorteios, nenhum chegou ao valor verdadeiro (painel 3) |
| **Motivo** | A semelhança entre traduções vem com o texto (p = 0,0001) e não foi detectada só com o áudio (p = 0,957), já descontando o tamanho (painel 4) |

## De 5 para 50 frases

| | 5 frases | 20 frases | 50 frases | Só as frases 21 a 50 |
|---|---|---|---|---|
| **Conta principal:** p | 0,175 | 0,026 | **0,0001** | 0,0001 |
| **Descontando o tamanho:** p | não dá para fazer | 0,007 | **0,0001** | 0,0001 |
| Diagonal média | 0,23 | 0,21 | 0,27 | 0,32 |
| Só o texto, descontando o tamanho: p | não dá para fazer | 0,030 | 0,0001 | 0,0001 |
| Só o áudio, descontando o tamanho: p | não dá para fazer | 0,572 | 0,957 | 0,986 |

O tamanho do efeito mudou pouco. O que mudou foi a margem de erro, que diminui com mais frases. A última coluna é a mais independente: são 30 frases que
não estavam em nenhum relatório anterior. O primeiro teste do projeto, com os [vetores de texto errados](../NOTAS_PT_BR.md), tinha dado
p = 0,442.

## Duas armadilhas que achamos

Para saber se o teste se engana, casamos cada frase com outra **diferente**, mas parecida em alguma coisa. Se só a tradução importasse, esses pares falsos
não deveriam dar nada. O normal é o teste se enganar em 5% das vezes.

**1. Duração.** Frases de mesma duração têm mapas parecidos, e isso infla a conta principal. Descontar o tamanho resolve:

| Pares falsos com | Conta principal se engana em | Descontando o tamanho |
|---|---|---|
| Quase a mesma duração (caso extremo) | 84% | 5% |
| Duração tão parecida quanto a das traduções | 22% | 5% |

Por isso o plano exigia as duas contas, e **a que vale como prova é a que desconta o tamanho**.

**2. Estrutura.** Frases com o mesmo tipo de sujeito e o mesmo tempo verbal também têm mapas parecidos, e descontar o tamanho **não** resolve isso. O
teste se engana em 16% das vezes com pares falsos de mesma estrutura, e em 33% se eles tiverem também quase a mesma duração. Então uma parte da semelhança
entre traduções vem da estrutura da frase.

Mas não é só isso. Comparando cada frase apenas com outras de mesma estrutura, a tradução continua ganhando: **p = 0,009**. Nessas frases, a diagonal
verdadeira é 0,22, e a dos pares falsos de mesma estrutura, 0,07.

## Outras tentativas de derrubar o resultado

Todas com o tamanho já descontado. Foram escolhidas depois de ver o resultado, então servem de apoio. O mesmo vale para o teste da estrutura, em que as
frases foram classificadas à mão.

| Tentativa | p |
|---|---|
| Trocar só entre frases de mesma estrutura | 0,009 |
| Tirar os 5 pares mais fortes | 0,001 |
| Tirar os 10 pares mais fortes | 0,026 |
| Tirar as 5 frases que já tínhamos visto | 0,0001 |
| Trocar só entre frases com o mesmo tipo de começo ("The", "He/She" e "O/A") | 0,0002 |
| Tirar pares com palavras parecidas nas duas línguas (sobram 44) | 0,0002 |

A diferença entre usar só o texto e só o áudio também é clara: 0,43, com intervalo de 95% de 0,26 a 0,60.

Um segundo agente de IA refez a conta do zero, antes de olhar o nosso código, e chegou aos mesmos números.

## Frases que deram certo e que não deram

Lugar da tradução entre as 50 opções. O 1º é o ideal, e o acaso daria em média 25,5.

✅ média dos dois lugares até 12,5: **26 frases**. ⚠️ melhor que o acaso: **9**. ❌ igual ou pior que o acaso: **15**.

A última coluna repete a nota descontando o tamanho da frase.

| Situação | Frase | Do inglês para o português | Do português para o inglês | Descontando o tamanho |
|---|---|---|---|---|
| ✅ | 32. O chefe gritou com todo mundo na reunião | 1º | 1º | ✅ |
| ✅ | 43. Esse barulho me dá dor de cabeça | 1º | 1º | ✅ |
| ✅ | 45. Ela chorou no final do filme | 1º | 1º | ✅ |
| ✅ | 7. A ponte velha caiu dentro do rio | 1º | 3º | ✅ |
| ✅ | 44. O espelho da sala está imundo | 3º | 1º | ✅ |
| ✅ | 6. O caminhão ficou atolado na lama | 1º | 4º | ✅ |
| ✅ | 19. Ela tem medo de andar no escuro | 2º | 3º | ✅ |
| ✅ | 2. Minha mãe está cozinhando o jantar na cozinha | 1º | 6º | ✅ |
| ✅ | 16. O médico me mandou descansar um pouco | 4º | 4º | ⚠️ |
| ✅ | 36. O navio afundou no meio do mar | 1º | 7º | ⚠️ |
| ✅ | 28. O caçador seguiu as pegadas pela mata | 5º | 4º | ✅ |
| ✅ | 26. A lua desapareceu atrás das nuvens | 6º | 4º | ✅ |
| ✅ | 20. O bolo queimou enquanto eu tomava banho | 9º | 2º | ✅ |
| ✅ | 40. A galinha bota ovos toda manhã | 3º | 8º | ✅ |
| ✅ | 31. O gelo derreteu no meu copo | 7º | 5º | ⚠️ |
| ✅ | 37. Ele escorregou no tapete do corredor | 5º | 8º | ⚠️ |
| ✅ | 41. O pão da padaria continua quentinho | 5º | 9º | ✅ |
| ✅ | 29. As vacas estão comendo capim perto da cerca | 8º | 8º | ✅ |
| ✅ | 38. A torneira está pingando desde ontem | 11º | 5º | ⚠️ |
| ✅ | 1. O cachorrinho correu pelo parque | 8º | 10º | ✅ |
| ✅ | 3. O sol é muito quente no verão | 11º | 8º | ⚠️ |
| ✅ | 14. O passarinho fez um ninho na nossa janela | 6º | 13º | ✅ |
| ✅ | 34. Meu dente dói quando bebo água gelada | 12º | 11º | ⚠️ |
| ✅ | 35. Os garçons estão cansados de ficar em pé | 18º | 5º | ❌ |
| ✅ | 46. Alguém roubou minha carteira no metrô | 16º | 7º | ✅ |
| ✅ | 49. A neve cobriu os telhados das casas | 12º | 12º | ✅ |
| ⚠️ | 13. Ele quebrou a perna jogando futebol | 13º | 13º | ❌ |
| ⚠️ | 21. O rei morreu sem deixar filhos | 15º | 11º | ✅ |
| ⚠️ | 10. Meu vizinho varreu a calçada hoje de manhã | 16º | 12º | ❌ |
| ⚠️ | 22. Meus sapatos ficaram molhados na chuva | 13º | 15º | ✅ |
| ⚠️ | 18. O vento derrubou as árvores da minha rua | 19º | 10º | ❌ |
| ⚠️ | 27. Eles se casaram numa igreja pequena | 13º | 18º | ⚠️ |
| ⚠️ | 30. Eu esqueci meu guarda-chuva no trabalho | 7º | 25º | ❌ |
| ⚠️ | 25. O pescador voltou para casa com o balde vazio | 19º | 19º | ⚠️ |
| ⚠️ | 42. Os bombeiros salvaram uma mulher do incêndio | 23º | 27º | ❌ |
| ❌ | 8. Ela perdeu as chaves na praia | 26º | 26º | ✅ |
| ❌ | 47. Tem uma aranha enorme no teto do quarto | 25º | 30º | ✅ |
| ❌ | 24. Ela mesma cortou as unhas em casa | 29º | 27º | ✅ |
| ❌ | 48. O juiz não acreditou na testemunha | 27º | 29º | ❌ |
| ❌ | 15. Meu avô já está quase careca | 33º | 24º | ❌ |
| ❌ | 23. O ladrão fugiu pela porta dos fundos | 31º | 28º | ❌ |
| ❌ | 4. Ele tocou violão e todo mundo começou a cantar | 31º | 29º | ⚠️ |
| ❌ | 39. Meu irmão aprendeu a nadar na semana passada | 40º | 29º | ⚠️ |
| ❌ | 33. O fazendeiro matou uma cobra com uma pá | 30º | 40º | ⚠️ |
| ❌ | 9. A professora escreveu a resposta no quadro | 35º | 38º | ⚠️ |
| ❌ | 17. Ela cochichou alguma coisa no meu ouvido | 42º | 31º | ❌ |
| ❌ | 5. Preciso pagar a conta antes de sexta-feira | 42º | 34º | ❌ |
| ❌ | 50. O velhinho cochilou com o jornal na mão | 39º | 41º | ❌ |
| ❌ | 11. O avião atrasou por causa da tempestade | 43º | 39º | ❌ |
| ❌ | 12. As crianças estão escondidas embaixo da cama | 39º | 43º | ⚠️ |

**As mais confiáveis** são as 18 que ficam em ✅ nas duas contas: 1, 2, 6, 7, 14, 19, 20, 26, 28, 29, 32, 40, 41, 43, 44, 45, 46 e 49. As que ficam em ❌
nas duas são 7: 5, 11, 15, 17, 23, 48 e 50.

**Essa lista descreve, não explica.** 23 das 50 frases mudam de situação quando o tamanho é descontado, e parte da ordem é sorte. Ela não prova que um tipo de
frase funciona melhor que outro.

## O que podemos dizer e o que não podemos

- ✅ "O modelo prevê mapas mais parecidos para uma frase e sua tradução do que para frases diferentes."
- ❌ "O cérebro responde igual nas duas línguas." São previsões de um modelo, não medidas de pessoas.
- ❌ "O modelo entende o significado." O LLaMA, que lê o texto dentro do modelo, já aproxima traduções por conta própria, e isso pode explicar tudo. Além
  disso, parte da semelhança vem da estrutura da frase.
- ❌ "O áudio não importa." Ele muda bastante o mapa ([régua](regua.md)). Só não detectamos nele a semelhança entre traduções.

## Qualidade dos áudios

98 dos 100 áudios passaram: WER de 0% e pausa até 0,3 s. Os outros dois são os das frases 2 e 4 em português, com um artigo errado cada. Nenhuma frase foi
retirada depois de ver os mapas.

## Como refazer

```
python gerar_e_escolher.py 50
python experimento_pt_en.py 50
python robustez.py 50
```
