"""Recuperação extrativa com referência verificável por parágrafo."""
import re
import sys
import unicodedata
from pathlib import Path

MANUAL = Path(__file__).parent / "exemplos" / "manual.txt"
VAZIAS = set("a o um uma de da do os as qual quais como posso para e em meu minha que quanto por favor".split())


def termos(texto):
    texto = unicodedata.normalize("NFKD", texto.casefold())
    return set(re.findall(r"[a-z0-9]+", "".join(c for c in texto if not unicodedata.combining(c)))) - VAZIAS


def recuperar(pergunta, manual=MANUAL):
    consulta = termos(pergunta)
    candidatos = []
    for i, bloco in enumerate(manual.read_text(encoding="utf-8").strip().split("\n\n"), 1):
        titulo, _, resposta = bloco.partition("\n")
        comuns = consulta & termos(titulo)
        if comuns and resposta:
            candidatos.append((len(comuns) / max(1, len(consulta)), i, resposta))
    candidatos.sort(reverse=True)
    if not candidatos or candidatos[0][0] < 0.5:
        return None
    if len(candidatos) > 1 and candidatos[0][0] == candidatos[1][0]:
        return None
    _, i, trecho = candidatos[0]
    return trecho, f"{manual.name} §{i}"


if __name__ == "__main__":
    print(recuperar(" ".join(sys.argv[1:])) or "Evidência insuficiente.")
