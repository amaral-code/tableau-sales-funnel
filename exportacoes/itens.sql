-- Uma linha por produto em cada oportunidade, para o win rate por produto.
-- Uma oportunidade com 3 produtos aparece 3 vezes: no Tableau, conte
-- COUNTD(opportunity_id), nunca o número de linhas.
-- O tipo do negócio vai junto: expansão ganha bem mais que negócio novo e só vende complementos. Sem separar
-- por tipo, o win rate por produto mostra a mistura de tipos, não o produto.
SELECT
    li.opportunity_id,
    p.name                                         AS produto,
    p.category                                     AS categoria,
    li.monthly_price                               AS preco_mensal,
    li.discount                                    AS desconto,
    o.tipo,
    o.ganhou::int                                  AS ganhou,
    (o.fechada_em IS NOT NULL)::int                AS fechada,
    o.vendedor,
    o.canal,
    o.porte,
    extract(year FROM o.criada_em)::int            AS ano
FROM novatech.opportunity_line_items AS li
JOIN novatech.products AS p ON p.product_id = li.product_id
JOIN novatech.vw_oportunidades AS o ON o.opportunity_id = li.opportunity_id
ORDER BY li.opportunity_id, p.name;
