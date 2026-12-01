-- Previsão de receita: cada oportunidade aberta com a chance histórica de
-- ganhar a partir da etapa em que está (mesma regra da consulta 08 do
-- projeto 09) e o mês previsto pelo vendedor.
-- Somar valor_ponderado por mês dá a previsão que o dashboard mostra.
WITH chance AS (
    SELECT h.stage AS etapa, AVG((o.stage = 'Fechada Ganha')::int) AS chance
    FROM novatech.opportunity_stage_history AS h
    JOIN novatech.opportunities AS o USING (opportunity_id)
    WHERE o.closed_date IS NOT NULL
    GROUP BY h.stage
)
SELECT
    o.opportunity_id,
    v.etapa_atual,
    v.vendedor,
    v.canal,
    v.porte,
    o.expected_close_date                                  AS previsao_de_fechamento,
    date_trunc('month', o.expected_close_date)::date       AS mes_previsto,
    o.amount                                               AS valor_anual,
    ROUND(c.chance, 4)                                     AS chance_de_ganhar,
    ROUND(o.amount * c.chance, 2)                          AS valor_ponderado
FROM novatech.opportunities AS o
JOIN novatech.vw_oportunidades AS v USING (opportunity_id)
JOIN chance AS c ON c.etapa = o.stage
WHERE o.closed_date IS NULL
ORDER BY o.expected_close_date, o.opportunity_id;
