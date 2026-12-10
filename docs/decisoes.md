# Decisões

## O que foi decidido

| Decisão | Motivo |
| --- | --- |
| Tableau Public lendo CSVs versionados no git | o Tableau Public não conecta em banco; com os CSVs no git, quem abre o painel tem os dados com que ele foi feito |
| Consultas de exportação em SQL, uma por formato de gráfico | o funil sai em formato longo (`CROSS JOIN LATERAL`); o Tableau só arrasta campos |
| Uma fonte com relacionamentos, e não junções | cada tabela mantém o próprio grão; uma venda com 3 produtos não triplica o valor |
| `COUNTD` no win rate por produto | uma oportunidade com vários produtos conta uma vez |
| Protótipo em HTML antes do Tableau | a disposição e os números validados sem licença nem clique |
| Recomendações calculadas em SQL, só com taxas que já aconteceram | nenhuma melhora maior que a observada |
| **Taxa do vendedor encolhida para a média** (desvio 1) | parte de quem fica abaixo da média teve azar, e azar não se treina |
| **Win rate por produto só dentro do mesmo tipo de negócio** (desvio 2) | a expansão ganha mais e só vende complementos |

## Alternativas e custo

| Pergunta | Escolhido | Alternativas | O que custou a escolha |
| --- | --- | --- | --- |
| Ferramenta | Tableau Public | Power BI (projeto 11); Looker Studio; Streamlit (projeto 29); Metabase | O mais pedido em vaga de análise e gratuito. O painel fica público e só lê arquivo: atualizar é exportar e publicar de novo, à mão |
| Dados | CSV exportado | extrato `.hyper`; conexão ao vivo (Tableau pago) | Sem conexão ao vivo, o painel envelhece. Para dado sintético que não muda, é o certo |
| Estimativa por vendedor | bayesiano empírico (encolhe para a média pela variância entre vendedores) | taxa crua; modelo hierárquico; dividir o período e medir fora da amostra | Uma fórmula em SQL, sem biblioteca. Ainda erra +21% na mediana de 11 seeds, porque não separa o mix de tipos de negócio de cada vendedor. O modelo hierárquico com o tipo resolveria, fora do SQL |
| Efeito do produto | comparar dentro do mesmo tipo de negócio | regressão logística com tipo e vendedor | Simples de mostrar num filtro do Tableau. Só tira a mistura que se conhece |

## Desvios

1. **Recomendação dos vendedores contava sorte como falta de treino.** A conta somava quanto cada vendedor abaixo da
   média fica abaixo dela, pela taxa observada: 62 vendas e R$ 1,36 milhão. O gerador (projeto 01) sabe a verdade, e
   pela taxa verdadeira dos mesmos vendedores seriam 36. Em 11 seeds, a conta crua erra +60% na mediana (de +24% a
   +138%). Dá para ver sem saber a verdade: escolhendo os vendedores na primeira metade do período, o déficit deles cai
   de 42,5 para 19,3 vendas na segunda. Com a taxa encolhida para a média, a recomendação passou a 44 vendas e
   R$ 964.596; o erro mediano nas 11 seeds caiu para +21%.
2. **"Planos vendem pior" era a mistura de tipos.** No total, complementos ganham 5,2 pontos a mais que planos. Mas a
   expansão ganha 59,8% (negócio novo, 35,8%) e só vende complementos. Só em negócio novo, a diferença é 1,9 ponto; nas
   11 seeds, vai de -2,4 a +3,9. No gerador, o produto nem entra na chance de ganhar.
