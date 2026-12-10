# Runbook

## Atualizar o painel

```bash
python exportar.py      # 5 CSVs em dados/, a partir das views do projeto 09
pytest                  # os CSVs batem com o SQL e com o README
python previa.py        # docs/previa.html
```

Depois, no Tableau Public: atualize a fonte de dados para ler os CSVs novos e salve no Tableau Public de novo. O painel
publicado não se atualiza sozinho.

## Um teste dos CSVs falhou

- `test_funil_so_afunila...`: uma etapa tem mais oportunidades que a anterior. A view `vw_oportunidades` do 09 mudou.
- `test_indicadores_do_guia` ou os extremos por produto e vendedor: o número mudou. Atualize o guia e o README junto,
  ou descubra por que o dado mudou; não mude o teste sozinho.
- `test_recomendacao_dos_vendedores_desconta_a_sorte`: a fórmula em `analises/recomendacoes.sql` e a do teste têm de
  ser a mesma.

## Alguém leu o painel e quer agir

| Pergunta | Cuidado |
| --- | --- |
| "Vamos treinar os piores vendedores" | o ranking cru mistura habilidade e sorte. Use a estimativa encolhida, e confira na metade seguinte do período antes de prometer número |
| "O plano Starter vende pior, vamos mexer nele" | compare só dentro do mesmo tipo de negócio (filtro `Tipo`). No gerador, o produto não muda a chance de ganhar |
| "O gargalo é Proposta → Negociação" | é um padrão programado no gerador: a etapa em que um negócio perdido para é sorteada com pesos fixos. Em dado real, confira se ele se repete no período seguinte |

## Conexão

`exportar.py` lê as variáveis `PG*`; as do ambiente valem mais que as do `.env`. Para testar sem o Supabase, carregue o
projeto 09 num PostgreSQL local e aponte as variáveis para ele, com `PGSSLMODE=disable`.
