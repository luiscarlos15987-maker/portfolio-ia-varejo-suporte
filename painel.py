"""Painel de demonstração para um operador local."""
import getpass
import secrets
import threading
from collections import deque
from time import monotonic

from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from pydantic import BaseModel, Field

from busca import recuperar
from modelo import gerar

HTML = """<!doctype html><html lang="pt-BR"><meta charset="utf-8"><title>Central de atendimento</title>
<style>body{max-width:46rem;margin:10vh auto;padding:1rem;font:18px system-ui;color:#173733}
input,button{font:inherit;padding:.6rem}input{width:90%}pre{white-space:pre-wrap}</style>
<h1>Central de atendimento</h1><p>Consulte o manual da loja fictícia.</p>
<form><label>Pergunta <input required maxlength="500" value="Qual o prazo de troca?"></label>
<p><label><input type="checkbox" style="width:auto"> Redigir com Ollama local</label></p>
<button>Consultar</button></form><pre aria-live="polite"></pre>
<script>const form=document.querySelector('form'), out=document.querySelector('pre');
form.onsubmit=async e=>{e.preventDefault();form.querySelector('button').disabled=true;out.textContent='';
try{const r=await fetch('/consulta',{method:'POST',headers:{'Content-Type':'application/json'},
body:JSON.stringify({pergunta:form.elements[0].value,gerar:form.elements[1].checked})});
if(!r.ok)throw Error('Consulta recusada ('+r.status+')');
const leitor=r.body.pipeThrough(new TextDecoderStream()).getReader();
while(true){const parte=await leitor.read();if(parte.done)break;out.textContent+=parte.value;}}
catch(err){out.textContent=err.message}finally{form.querySelector('button').disabled=false}};</script></html>"""


class Consulta(BaseModel):
    pergunta: str = Field(min_length=1, max_length=500)
    gerar: bool = False


def criar_app(senha):
    if len(senha) < 12:
        raise ValueError("Use uma senha temporária com pelo menos 12 caracteres.")
    def autenticar(c: HTTPBasicCredentials = Depends(HTTPBasic())):
        if c.username != "demo" or not secrets.compare_digest(c.password.encode(), senha.encode()):
            raise HTTPException(401, headers={"WWW-Authenticate": "Basic"})

    app = FastAPI(dependencies=[Depends(autenticar)], docs_url=None, redoc_url=None, openapi_url=None)
    consultas = deque()
    trava = threading.Lock()

    @app.get("/", response_class=HTMLResponse)
    def inicio():
        return HTML

    @app.post("/consulta")
    def consultar(entrada: Consulta):
        agora = monotonic()
        with trava:
            while consultas and consultas[0] <= agora - 60:
                consultas.popleft()
            if len(consultas) >= 10:
                raise HTTPException(429)
            consultas.append(agora)
        evidencia = recuperar(entrada.pergunta)

        def resposta():
            if not evidencia:
                yield "Evidência insuficiente."
                return
            trecho, fonte = evidencia
            yield f"Fonte: {fonte}\n{trecho}\n"
            if entrada.gerar:
                try:
                    yield from gerar(entrada.pergunta, trecho)
                except (OSError, ValueError, KeyError):
                    yield "\nGeração indisponível. Consulte o trecho acima."
        return StreamingResponse(resposta(), media_type="text/plain", headers={"Cache-Control": "no-store"})
    return app


if __name__ == "__main__":
    import uvicorn
    app = criar_app(getpass.getpass("Crie a senha temporária do usuário demo: "))
    uvicorn.run(app, host="127.0.0.1", port=8000, access_log=False)
