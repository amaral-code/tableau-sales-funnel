# Guia de montagem no Tableau Public

Como o [dashboard publicado](https://public.tableau.com/app/profile/miguel.amaral4501/viz/NovaTechFunildevendas/Paineldevendas) foi montado, a partir dos arquivos de [`dados/`](../dados). Cada planilha traz o valor esperado com seed 42: se o seu bater, a montagem está certa.

Feito no Tableau Public pelo navegador (Criar → Visualização), sem instalar nada.

## 1. Uma fonte só, com relacionamentos

No site, criar uma fonte de dados nova para cada arquivo **quebra as anteriores** ("Houve um problema ao conectar à fonte de dados"). O que funciona é uma fonte só, com os arquivos relacionados pela oportunidade:

1. Carregue `oportunidades.csv` (Arquivos → Carregar do computador).
2. No **"+" ao lado de Conexões**, carregue `funil.csv`, `itens.csv` e `pipeline_aberto.csv`.
3. Arraste cada um para perto do quadro `oportunidades.csv` e, no relacionamento, escolha **Opportunity Id = Opportunity Id** dos dois lados.

```
                    ┌── funil.csv
oportunidades.csv ──┼── itens.csv
                    └── pipeline_aberto.csv
```

Relacionamento, e não junção: cada tabela mantém o próprio nível de detalhe. O funil continua com uma linha por oportunidade em cada etapa e os itens com uma linha por produto, sem duplicar o valor das oportunidades. `vendas_por_mes.csv` não é necessário no dashboard; ele alimenta só a [prévia em HTML](previa.html).

Os CSVs usam ponto como separador decimal. No site em português eles foram lidos certo; se `valor_anual` aparecer como texto, troque a localidade da fonte para Inglês (Estados Unidos).

## 2. Campos calculados

Campos com o mesmo nome em mais de uma tabela ganham o nome da tabela entre parênteses, como `Ganhou (Itens.Csv)`. Os de `oportunidades` ficam sem parênteses.

| Nome | Fórmula | Formato |
| --- | --- | --- |
| Win rate | `SUM([Ganhou]) / SUM([Fechada])` | Porcentagem, 1 casa |
| Ticket médio | `AVG(IF [Ganhou] = 1 THEN [Valor Anual] END)` | Moeda, 0 casas, prefixo `R$ ` |
| Ciclo médio | `AVG(IF [Ganhou] = 1 THEN [Ciclo Dias] END)` | Número, 1 casa, sufixo ` dias` |
| Win rate do produto | `COUNTD(IF [Ganhou (Itens.Csv)] = 1 THEN [Opportunity Id (Itens.Csv)] END) / COUNTD(IF [Fechada (Itens.Csv)] = 1 THEN [Opportunity Id (Itens.Csv)] END)` | Porcentagem, 1 casa |

O formato fica em **botão direito no campo → Propriedades padrão → Formato de número**, e vale em todas as planilhas. No win rate do produto, `COUNTD` conta cada oportunidade uma vez: sem ele, uma venda com três produtos contaria três vezes.

## 3. Planilhas

| Planilha | Como montar | Valor esperado (seed 42) |
| --- | --- | --- |
| **Funil** | `Etapa` em Linhas; `funil.csv (Contagem)` em Colunas; Classificar `Etapa` por campo `Ordem Etapa`, mínimo, crescente; rótulos ligados; eixo renomeado para "Oportunidades" | 1.894 → 1.514 → 1.185 → 877 → 699 |
| **Indicadores** | dois cliques em Win rate, Ticket médio e Ciclo médio (o Tableau monta Nomes e Valores de medida); `Nomes de medida` em Colunas; marca Texto, fonte 24 em negrito; Ajustar em Largura inteira | 49,8 dias · R$ 22.782 · 38,8% |
| **Vendedores** | `Vendedor` em Linhas; `Win rate` em Colunas; classificação decrescente; rótulos; Analytics → Linha de referência na Tabela, cálculo **Total** | de 51,3% (Helena da Mota) a 22,5% (Pietra Rezende); linha em 38,8% |
| **Produtos** | `Produto` em Linhas; `Win rate do produto` em Colunas; decrescente; rótulos; `Categoria` em Cor; `Tipo (Itens.Csv)` em Filtros, só `novo_negocio` | de 40,8% (Assistente IA) a 34,2% (NovaCRM Starter) |
| **Previsão** | `Mes Previsto` como Mês com ano, **discreto**, em Colunas; `Valor Ponderado` em Linhas; marca Barra; `Etapa Atual (Pipeline...)` em Cor; rótulos | dez 2026 R$ 493.299 e jan 2027 R$ 798.986 (total R$ 1.292.285) |

Dois cuidados que mudam o número:

- **Produtos só em negócio novo.** Sem o filtro, os complementos parecem vender 5,2 pontos a mais que os planos. É a expansão: ganha 59,8% (contra 35,8% do negócio novo) e só vende complemento. No mesmo tipo de negócio, a diferença cai para 1,9 ponto, dentro do ruído.
- **Linha de referência com cálculo Total, e não Média.** A média simples dos 15 vendedores dá 38,6%; o total recalcula o win rate do time, 38,8%.
- **Mês com ano e discreto.** O "Mês" da lista de cima junta dezembro de todos os anos e põe janeiro antes de dezembro; o da lista de baixo mantém o ano.

## 4. Painel

Painel novo, tamanho **Automático**, título "NovaTech · Funil de vendas". Disposição usada:

```
┌─ Funil ─────┬─ Vendedores ─┬─ Indicadores ──────┬─ legendas ─┐
├─ Produtos ──┘              ├─ Previsão ─────────┤            │
```

Para mover uma planilha no painel, clique nela e arraste pela alça cinza do topo; a sombra mostra onde ela cai. Antes de publicar, clique num espaço vazio para tirar qualquer marca selecionada: a seleção vai junto para a versão publicada.

## 5. Publicar

**Publicar como**, com "Mostrar planilhas como guias" marcado. Depois disso, **Publicar** só atualiza a mesma pasta. No site, só o que é publicado fica salvo.
