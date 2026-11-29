"""Ajuste supervisionado de um modelo causal local para classificar chamados."""
import argparse
import json
from pathlib import Path

AMOSTRAS = {
    "treino": [
        ("A entrega atrasou", "entrega"), ("Onde está meu pacote?", "entrega"),
        ("O rastreio está parado", "entrega"), ("Faltou uma caixa no envio", "entrega"),
        ("Recebi cobrança duplicada", "cobranca"), ("O boleto venceu", "cobranca"),
        ("Preciso da segunda via da fatura", "cobranca"), ("Quando recebo meu estorno?", "cobranca"),
    ],
    "teste": [("Gostaria do rastreio da encomenda", "entrega"), ("Minha fatura veio em dobro", "cobranca")]
}
ROTULOS = ("entrega", "cobranca")


def preparar():
    treino, teste = AMOSTRAS.values()
    textos = [texto.casefold().strip() for texto, _ in treino + teste]
    if len(set(textos)) != len(textos) or any(r not in ROTULOS for _, r in treino + teste):
        raise ValueError("Reveja duplicatas e rótulos")
    return treino, teste


def treinar(pasta):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    torch.manual_seed(17)
    pasta = Path(pasta).resolve(strict=True)
    tokenizer = AutoTokenizer.from_pretrained(pasta, local_files_only=True)
    modelo = AutoModelForCausalLM.from_pretrained(pasta, local_files_only=True, use_safetensors=True)
    treino, teste = preparar()

    def perda(texto, rotulo):
        prefixo = tokenizer.encode(f"Chamado: {texto}\nCategoria:", add_special_tokens=False)
        alvo = tokenizer.encode(" " + rotulo, add_special_tokens=False)
        ids = torch.tensor([prefixo + alvo])
        labels = torch.tensor([[-100] * len(prefixo) + alvo])
        return modelo(input_ids=ids, labels=labels).loss

    def avaliar():
        modelo.eval()
        with torch.no_grad():
            certos = sum(min(ROTULOS, key=lambda r: perda(t, r).item()) == esperado for t, esperado in teste)
        return {"acertos": certos, "total": len(teste)}

    antes = avaliar()
    modelo.train()
    otimizador = torch.optim.AdamW(modelo.parameters(), lr=0.00005)
    for _ in range(2):
        for texto, rotulo in treino:
            otimizador.zero_grad()
            perda(texto, rotulo).backward()
            otimizador.step()
    depois = avaliar()
    destino = Path("saida-modelo")
    destino.mkdir(exist_ok=False)
    modelo.save_pretrained(destino, safe_serialization=True)
    tokenizer.save_pretrained(destino)
    print(json.dumps({"antes": antes, "depois": depois}))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--modelo-local")
    a = p.parse_args()
    if a.modelo_local:
        treinar(a.modelo_local)
    else:
        treino, teste = preparar()
        print(f"{len(treino)} exemplos de treino e {len(teste)} de teste validados.")
