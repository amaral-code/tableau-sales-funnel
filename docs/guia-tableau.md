# Guia de montagem no Tableau Public

Passo a passo para montar o dashboard a partir dos arquivos de [`dados/`](../dados). Cada gráfico traz o valor esperado com seed 42: se o seu bater, a montagem está certa.

## 1. Preparar

1. Instale o [Tableau Public](https://www.tableau.com/products/public/download) (gratuito) e entre com sua conta.
2. **Conectar → Arquivo de texto** e abra `dados/oportunidades.csv`.
3. Adicione as outras fontes, uma de cada vez, por **Dados → Nova fonte de dados → Arquivo de texto**: `funil.csv`, `itens.csv`, `pipeline_aberto.csv` e `vendas_por_mes.csv`. Ficam como fontes separadas, sem relacionamento.
4. Em cada fonte, confira os tipos: datas (`criada_em`, `fechada_em`, `mes`, `mes_previsto`) como **Data**; `ganhou`, `fechada`, `ano` e `ordem_etapa` como **Número inteiro**. Se o Tableau ler `15480.00` como texto, troque a **Localidade** da fonte para Inglês (Estados Unidos): os CSVs usam ponto como separador decimal.

## 2. Campos calculados

Na fonte `oportunidades`:

| Nome | Fórmula |
| --- | --- |
| Win rate | `SUM([ganhou]) / SUM([fechada])` |
| Ticket médio | `AVG(IF [ganhou] = 1 THEN [valor_anual] END)` |
| Ciclo médio (dias) | `AVG(IF [ganhou] = 1 THEN [ciclo_dias] END)` |
| Valor ganho | `SUM(IF [ganhou] = 1 THEN [valor_anual] END)` |

Na fonte `funil`:

| Nome | Fórmula |
| --- | --- |
| Oportunidades | `COUNTD([opportunity_id])` |
| % da primeira etapa | `[Oportunidades] / WINDOW_MAX([Oportunidades])` |
| % da etapa anterior | `[Oportunidades] / LOOKUP([Oportunidades], -1)` |

Na fonte `itens`:

| Nome | Fórmula |
| --- | --- |
| Win rate do produto | `COUNTD(IF [ganhou] = 1 THEN [opportunity_id] END) / COUNTD(IF [fechada] = 1 THEN [opportunity_id] END)` |

Uma oportunidade com três produtos aparece três vezes em `itens`, por isso a contagem é sempre `COUNTD` do id, nunca de linhas.

Na fonte `pipeline_aberto`:

| Nome | Fórmula |
| --- | --- |
| Pipeline ponderado | `SUM([valor_ponderado])` |

Formate os percentuais como **Porcentagem, 1 casa** e os valores como **Moeda (personalizada), R$, sem casas**.

## 3. Planilhas

| Planilha | Fonte | Como montar | Valor esperado (seed 42) |
| --- | --- | --- | --- |
| Indicadores | oportunidades | um texto grande por campo: Win rate, Ticket médio, Ciclo médio | 38,8% · R$ 22.782 · 49,8 dias |
| Funil | funil | `etapa` em Linhas, ordenada por `ordem_etapa` crescente; `Oportunidades` em Colunas; rótulo com `% da primeira etapa`; Marcas: Barra, centralizada | 1.894 → 1.514 → 1.185 → 877 → 699 (36,9% chegam ao fim) |
| Passagem entre etapas | funil | igual ao Funil, mas com `% da etapa anterior` em Colunas; destaque a menor barra | Proposta → Negociação é a menor: 74,0% |
| Win rate por vendedor | oportunidades | `vendedor` em Linhas, `Win rate` em Colunas, ordem decrescente; linha de referência na média | de 22,5% a 51,3%; média 38,8% |
| Win rate por produto | itens | `produto` em Linhas, `Win rate do produto` em Colunas, cor por `categoria` | Suporte Premium 43,6% no topo; NovaCRM Starter 34,2% embaixo |
| Ticket e ciclo no tempo | vendas_por_mes | `mes` (trimestre contínuo) em Colunas; `ticket_medio` e `ciclo_medio_dias` em gráficos separados (eixos diferentes não dividem o mesmo gráfico) | o ciclo oscila em torno da média geral de 49,8 dias |
| Previsão de receita | pipeline_aberto | `mes_previsto` (mês contínuo) em Colunas; `Pipeline ponderado` em Linhas, barras; cor por `etapa_atual` | R$ 1.292.285 ponderados de R$ 2.293.920 abertos |
| Vendas e previsão | vendas_por_mes | `mes` em Colunas, SUM(`valor_anual`) em Linhas, linha; **Análise → Previsão → Mostrar previsão**, 3 meses | linha subindo, com a faixa de previsão no fim |

## 4. Dashboard

Tamanho **Automático** ou 1200 × 900. Uma sugestão de disposição:

```
+-------------------------------------------------------------+
| NovaTech · Funil de vendas              [ano] [canal] [porte] |
+---------------+---------------+---------------+--------------+
|   Win rate    | Ticket médio  |  Ciclo médio  |  Pipeline    |
+---------------+---------------+---------------+--------------+
| Funil                         | Win rate por vendedor         |
|                               |                               |
+-------------------------------+-------------------------------+
| Passagem entre etapas         | Win rate por produto          |
+-------------------------------+-------------------------------+
| Previsão de receita (pipeline ponderado por mês)              |
+---------------------------------------------------------------+
```

**Filtros:** arraste `ano`, `canal` e `porte` para o dashboard e, em cada um, escolha **Aplicar a planilhas → Todas que usam fontes relacionadas**. Os nomes das colunas são iguais em todas as fontes de propósito: é isso que deixa um filtro valer para todos os gráficos.

**Cores:** uma cor só para as barras (um azul), e uma segunda cor apenas para destacar o gargalo do funil. Percentual sempre com rótulo escrito, para não depender só da cor.

## 5. Publicar

**Arquivo → Salvar no Tableau Public.** Copie o link e coloque no README, na linha "Dashboard publicado". Tire um print do dashboard inteiro, salve como `docs/dashboard.png` e ele aparece no README.
