[English](README.en.md)

[![CI](https://github.com/amaral-code/tableau-sales-funnel/actions/workflows/ci.yml/badge.svg)](https://github.com/amaral-code/tableau-sales-funnel/actions/workflows/ci.yml) [![Release](https://github.com/amaral-code/tableau-sales-funnel/actions/workflows/release.yml/badge.svg)](https://github.com/amaral-code/tableau-sales-funnel/actions/workflows/release.yml) [![Versão](https://img.shields.io/github/v/release/amaral-code/tableau-sales-funnel)](https://github.com/amaral-code/tableau-sales-funnel/releases)

# Funil de Vendas no Tableau

Dashboard do funil de vendas da NovaTech, uma SaaS B2B fictícia: conversão por etapa, win rate por vendedor e por produto, ciclo, ticket médio e previsão de receita, com três recomendações de negócio calculadas nos dados.

**Dashboard publicado:** [NovaTech · Funil de vendas no Tableau Public](https://public.tableau.com/app/profile/miguel.amaral4501/viz/NovaTechFunildevendas/Paineldevendas)

[![Dashboard no Tableau Public: indicadores, funil, win rate por vendedor e por produto e previsão de receita](docs/dashboard.png)](https://public.tableau.com/app/profile/miguel.amaral4501/viz/NovaTechFunildevendas/Paineldevendas)

## Como explicar em 1 minuto

1. **Problema:** o gerente comercial precisa ver numa tela onde o funil perde negócios, quem vende melhor e quanto vai entrar.
2. **Decisão:** Tableau Public lendo CSVs exportados das views do projeto 09 por SQL, versionados no git; protótipo em HTML antes. Alternativas e custo em [docs/decisoes.md](docs/decisoes.md).
3. **Engenharia:** uma fonte com relacionamentos (cada tabela no seu grão), `COUNTD` para não contar venda duas vezes, 10 testes que conferem os CSVs contra o SQL e o README, recomendações calculadas em SQL.
4. **Prova:** os números do painel batem com o projeto 09; as recomendações foram medidas contra a verdade do gerador em 11 seeds.
5. **O que deu errado:** duas leituras do painel estavam erradas. A recomendação de treinar vendedores prometia **62 vendas**, e a verdade é **36**: parte de quem fica abaixo da média teve azar. E "os planos vendem pior" era a expansão, que ganha mais e só vende complementos.

## Onde ele entra

```mermaid
flowchart LR
    G["01 gerador"] --> S["09 SQL<br/>views vw_*"]
    S -->|"exportar.py"| C["dados/*.csv"]
    C --> T["10 este painel<br/>Tableau Public"]
    C --> P["prévia em HTML"]
```

## O que rodou e onde

| Peça | Ferramenta | Onde roda | Por quê |
| --- | --- | --- | --- |
| Dados | views do projeto 09 | Supabase; PostgreSQL local para testar | uma fonte para SQL e painel |
| Exportação | SQL e `COPY` | local | 5 CSVs em 0,4 s |
| Painel | Tableau Public | nuvem do Tableau | gratuito e público |
| Protótipo | Python sem dependência, HTML | local | validar antes de montar |
| Testes | pytest sobre os CSVs | CI | 10 testes, sem banco |
| Recomendações e sorte | `experimentos/`, pandas e o gerador | local | 11 seeds contra a verdade |

## Problema

O gerente comercial precisa ver em uma tela onde o funil perde negócios, quem vende melhor e quanto vai entrar nos próximos meses. As respostas existem em SQL ([projeto 09](https://github.com/amaral-code/sql-revops-analytics)), mas consulta não é ferramenta de reunião.

## Solução

```
gerador (projeto 01) → Supabase + views (projeto 09) → exportar.py → dados/*.csv → Tableau Public
```

O Tableau Public não conecta em banco de dados, só em arquivo. Por isso:

1. As views do projeto 09 já entregam uma linha por oportunidade, com uma coluna por etapa alcançada.
2. Cinco consultas em [`exportacoes/`](exportacoes) preparam os dados no formato que cada gráfico precisa. O funil, por exemplo, sai em formato longo com `CROSS JOIN LATERAL`: uma linha por oportunidade em cada etapa.
3. [`exportar.py`](exportar.py) roda as consultas com `COPY` e grava os CSVs em [`dados/`](dados), que vão para o git: quem abrir o dashboard tem exatamente os dados com que ele foi feito.
4. No Tableau, uma fonte só: `oportunidades` relacionada a `funil`, `itens` e `pipeline_aberto` pela oportunidade, com 4 campos calculados e 5 planilhas. O [guia de montagem](docs/guia-tableau.md) registra cada passo e o valor que cada gráfico deve mostrar.
5. Antes do Tableau, a disposição foi validada num [protótipo em HTML](docs/previa.html) gerado por `python previa.py`, com os mesmos números ([imagem](docs/previa.png)).

## Resultado (seed 42)

| Indicador | Valor |
| --- | --- |
| Oportunidades | 1.894, das quais 699 ganhas (36,9% do funil) |
| Win rate (ganhas ÷ fechadas) | 38,8% |
| Ticket médio anual | R$ 22.782 |
| Ciclo médio de venda | 49,8 dias |
| Pipeline aberto | R$ 2.293.920, ou R$ 1.292.285 ponderado pela chance de ganhar |
| Win rate por vendedor | de 22,5% a 51,3% |
| Win rate por produto, negócio novo | de 34,2% (NovaCRM Starter) a 40,8% (Assistente IA), sem separação entre planos e complementos |
| Negócio novo x expansão | 35,8% contra 59,8%: o tipo de negócio pesa mais que o produto |

## 3 recomendações

Calculadas em [`analises/recomendacoes.sql`](analises/recomendacoes.sql), só com taxas que já aconteceram nos dados.

1. **Atacar o gargalo entre Proposta e Negociação.** É a pior passagem do funil: 74,0% seguem adiante, contra 79,9% da melhor passagem. Igualar as duas renderia **56 vendas a mais, cerca de R$ 1,28 milhão em valor anual**. Ação: revisar o modelo de proposta e ligar em até 48 horas depois de enviá-la.
2. **Treinar os vendedores abaixo da média.** Juntos eles ganham 32,1% do que fecham, contra 38,8% do time. Mas parte disso é azar, que não se treina: com a taxa de cada um encolhida para a média, chegar à média renderia **44 vendas a mais, cerca de R$ 964 mil** (a conta crua dizia 62 e R$ 1,36 milhão). Ação: pareamento com os três melhores e revisão semanal das oportunidades perdidas; conferir no trimestre seguinte quem continua abaixo antes de cobrar meta.
3. **Encher o pipeline antes do próximo trimestre.** A cobertura é de 1,62 vez o valor ganho por trimestre, abaixo da regra de bolso de 3. Faltam **R$ 1,96 milhão em oportunidades abertas**. Ação: concentrar marketing em indicação, o canal de menor custo por cliente (R$ 351, consulta 22 do projeto 09).

## Recomendação contra a verdade

O gerador sabe a chance verdadeira de cada vendedor, então dá para medir quanto cada conta erra ([experimento](experimentos/recomendacoes_e_sorte.py), [11 seeds](resultados/recomendacoes_e_sorte.csv)):

| Estimativa da recomendação 2 | Seed 42 | Erro contra a verdade, mediana de 11 seeds |
| --- | ---: | ---: |
| taxa crua de cada vendedor (como era) | 62 vendas | +60% (de +24% a +138%) |
| taxa encolhida para a média (como ficou) | 44 vendas | +21% (de -13% a +73%) |
| verdade do gerador | 36 vendas | — |

Sem saber a verdade, a sorte aparece fora da amostra: escolhendo os vendedores abaixo da média na primeira metade do período, o déficit deles cai de 42,5 vendas para 19,3 na segunda.

O mesmo vale para produto: no total, complementos ganham 5,2 pontos a mais que planos; só em negócio novo, 1,9. No gerador, o produto nem entra na chance de ganhar.

## Falhas e achados

| O que aconteceu | Como apareceu | O que mudou |
| --- | --- | --- |
| Recomendação de treino prometia 62 vendas; a verdade é 36 | experimento contra o gerador, 10/12 | taxa encolhida para a média: 44 |
| "Planos vendem pior" era a mistura de negócio novo e expansão | o mesmo experimento | coluna `tipo` nos itens; painel e prévia só em negócio novo |

## Como reproduzir

```bash
pip install -r requirements.txt
copy .env.example .env          # mesma conexão do projeto 09
python exportar.py              # 5 CSVs em dados/
pytest                          # confere os CSVs
```

Depois, siga o [guia de montagem](docs/guia-tableau.md) no Tableau Public.

## CI/CD

| Workflow | Quando | O que faz |
| --- | --- | --- |
| CI (`ci.yml`) | push e pull request | lint com ruff; testes dos CSVs exportados |
| Release (`release.yml`) | tag `v*` | roda os testes de novo, gera os 5 CSVs do painel e publica a release sozinho |
| Dependabot | todo mês | pull request para atualizar actions e dependências; o CI decide se entra |

Nova versão: `git tag vX.Y.Z && git push origin vX.Y.Z`.

## Arquivos

| Caminho | O que tem |
| --- | --- |
| [`exportacoes/`](exportacoes) | as 5 consultas que preparam os dados |
| [`dados/`](dados) | os CSVs que o Tableau lê (11.758 linhas) |
| [`docs/decisoes.md`](docs/decisoes.md) e [`docs/runbook.md`](docs/runbook.md) | decisões, alternativas e o que fazer |
| [`experimentos/`](experimentos) | as recomendações contra a verdade do gerador |
| [`analises/recomendacoes.sql`](analises/recomendacoes.sql) | os números das recomendações |
| [`docs/guia-tableau.md`](docs/guia-tableau.md) | passo a passo do dashboard |
| [`previa.py`](previa.py) | protótipo do dashboard em HTML |

## Limitações

- Os dados são sintéticos (projeto 01). As recomendações mostram o raciocínio; os valores não são de uma empresa real.
- As estimativas supõem que a taxa melhorada se aplica ao mesmo volume de oportunidades, sem efeito em cadeia.
- **A estimativa encolhida ainda erra +21% na mediana:** não separa o mix de negócio novo e expansão de cada vendedor.
- **O painel publicado no Tableau Public ainda mostra os produtos com os dois tipos misturados.** O guia e os CSVs já estão certos; falta remontar a planilha e publicar de novo, o que só se faz com a conta do Tableau. A imagem `docs/previa.png` também é da versão anterior.
- O motivo de perda é sorteado pelo gerador sem relação com a etapa, por isso ficou fora do dashboard.

## Tecnologias

Tableau Public, SQL (PostgreSQL / Supabase), Python, psycopg, pytest.
