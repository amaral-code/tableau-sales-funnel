"""Exporta do banco do projeto 09 os arquivos que o Tableau Public lê.

    python exportar.py

O Tableau Public não conecta em banco de dados, só em arquivo. Cada
consulta de exportacoes/ vira um CSV em dados/, que vai para o git: quem
abrir o dashboard tem exatamente os dados com que ele foi feito.

A conexão usa as variáveis padrão do PostgreSQL (PGHOST, PGUSER...),
lidas de um .env fora do git, como no projeto 09.
"""

import os
import time
from pathlib import Path

import psycopg

RAIZ = Path(__file__).parent


def carregar_env() -> None:
    arquivo = RAIZ / ".env"
    if arquivo.exists():
        for linha in arquivo.read_text(encoding="utf-8").splitlines():
            if "=" in linha and not linha.lstrip().startswith("#"):
                chave, valor = linha.split("=", 1)
                os.environ.setdefault(chave.strip(), valor.strip())


def exportar() -> dict[str, int]:
    carregar_env()
    linhas = {}
    with psycopg.connect() as con, con.cursor() as cur:
        for consulta in sorted((RAIZ / "exportacoes").glob("*.sql")):
            sql = consulta.read_text(encoding="utf-8").strip().rstrip(";")
            destino = RAIZ / "dados" / f"{consulta.stem}.csv"
            with destino.open("wb") as arquivo, cur.copy(f"COPY ({sql}) TO STDOUT WITH (FORMAT csv, HEADER)") as copy:
                for bloco in copy:
                    arquivo.write(bloco)
            # uma linha é o cabeçalho
            linhas[destino.name] = destino.read_bytes().count(b"\n") - 1
    return linhas


if __name__ == "__main__":
    inicio = time.perf_counter()
    for nome, n in exportar().items():
        print(f"dados/{nome:28s}{n:>7d} linhas")
    print(f"Exportado em {time.perf_counter() - inicio:.1f}s")
