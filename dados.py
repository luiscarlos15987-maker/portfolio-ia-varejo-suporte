"""Consultas locais sobre vendas, com valores inteiros em centavos."""
import argparse
import csv
import sqlite3
from pathlib import Path

CONSULTAS = {
    "faturamento por setor": "SELECT setor, SUM(unidades * centavos) FROM vendas GROUP BY setor ORDER BY 2 DESC, setor",
    "unidades por setor": "SELECT setor, SUM(unidades) FROM vendas GROUP BY setor ORDER BY 2 DESC, setor",
}


def analisar(arquivo, pergunta):
    texto = pergunta.casefold().strip(" ?.")
    intencoes = [chave for chave in CONSULTAS if chave in texto]
    if len(intencoes) != 1:
        raise ValueError("Escolha uma consulta: " + " ou ".join(CONSULTAS))
    sql = CONSULTAS[intencoes[0]]
    with Path(arquivo).open(encoding="utf-8-sig", newline="") as entrada:
        linhas = csv.DictReader(entrada)
        if linhas.fieldnames != ["setor", "unidades", "centavos"]:
            raise ValueError("Cabeçalho esperado: setor,unidades,centavos")
        banco = sqlite3.connect(":memory:")
        try:
            banco.execute("CREATE TABLE vendas(setor TEXT, unidades INTEGER, centavos INTEGER)")
            for i, item in enumerate(linhas, start=2):
                setor = (item["setor"] or "").strip()
                numeros = [item[k] or "" for k in ("unidades", "centavos")]
                if (i > 10001 or None in item or not setor.isprintable() or len(setor) > 80
                        or any(not n.isascii() or not n.isdecimal() or len(n) > 7 for n in numeros)):
                    raise ValueError(f"Linha inválida ou limite excedido na linha {i}")
                banco.execute("INSERT INTO vendas VALUES (?, ?, ?)", (setor, *map(int, numeros)))
            return sql, banco.execute(sql).fetchall()
        finally:
            banco.close()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv")
    p.add_argument("pergunta")
    args = p.parse_args()
    sql, grupos = analisar(args.csv, args.pergunta)
    print(sql)
    teto = max((valor for _, valor in grupos), default=0)
    for setor, valor in grupos:
        unidade = f"R$ {valor // 100},{valor % 100:02}" if "centavos" in sql else str(valor)
        print(f"{setor:20} {unidade:>12}  {'#' * (30 * valor // (teto or 1))}")
