-- Uma linha por oportunidade fechada ou aberta, para win rate, ciclo e
-- ticket médio por vendedor e por produto. Vem da view do projeto 09.
SELECT
    o.opportunity_id,
    o.tipo,
    o.etapa_atual,
    o.criada_em,
    extract(year FROM o.criada_em)::int AS ano,
    o.fechada_em,
    o.valor_anual,
    o.motivo_da_perda,
    o.ciclo_dias,
    o.vendedor,
    o.regiao,
    o.porte,
    o.setor,
    o.canal,
    o.ganhou::int                AS ganhou,   -- 1 e 0: o Tableau soma e tira média
    (o.fechada_em IS NOT NULL)::int AS fechada
FROM novatech.vw_oportunidades AS o
ORDER BY o.opportunity_id;
