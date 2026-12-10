"""Testes dos CSVs que o Tableau lê.

Rodam só sobre os arquivos de dados/, sem banco: conferem que o dashboard
vai mostrar os mesmos números que o projeto 09 respondeu em SQL, e que
as recomendações do README saem desses dados.
"""

import csv
from collections import defaultdict
from pathlib import Path

import pytest

DADOS = Path(__file__).parents[1] / "dados"


def ler(nome: str) -> list[dict]:
    with (DADOS / f"{nome}.csv").open(encoding="utf-8", newline="") as arquivo:
        return list(csv.DictReader(arquivo))


@pytest.fixture(scope="module")
def oportunidades():
    return ler("oportunidades")


def test_cinco_arquivos_com_dados():
    nomes = sorted(p.stem for p in DADOS.glob("*.csv"))
    assert nomes == ["funil", "itens", "oportunidades", "pipeline_aberto", "vendas_por_mes"]
    for nome in nomes:
        assert ler(nome), nome


def test_funil_so_afunila_e_bate_com_o_projeto_09():
    por_etapa = defaultdict(set)
    for linha in ler("funil"):
        por_etapa[int(linha["ordem_etapa"])].add(linha["opportunity_id"])
    contagem = [len(por_etapa[i]) for i in range(1, 6)]
    assert contagem == [1894, 1514, 1185, 877, 699]
    # quem chegou a uma etapa passou por todas as anteriores
    for i in range(2, 6):
        assert por_etapa[i] <= por_etapa[i - 1]


def test_indicadores_do_guia(oportunidades):
    fechadas = [o for o in oportunidades if o["fechada"] == "1"]
    ganhas = [o for o in oportunidades if o["ganhou"] == "1"]
    assert round(100 * len(ganhas) / len(fechadas), 1) == 38.8
    assert round(sum(float(o["valor_anual"]) for o in ganhas) / len(ganhas)) == 22782
    assert round(sum(int(o["ciclo_dias"]) for o in ganhas) / len(ganhas), 1) == 49.8


def test_ganhou_e_fechada_sao_numeros_para_o_tableau(oportunidades):
    for nome in ("oportunidades", "itens"):
        for linha in ler(nome):
            assert linha["ganhou"] in {"0", "1"} and linha["fechada"] in {"0", "1"}
            assert not (linha["ganhou"] == "1" and linha["fechada"] == "0")


def test_pipeline_ponderado_bate_com_a_consulta_08():
    linhas = ler("pipeline_aberto")
    assert len(linhas) == 94
    assert round(sum(float(p["valor_anual"]) for p in linhas)) == 2293920
    assert round(sum(float(p["valor_ponderado"]) for p in linhas)) == 1292285
    for p in linhas:
        assert 0 < float(p["chance_de_ganhar"]) < 1


def test_win_rate_por_produto_nos_extremos_do_readme():
    fechadas, ganhas = defaultdict(set), defaultdict(set)
    for item in ler("itens"):
        if item["fechada"] == "1":
            fechadas[item["produto"]].add(item["opportunity_id"])
        if item["ganhou"] == "1":
            ganhas[item["produto"]].add(item["opportunity_id"])
    taxa = {p: round(100 * len(ganhas[p]) / len(fechadas[p]), 1) for p in fechadas}
    assert max(taxa, key=taxa.get) == "Suporte Premium" and taxa["Suporte Premium"] == 43.6
    assert min(taxa, key=taxa.get) == "NovaCRM Starter" and taxa["NovaCRM Starter"] == 34.2


def test_recomendacao_de_treino_de_vendedores(oportunidades):
    """Refaz em Python o segundo bloco de analises/recomendacoes.sql."""
    por_vendedor = defaultdict(lambda: {"fechadas": 0, "ganhas": 0, "valor": 0.0})
    for o in oportunidades:
        v = por_vendedor[o["vendedor"]]
        v["fechadas"] += o["fechada"] == "1"
        if o["ganhou"] == "1":
            v["ganhas"] += 1
            v["valor"] += float(o["valor_anual"])
    media = sum(v["ganhas"] for v in por_vendedor.values()) / sum(v["fechadas"] for v in por_vendedor.values())
    abaixo = [v for v in por_vendedor.values() if v["ganhas"] / v["fechadas"] < media]
    vendas = sum(media * v["fechadas"] - v["ganhas"] for v in abaixo)
    valor = sum((media * v["fechadas"] - v["ganhas"]) * v["valor"] / v["ganhas"] for v in abaixo)
    assert round(vendas) == 62
    assert round(valor) == 1359801


def test_previa_mostra_os_numeros_do_guia():
    import sys
    sys.path.insert(0, str(DADOS.parent))
    from previa import montar
    html = montar()
    for esperado in ("38,8%", "R$ 22.782", "49,8 dias", "R$ 1.292.285", "Proposta → Negociação", "74,0%"):
        assert esperado in html, esperado
    assert html.count("<svg") == 6


def _win_rate(itens, filtro):
    fechadas, ganhas = defaultdict(set), defaultdict(set)
    for item in itens:
        if item["fechada"] == "1" and filtro(item):
            fechadas[item["categoria"] == "plataforma"].add(item["opportunity_id"])
            if item["ganhou"] == "1":
                ganhas[item["categoria"] == "plataforma"].add(item["opportunity_id"])
    return {plano: len(ganhas[plano]) / len(fechadas[plano]) for plano in fechadas}


def test_produto_nao_muda_o_win_rate_quando_o_tipo_e_o_mesmo():
    # no total, complementos parecem vender mais que planos; é a expansão, que ganha mais e só vende complemento
    itens = ler("itens")
    total = _win_rate(itens, lambda i: True)
    novo = _win_rate(itens, lambda i: i["tipo"] == "novo_negocio")
    assert total[False] - total[True] > 0.04
    assert abs(novo[False] - novo[True]) < 0.03


def test_recomendacao_dos_vendedores_desconta_a_sorte():
    # o mesmo cálculo de analises/recomendacoes.sql, bloco 2, sobre o CSV do painel
    ops = [o for o in ler("oportunidades") if o["fechada"] == "1"]
    fech, gan = defaultdict(int), defaultdict(int)
    for o in ops:
        fech[o["vendedor"]] += 1
        gan[o["vendedor"]] += int(o["ganhou"])
    p = sum(gan.values()) / sum(fech.values())
    taxa = {v: gan[v] / fech[v] for v in fech}
    media_taxa = sum(taxa.values()) / len(taxa)
    var = sum((t - media_taxa) ** 2 for t in taxa.values()) / (len(taxa) - 1)
    entre = max(var - sum(p * (1 - p) / n for n in fech.values()) / len(fech), 0)
    abaixo = [v for v in fech if taxa[v] < p]
    ingenuo = sum(p * fech[v] - gan[v] for v in abaixo)
    encolhido = sum((p - (p + (taxa[v] - p) * entre / (entre + p * (1 - p) / fech[v]))) * fech[v] for v in abaixo)
    # 62 com a taxa crua; 44 encolhida, perto dos 36 que o gerador diz ser verdade
    assert round(ingenuo) == 62 and round(encolhido) == 44
