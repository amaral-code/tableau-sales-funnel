-- Série mensal de vendas ganhas, para a linha do tempo e para a previsão
-- nativa do Tableau (que precisa de uma linha por período).
SELECT
    date_trunc('month', fechada_em)::date        AS mes,
    tipo,
    COUNT(*)                                     AS vendas,
    SUM(valor_anual)                             AS valor_anual,
    ROUND(AVG(valor_anual), 2)                   AS ticket_medio,
    ROUND(AVG(ciclo_dias), 1)                    AS ciclo_medio_dias
FROM novatech.vw_oportunidades
WHERE ganhou
GROUP BY 1, 2
ORDER BY 1, 2;
