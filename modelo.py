"""Geração opcional via Ollama no próprio computador."""
import json
from urllib.request import ProxyHandler, build_opener, Request

MODELO = "qwen2.5:0.5b"


def gerar(pergunta, trecho):
    dados = {"model": MODELO, "stream": True, "messages": [
        {"role": "system", "content": "Responda em português usando apenas o trecho fornecido. Se insuficiente, diga isso."},
        {"role": "user", "content": json.dumps({"pergunta": pergunta, "trecho": trecho}, ensure_ascii=False)}
    ]}
    pedido = Request("http://127.0.0.1:11434/api/chat", data=json.dumps(dados).encode(),
                     headers={"Content-Type": "application/json"})
    with build_opener(ProxyHandler({})).open(pedido, timeout=30) as resposta:
        for linha in resposta:
            parte = json.loads(linha)
            if "error" in parte:
                raise ValueError("Falha do modelo")
            yield parte.get("message", {}).get("content", "")
            if parte.get("done"):
                return
        raise ValueError("Fluxo interrompido")
