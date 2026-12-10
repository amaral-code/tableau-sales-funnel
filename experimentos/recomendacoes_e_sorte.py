"""Quanto das recomendações do painel é sinal, e quanto é sorte ou mistura de tipos de negócio?

O gerador (projeto 01) sabe a verdade: a chance de ganhar depende só da habilidade do vendedor e de o negócio ser
novo ou expansão (expansão ganha bem mais). O produto não entra. Para cada seed, mede:

1. Vendedores: a recomendação 2 soma quanto os vendedores abaixo da média ficam abaixo dela, pela taxa observada.
   Compara com a mesma conta pela taxa verdadeira, com a taxa encolhida para a média (bayesiano empírico) e com
   o que se vê fora da amostra (escolhe na 1a metade do período, mede na 2a).
2. Produtos: diferença de win rate entre planos e complementos, no total e só em negócio novo.

    python experimentos/recomendacoes_e_sorte.py 42 1 2 ...    # grava resultados/recomendacoes_e_sorte.csv
"""
import csv
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from novatech.config import Config
from novatech.generate import generate

RAIZ = Path(__file__).resolve().parents[1]
PLANOS = {"NovaCRM Starter", "NovaCRM Pro", "NovaCRM Enterprise"}


def encolher(gan: pd.Series, fech: pd.Series) -> pd.Series:
    """Bayesiano empírico: puxa cada taxa para a média do time, mais forte quando o vendedor fechou pouco."""
    p = gan.sum() / fech.sum()
    taxa = gan / fech
    ruido = p * (1 - p) / fech
    tau2 = max(taxa.var(ddof=1) - ruido.mean(), 0.0)
    return p + (taxa - p) * tau2 / (tau2 + ruido)


def medir(seed: int) -> dict:
    b = generate(Config(seed=seed))
    o, reps = b["opportunities"], b["sales_reps"].set_index("rep_id")["skill"]
    f = o[o["closed_date"].notna()].copy()
    f["ganhou"] = (f["stage"] == "Fechada Ganha").astype(int)
    f["p"] = 1 / (1 + np.exp(-(np.where(f["type"] == "expansao", 0.45, -0.35) + f["rep_id"].map(reps))))
    g = f.groupby("rep_id").agg(gan=("ganhou", "sum"), fech=("ganhou", "size"), esp=("p", "sum"))
    media = g.gan.sum() / g.fech.sum()
    ab = g[g.gan / g.fech < media]
    enc = encolher(g.gan, g.fech)[ab.index]
    corte = f["closed_date"].median()
    a, d = f[f["closed_date"] <= corte], f[f["closed_date"] > corte]
    ta = a.groupby("rep_id")["ganhou"].mean()
    escolhidos = ta[ta < a["ganhou"].mean()].index
    x = d[d["rep_id"].isin(escolhidos)]

    itens = b["opportunity_line_items"].merge(b["products"][["product_id", "name"]], on="product_id")
    itens = itens.merge(f[["opportunity_id", "type", "ganhou"]], on="opportunity_id")
    itens["plano"] = itens["name"].isin(PLANOS)

    def dif(df):
        return round(100 * (df.loc[~df.plano, "ganhou"].mean() - df.loc[df.plano, "ganhou"].mean()), 1)

    return {
        "seed": seed,
        "vendedores_ingenuo": round(float((media * ab.fech - ab.gan).sum()), 1),
        "vendedores_encolhido": round(float(((media - enc) * ab.fech).sum()), 1),
        "vendedores_verdade": round(float((media * ab.fech - ab.esp).sum()), 1),
        "fora_da_amostra_metade1": round(float(a["ganhou"].mean() * a["rep_id"].isin(escolhidos).sum()
                                               - a.loc[a["rep_id"].isin(escolhidos), "ganhou"].sum()), 1),
        "fora_da_amostra_metade2": round(float(d["ganhou"].mean() * len(x) - x["ganhou"].sum()), 1),
        "complementos_menos_planos_pp_total": dif(itens),
        "complementos_menos_planos_pp_so_novo": dif(itens[itens["type"] == "novo_negocio"]),
    }


def main(seeds: list[int]) -> None:
    linhas = [medir(s) for s in seeds]
    for x in linhas:
        print(x, flush=True)
    (RAIZ / "resultados").mkdir(exist_ok=True)
    with open(RAIZ / "resultados" / "recomendacoes_e_sorte.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(linhas[0]))
        w.writeheader()
        w.writerows(linhas)
    df = pd.DataFrame(linhas)
    for c in ("vendedores_ingenuo", "vendedores_encolhido"):
        erro = 100 * (df[c] / df["vendedores_verdade"] - 1)
        print(f"{c}: erro contra a verdade, mediana {erro.median():+.0f}%, de {erro.min():+.0f}% a {erro.max():+.0f}%")


if __name__ == "__main__":
    main([int(x) for x in sys.argv[1:]] or [42])
