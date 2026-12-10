"""Prévia do dashboard em HTML, a partir dos mesmos CSVs que o Tableau lê.

    python previa.py      # grava docs/previa.html

É o desenho do dashboard antes do Tableau: mesma disposição, mesmos
números do guia. Só biblioteca padrão do Python, sem internet.
"""

import csv
from collections import defaultdict
from html import escape
from pathlib import Path

RAIZ = Path(__file__).parent
DADOS = RAIZ / "dados"
ETAPAS = ["Qualificação", "Descoberta", "Proposta", "Negociação", "Fechada Ganha"]
MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]


def ler(nome):
    with (DADOS / f"{nome}.csv").open(encoding="utf-8", newline="") as arquivo:
        return list(csv.DictReader(arquivo))


def num(v, casas=0):
    return f"{v:,.{casas}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def curto(v):
    """Rótulo de coluna: 8 barras lado a lado não comportam o valor inteiro."""
    return f"R$ {num(v / 1e6, 2)} mi" if v >= 1e6 else f"R$ {num(v / 1e3)} mil"


def pct(v):
    return f"{num(100 * v, 1)}%"


def brl(v):
    return f"R$ {num(v)}"


def indicadores():
    op = ler("oportunidades")
    fechadas = [o for o in op if o["fechada"] == "1"]
    ganhas = [o for o in op if o["ganhou"] == "1"]
    pipe = ler("pipeline_aberto")

    funil = defaultdict(set)
    for linha in ler("funil"):
        funil[linha["etapa"]].add(linha["opportunity_id"])

    por_vendedor = defaultdict(lambda: [0, 0])
    for o in fechadas:
        por_vendedor[o["vendedor"]][0] += 1
        por_vendedor[o["vendedor"]][1] += o["ganhou"] == "1"

    produto_f, produto_g = defaultdict(set), defaultdict(set)
    for item in ler("itens"):
        # só negócio novo: a expansão ganha bem mais e só vende complementos, e misturar os dois
        # fazia os planos parecerem vender pior
        if item["tipo"] != "novo_negocio":
            continue
        if item["fechada"] == "1":
            produto_f[item["produto"]].add(item["opportunity_id"])
        if item["ganhou"] == "1":
            produto_g[item["produto"]].add(item["opportunity_id"])

    previsao = defaultdict(float)
    for p in pipe:
        previsao[p["mes_previsto"][:7]] += float(p["valor_ponderado"])

    return {
        "win_rate": len(ganhas) / len(fechadas),
        "ticket": sum(float(o["valor_anual"]) for o in ganhas) / len(ganhas),
        "ciclo": sum(int(o["ciclo_dias"]) for o in ganhas) / len(ganhas),
        "pipeline": sum(float(p["valor_anual"]) for p in pipe),
        "ponderado": sum(float(p["valor_ponderado"]) for p in pipe),
        "funil": [(e, len(funil[e])) for e in ETAPAS],
        "vendedores": sorted(((v, g / f) for v, (f, g) in por_vendedor.items()), key=lambda x: -x[1]),
        "produtos": sorted(((p, len(produto_g[p]) / len(f)) for p, f in produto_f.items()), key=lambda x: -x[1]),
        "previsao": sorted(previsao.items()),
        "trimestres": trimestres(),
    }


def trimestres(ultimos=8):
    """Valor anual ganho por trimestre de fechamento, os mais recentes."""
    soma = defaultdict(float)
    for linha in ler("vendas_por_mes"):
        ano, mes = linha["mes"][:4], int(linha["mes"][5:7])
        soma[f"{ano} T{(mes - 1) // 3 + 1}"] += float(linha["valor_anual"])
    return sorted(soma.items())[-ultimos:]


# ---------- gráficos em SVG

def barras(linhas, largura=520, rotulo=150, destaque=None, referencia=None):
    """Barras horizontais com o valor escrito na ponta. linhas: (nome, valor, texto)."""
    maior = max(v for _, v, _ in linhas)
    espaco = largura - rotulo - 70
    altura = len(linhas) * 28 + 6
    partes = []
    if referencia is not None:
        x = rotulo + referencia / maior * espaco
        partes.append(f'<line class="ref" x1="{x:.1f}" x2="{x:.1f}" y1="0" y2="{altura}"/>'
                      f'<text class="tick" x="{x + 4:.1f}" y="{altura - 2}">média</text>')
    for i, (nome, valor, texto) in enumerate(linhas):
        y = 3 + i * 28
        comp = max(valor / maior * espaco, 2)
        cor = "s2" if nome == destaque else "s1"
        partes.append(
            f'<g><title>{escape(nome)}: {escape(texto)}</title>'
            f'<text x="{rotulo - 8}" y="{y + 15}" text-anchor="end">{escape(nome)}</text>'
            f'<rect class="{cor}" x="{rotulo}" y="{y}" width="{comp:.1f}" height="20" rx="4"/>'
            f'<text class="val" x="{rotulo + comp + 6:.1f}" y="{y + 15}">{escape(texto)}</text></g>')
    return f'<svg viewBox="0 0 {largura} {altura}" role="img">{"".join(partes)}</svg>'


def funil_svg(etapas, largura=520):
    """Funil centralizado: cada barra do tamanho das oportunidades que chegaram."""
    primeira = etapas[0][1]
    altura = len(etapas) * 40
    partes = []
    for i, (etapa, n) in enumerate(etapas):
        comp = (largura - 40) * n / primeira
        x = (largura - comp) / 2
        y = i * 40
        partes.append(
            f'<g><title>{escape(etapa)}: {num(n)} oportunidades</title>'
            f'<rect class="s1" x="{x:.1f}" y="{y}" width="{comp:.1f}" height="32" rx="4"/>'
            f'<text class="dentro" x="{largura / 2}" y="{y + 21}" text-anchor="middle">'
            f'{escape(etapa)} · {num(n)} · {pct(n / primeira)}</text></g>')
    return f'<svg viewBox="0 0 {largura} {altura}" role="img">{"".join(partes)}</svg>'


def colunas(meses, rotulo, largura=520, altura=210):
    maior = max(v for _, v in meses)
    passo = (largura - 20) / len(meses)
    partes = []
    for i, (mes, v) in enumerate(meses):
        h = v / maior * (altura - 40)
        x = 10 + i * passo
        nome = rotulo(mes)
        partes.append(
            f'<g><title>{nome}: {brl(v)}</title>'
            f'<rect class="s1" x="{x + 4:.1f}" y="{altura - 22 - h:.1f}" width="{passo - 8:.1f}" height="{h:.1f}" rx="4"/>'
            f'<text class="val" x="{x + passo / 2:.1f}" y="{altura - 26 - h:.1f}" text-anchor="middle">{curto(v)}</text>'
            f'<text class="tick" x="{x + passo / 2:.1f}" y="{altura - 6}" text-anchor="middle">{nome}</text></g>')
    return f'<svg viewBox="0 0 {largura} {altura}" role="img">{"".join(partes)}</svg>'


def cartao(titulo, nota, corpo, largo=False):
    return (f'<section class="cartao{" largo" if largo else ""}"><h2>{escape(titulo)}</h2>'
            f'<p class="nota">{escape(nota)}</p>{corpo}</section>')


def montar() -> str:
    k = indicadores()
    passagens = [(f"{a} → {b}", nb / na, pct(nb / na))
                 for (a, na), (b, nb) in zip(k["funil"], k["funil"][1:])]
    pior = min(passagens, key=lambda p: p[1])[0]
    kpis = [(pct(k["win_rate"]), "win rate (ganhas ÷ fechadas)"), (brl(k["ticket"]), "ticket médio anual"),
            (f"{num(k['ciclo'], 1)} dias", "ciclo médio de venda"),
            (brl(k["ponderado"]), f"pipeline ponderado, de {brl(k['pipeline'])} abertos")]
    cartoes = "".join(f'<div class="kpi"><b>{escape(v)}</b><span>{escape(t)}</span></div>' for v, t in kpis)
    corpo = "".join([
        cartao("Funil", "Oportunidades que chegaram a cada etapa e a fração da primeira.", funil_svg(k["funil"])),
        cartao("Win rate por vendedor", "Ganhas ÷ fechadas; a linha marca a média do time.",
               barras([(v, t, pct(t)) for v, t in k["vendedores"]], rotulo=170, referencia=k["win_rate"])),
        cartao("Passagem entre etapas", "Fração que segue para a etapa seguinte; em laranja, o gargalo.",
               barras(passagens, rotulo=230, destaque=pior)),
        cartao("Win rate por produto, negócio novo", "Fechadas que continham o produto, sem expansão: com ela, o tipo de negócio pesa mais que o produto.",
               barras([(p, t, pct(t)) for p, t in k["produtos"]], rotulo=170)),
        cartao("Previsão de receita", "Pipeline aberto ponderado pela chance de ganhar, por mês previsto de fechamento.",
               colunas(k["previsao"], lambda m: f"{MESES[int(m[5:7]) - 1]} {m[:4]}")),
        cartao("Valor ganho por trimestre", "Valor anual das vendas ganhas; o último trimestre ainda está em curso.",
               colunas(k["trimestres"], lambda t: t)),
    ])
    return PAGINA.format(kpis=cartoes, cartoes=corpo)


PAGINA = """<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>NovaTech · Funil de vendas (prévia)</title>
<style>
:root {{ --fundo: #f4f3f0; --cartao: #fcfcfb; --borda: #e2e1dc; --texto: #0b0b0b; --apoio: #52514e;
        --suave: #6f6e69; --s1: #2a78d6; --s2: #eb6834; }}
* {{ box-sizing: border-box; }}
body {{ margin: 0; background: var(--fundo); color: var(--texto); font: 15px/1.5 system-ui, "Segoe UI", sans-serif; }}
main {{ max-width: 1180px; margin: 0 auto; padding: 28px 20px 40px; }}
h1 {{ font-size: 24px; margin: 0; }}
header p {{ margin: 4px 0 18px; color: var(--apoio); }}
.kpis {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; }}
.kpi, .cartao {{ background: var(--cartao); border: 1px solid var(--borda); border-radius: 12px; }}
.kpi {{ padding: 14px 16px; }}
.kpi b {{ display: block; font-size: 24px; font-variant-numeric: tabular-nums; }}
.kpi span {{ color: var(--apoio); font-size: 13px; }}
.grade {{ display: grid; grid-template-columns: 1fr 1fr; gap: 14px; margin-top: 14px; }}
.cartao {{ padding: 16px 18px; min-width: 0; }}
.cartao.largo {{ grid-column: 1 / -1; }}
h2 {{ font-size: 15px; margin: 0; }}
.nota {{ color: var(--apoio); font-size: 12.5px; margin: 2px 0 10px; }}
svg {{ width: 100%; height: auto; display: block; }}
svg text {{ fill: var(--apoio); font-size: 12px; }}
svg .val {{ fill: var(--texto); font-weight: 600; }}
svg .tick {{ fill: var(--suave); font-size: 11px; }}
svg .dentro {{ fill: #fff; font-weight: 600; }}
.s1 {{ fill: var(--s1); }} .s2 {{ fill: var(--s2); }}
.ref {{ stroke: var(--suave); stroke-dasharray: 3 4; opacity: 0.6; }}
footer {{ margin-top: 18px; color: var(--suave); font-size: 12.5px; }}
</style>
</head>
<body>
<main>
<header><h1>NovaTech · Funil de vendas</h1>
<p>Prévia do dashboard do Tableau Public, gerada pelos mesmos CSVs · seed 42 · 2023 a nov 2026</p></header>
<div class="kpis">{kpis}</div>
<div class="grade">{cartoes}</div>
<footer>Gerado por python previa.py a partir de dados/. Dados sintéticos do projeto 01.</footer>
</main>
</body>
</html>
"""


if __name__ == "__main__":
    destino = RAIZ / "docs" / "previa.html"
    destino.write_bytes(montar().encode("utf-8"))
    print(f"Prévia gravada em {destino}")
