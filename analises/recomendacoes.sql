-- Os números por trás das 3 recomendações do README. Cada bloco estima
-- quanto valor anual a mais viria de uma mudança, usando só taxas que
-- já aconteceram nos dados, sem supor melhora maior que a observada.

-- 1. Gargalo do funil: quanto valeria levar a passagem Proposta -> Negociação
--    ao nível da melhor passagem entre etapas abertas.
WITH etapas AS (
    SELECT
        COUNT(*) FILTER (WHERE chegou_qualificacao) AS qualificacao,
        COUNT(*) FILTER (WHERE chegou_descoberta)   AS descoberta,
        COUNT(*) FILTER (WHERE chegou_proposta)     AS proposta,
        COUNT(*) FILTER (WHERE chegou_negociacao)   AS negociacao,
        COUNT(*) FILTER (WHERE ganhou)              AS ganhas,
        AVG(valor_anual) FILTER (WHERE ganhou)      AS ticket
    FROM novatech.vw_oportunidades
),
passagens AS (
    SELECT
        e.*,
        1.0 * negociacao / proposta                                 AS proposta_para_negociacao,
        GREATEST(1.0 * descoberta / qualificacao, 1.0 * ganhas / negociacao) AS melhor_passagem
    FROM etapas AS e
)
SELECT
    'gargalo Proposta -> Negociação'                                       AS recomendacao,
    ROUND(100 * proposta_para_negociacao, 1)                               AS taxa_atual_pct,
    ROUND(100 * melhor_passagem, 1)                                        AS taxa_alvo_pct,
    ROUND(proposta * (melhor_passagem - proposta_para_negociacao) * ganhas / negociacao) AS vendas_a_mais,
    ROUND(proposta * (melhor_passagem - proposta_para_negociacao) * ganhas / negociacao * ticket) AS valor_anual_a_mais
FROM passagens

UNION ALL

-- 2. Treino de vendedores: quanto valeria levar cada vendedor abaixo da
--    média do time até a média, com o ticket médio dele.
--    A taxa de cada vendedor é encolhida para a média (bayesiano empírico): parte de quem fica abaixo
--    teve azar, e a sorte não se treina. Com a taxa crua, a conta prometia 62 vendas; o gerador, que
--    sabe a verdade, diz 36. Encolhida, dá 44. Em 11 seeds, o erro mediano cai de +60% para +21%.
SELECT
    'vendedores abaixo da média do time chegando à média',
    ROUND(100 * SUM(ganhas) FILTER (WHERE abaixo) / SUM(fechadas) FILTER (WHERE abaixo), 1),
    ROUND(100 * MAX(media_time), 1),
    ROUND(SUM((media_time - encolhida) * fechadas) FILTER (WHERE abaixo)),
    ROUND(SUM((media_time - encolhida) * fechadas * ticket) FILTER (WHERE abaixo))
FROM (
    SELECT
        *,
        -- peso do próprio vendedor: variância entre vendedores que não é ruído, sobre ela mais o ruído dele
        media_time + (taxa - media_time) * entre / (entre + media_time * (1 - media_time) / fechadas) AS encolhida
    FROM (
        SELECT
            *,
            GREATEST(VAR_SAMP(taxa) OVER () - AVG(media_time * (1 - media_time) / fechadas) OVER (), 0) AS entre
        FROM (
            SELECT
                vendedor,
                COUNT(*) FILTER (WHERE fechada_em IS NOT NULL)                          AS fechadas,
                COUNT(*) FILTER (WHERE ganhou)                                          AS ganhas,
                AVG(valor_anual) FILTER (WHERE ganhou)                                  AS ticket,
                1.0 * COUNT(*) FILTER (WHERE ganhou) / COUNT(*) FILTER (WHERE fechada_em IS NOT NULL) AS taxa,
                SUM(COUNT(*) FILTER (WHERE ganhou)) OVER ()
                  / SUM(COUNT(*) FILTER (WHERE fechada_em IS NOT NULL)) OVER ()         AS media_time
            FROM novatech.vw_oportunidades
            GROUP BY vendedor
        ) AS cru
    ) AS com_variancia
) AS por_vendedor
CROSS JOIN LATERAL (SELECT taxa < media_time AS abaixo) AS a

UNION ALL

-- 3. Cobertura de pipeline: quanto falta em pipeline aberto para chegar a
--    3 vezes o valor ganho por trimestre (média dos últimos 12 meses).
SELECT
    'pipeline até 3x o ganho trimestral',
    ROUND(aberto / trimestral, 2),
    3,
    NULL,
    ROUND(3 * trimestral - aberto)
FROM (
    SELECT
        SUM(valor_anual) FILTER (WHERE fechada_em IS NULL)                      AS aberto,
        SUM(valor_anual) FILTER (WHERE ganhou AND fechada_em > DATE '2026-11-30' - INTERVAL '12 months') / 4 AS trimestral
    FROM novatech.vw_oportunidades
) AS cobertura;
