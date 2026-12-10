[Português](README.md)

[![CI](https://github.com/amaral-code/tableau-sales-funnel/actions/workflows/ci.yml/badge.svg)](https://github.com/amaral-code/tableau-sales-funnel/actions/workflows/ci.yml) [![Release](https://github.com/amaral-code/tableau-sales-funnel/actions/workflows/release.yml/badge.svg)](https://github.com/amaral-code/tableau-sales-funnel/actions/workflows/release.yml) [![Versão](https://img.shields.io/github/v/release/amaral-code/tableau-sales-funnel)](https://github.com/amaral-code/tableau-sales-funnel/releases)

# Sales Funnel in Tableau

Sales funnel dashboard for NovaTech, a fictional B2B SaaS: stage conversion, win rate by rep and by product, sales cycle, average deal size and revenue forecast, with three business recommendations computed from the data. Labels and data are in Brazilian Portuguese.

**Published dashboard:** [NovaTech · Sales funnel on Tableau Public](https://public.tableau.com/app/profile/miguel.amaral4501/viz/NovaTechFunildevendas/Paineldevendas)

[![Tableau Public dashboard: KPIs, funnel, win rate by rep and by product, revenue forecast](docs/dashboard.png)](https://public.tableau.com/app/profile/miguel.amaral4501/viz/NovaTechFunildevendas/Paineldevendas)

## Explain it in 1 minute

1. **Problem:** the sales manager needs one screen showing where the funnel loses deals, who sells best and what revenue is coming.
2. **Decision:** Tableau Public reading CSVs exported by SQL from project 09's views, versioned in git; an HTML prototype first. Alternatives and costs in [docs/decisoes.md](docs/decisoes.md).
3. **Engineering:** one data source with relationships (each table at its own grain), `COUNTD` so a deal is never counted twice, 10 tests checking the CSVs against the SQL and the README, recommendations computed in SQL.
4. **Proof:** the dashboard numbers match project 09; the recommendations were measured against the generator's ground truth over 11 seeds.
5. **What went wrong:** two readings of the dashboard were wrong. The rep coaching recommendation promised **62 deals**; the truth is **36**, because part of being below average is bad luck. And "plans sell worse" was expansion deals, which win more and only sell add-ons.

## Where it fits

```mermaid
flowchart LR
    G["01 generator"] --> S["09 SQL<br/>vw_* views"]
    S -->|"exportar.py"| C["dados/*.csv"]
    C --> T["10 this dashboard<br/>Tableau Public"]
    C --> P["HTML preview"]
```

## What ran where

| Piece | Tool | Where | Why |
| --- | --- | --- | --- |
| Data | project 09 views | Supabase; local PostgreSQL for testing | one source for SQL and dashboard |
| Export | SQL and `COPY` | local | 5 CSVs in 0.4 s |
| Dashboard | Tableau Public | Tableau cloud | free and public |
| Prototype | dependency-free Python, HTML | local | validate before building |
| Tests | pytest on the CSVs | CI | 10 tests, no database |
| Recommendations vs luck | `experimentos/`, pandas and the generator | local | 11 seeds against the truth |

## Problem

The sales manager needs one screen showing where the funnel loses deals, who sells best and how much will come in over the next months. The answers exist in SQL ([project 09](https://github.com/amaral-code/sql-revops-analytics)), but a query is not a meeting tool.

## Solution

```
generator (project 01) → Supabase + views (project 09) → exportar.py → dados/*.csv → Tableau Public
```

Tableau Public cannot connect to a database, only to files. So:

1. Project 09 views already deliver one row per opportunity, with one column per stage reached.
2. Five queries in [`exportacoes/`](exportacoes) shape the data for each chart. The funnel, for example, is exported in long format with `CROSS JOIN LATERAL`: one row per opportunity per stage.
3. [`exportar.py`](exportar.py) runs the queries with `COPY` and writes the CSVs to [`dados/`](dados), which are versioned: whoever opens the dashboard has exactly the data it was built with.
4. In Tableau, a single data source: `oportunidades` related to `funil`, `itens` and `pipeline_aberto` by opportunity, with 4 calculated fields and 5 sheets. The [build guide](docs/guia-tableau.md) (Portuguese) records every step and the value each chart should show.
5. Before Tableau, the layout was validated in an [HTML prototype](docs/previa.html) built by `python previa.py`, with the same numbers ([image](docs/previa.png)).

## Results (seed 42)

| Metric | Value |
| --- | --- |
| Opportunities | 1,894, of which 699 won (36.9% of the funnel) |
| Win rate (won ÷ closed) | 38.8% |
| Average annual deal | R$ 22,782 |
| Average sales cycle | 49.8 days |
| Open pipeline | R$ 2,293,920, or R$ 1,292,285 weighted by win probability |
| Win rate by rep | from 22.5% to 51.3% |
| Win rate by product, new business | from 34.2% (NovaCRM Starter) to 40.8% (AI Assistant), no split between plans and add-ons |
| New business vs expansion | 35.8% against 59.8%: deal type matters more than product |

## 3 recommendations

Computed in [`analises/recomendacoes.sql`](analises/recomendacoes.sql), using only rates that already happened in the data.

1. **Fix the Proposal to Negotiation bottleneck.** It is the worst stage transition: 74.0% move on, against 79.9% in the best one. Matching them would bring **56 more deals, about R$ 1.28 million in annual value**. Action: review the proposal template and call within 48 hours of sending it.
2. **Coach the reps below average.** Together they win 32.1% of what they close, against 38.8% for the team. Part of that is bad luck, which cannot be coached: with each rate shrunk toward the average, reaching it would bring **44 more deals, about R$ 965 thousand** (the raw calculation said 62 and R$ 1.36 million). Action: pair them with the top three and review lost deals weekly; check next quarter who is still below before setting targets.
3. **Fill the pipeline before next quarter.** Coverage is 1.62x quarterly won value, below the 3x rule of thumb. The gap is **R$ 1.96 million in open opportunities**. Action: focus marketing on referrals, the channel with the lowest cost per customer (R$ 351, query 22 in project 09).

## Recommendation vs ground truth

The generator knows each rep's true win probability, so each estimate's error can be measured ([experiment](experimentos/recomendacoes_e_sorte.py), [11 seeds](resultados/recomendacoes_e_sorte.csv)):

| Recommendation 2 estimate | Seed 42 | Error vs truth, median of 11 seeds |
| --- | ---: | ---: |
| raw rate per rep (before) | 62 deals | +60% (+24% to +138%) |
| rate shrunk toward the average (now) | 44 deals | +21% (-13% to +73%) |
| generator truth | 36 deals | — |

Without knowing the truth, luck shows out of sample: picking the below-average reps in the first half of the period, their gap falls from 42.5 deals to 19.3 in the second half.

Same for products: overall, add-ons win 5.2 points more than plans; within new business only, 1.9. In the generator, product does not affect the win probability at all.

## Failures and findings

| What happened | How it showed | What changed |
| --- | --- | --- |
| Coaching recommendation promised 62 deals; truth is 36 | experiment against the generator, Dec 10 | rate shrunk toward the average: 44 |
| "Plans sell worse" was new business mixed with expansion | same experiment | `tipo` column in items; dashboard and preview use new business only |

## How to reproduce

```bash
pip install -r requirements.txt
copy .env.example .env          # same connection as project 09
python exportar.py              # 5 CSVs in dados/
pytest                          # checks the CSVs
```

Then follow the [build guide](docs/guia-tableau.md) in Tableau Public.

## Limitations

- The data is synthetic (project 01). The recommendations show the reasoning; the values are not from a real company.
- Estimates assume the improved rate applies to the same opportunity volume, with no knock-on effects.
- **The shrunk estimate still errs +21% at the median:** it does not separate each rep's mix of new business and expansion.
- **The published Tableau Public dashboard still shows products with both deal types mixed.** The guide and CSVs are fixed; the sheet must be rebuilt and republished from the Tableau account. `docs/previa.png` is also from the previous version.
- Loss reasons are drawn at random by the generator, regardless of stage, so they were left out of the dashboard.

## Stack

Tableau Public, SQL (PostgreSQL / Supabase), Python, psycopg, pytest.
