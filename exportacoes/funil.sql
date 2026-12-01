-- Formato longo do funil: uma linha por oportunidade em cada etapa que ela
-- alcançou. É o formato que o Tableau precisa para desenhar o funil com
-- COUNTD(opportunity_id) por etapa, e que deixa filtrar por vendedor,
-- canal, porte e ano sem recalcular nada.
-- Técnica: CROSS JOIN LATERAL com VALUES para transformar colunas em linhas.
SELECT
    o.opportunity_id,
    e.ordem                                AS ordem_etapa,
    e.etapa,
    o.tipo,
    o.vendedor,
    o.regiao,
    o.canal,
    o.porte,
    o.setor,
    extract(year FROM o.criada_em)::int    AS ano,
    o.valor_anual
FROM novatech.vw_oportunidades AS o
CROSS JOIN LATERAL (
    VALUES (1, 'Qualificação',  o.chegou_qualificacao),
           (2, 'Descoberta',    o.chegou_descoberta),
           (3, 'Proposta',      o.chegou_proposta),
           (4, 'Negociação',    o.chegou_negociacao),
           (5, 'Fechada Ganha', o.ganhou)
) AS e (ordem, etapa, chegou)
WHERE e.chegou
ORDER BY o.opportunity_id, e.ordem;
