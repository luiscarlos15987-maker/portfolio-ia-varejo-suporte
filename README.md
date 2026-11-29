# Portfólio de IA aplicada ao varejo e suporte

Cinco demonstrações em Python para apresentar no VS Code. O manual, as vendas e os chamados são fictícios. A demonstração principal funciona localmente, sem conta de provedor ou chave de API.

## Comece pelo relatório de vendas

Extraia o ZIP e abra a pasta que contém este README no VS Code. No terminal PowerShell, com Python 3.12 instalado, execute:

```powershell
py -3.12 dados.py exemplos/vendas.csv "Qual o faturamento por setor?"
```

Mercearia soma R$ 25,00 e Hortifruti soma R$ 15,00. O programa mostra o SQL e uma barra proporcional para cada setor. Experimente também “unidades por setor”. O interpretador reconhece essas duas intenções. O banco SQLite é temporário e os campos do CSV são validados. Para usar outro arquivo, siga o cabeçalho do exemplo e informe o preço unitário em centavos.

## Busca com fontes e geração opcional

```powershell
py -3.12 busca.py "Qual o prazo de troca?"
```

A busca local compara palavras da pergunta com os títulos do manual e devolve o parágrafo original e sua localização. Uma pergunta sem correspondência suficiente, ou um empate, pede mais evidência. O painel abaixo acrescenta geração a partir desse trecho. A referência identifica o trecho recuperado. Confira a redação do modelo antes de usá-la. A busca é lexical e pode perder sinônimos ou recuperar uma seção inadequada.

## Painel de suporte

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements-web.txt
.\.venv\Scripts\python painel.py
```

Defina uma senha temporária ASCII com pelo menos 12 caracteres no prompt oculto. Abra http://127.0.0.1:8000 e entre com o usuário demo. O painel limita as consultas a dez por minuto e oferece respostas em streaming. A senha dura até encerrar o processo. O protótipo usa HTTP local e foi desenhado para um operador no próprio PC. Uma oferta SaaS pública exigiria HTTPS, contas isoladas e gestão de uso persistente.

Para experimentar a redação generativa, instale o Ollama pelo site oficial, execute `ollama pull qwen2.5:0.5b`, mantenha o serviço local disponível e marque “Redigir com Ollama local”. O download do modelo exige internet. A aplicação envia a pergunta e o trecho somente à porta local 11434. O texto original continua visível se o modelo falhar.

## Ajuste supervisionado para triagem de chamados

```powershell
py -3.12 ajuste.py
```

Valida oito exemplos de treino e dois de teste. O script opcional compara a classificação antes e depois do ajuste dos pesos. Para treinar, use um ambiente separado com torch e transformers instalados e um checkpoint causal pequeno em safetensors, com tokenizer, já disponível na pasta modelos/base. Execute `python ajuste.py --modelo-local modelos/base`. O script executa duas épocas em CPU e grava em saida-modelo. A pasta de saída deve estar livre. O tamanho da amostra serve para experimentar o processo. A validação do conjunto foi executada; treinamento, consumo de memória e ganho de acurácia dependem do checkpoint e ainda estão por medir.

## Atendimento e vendas

```powershell
py -3.12 comercial.py "Quero um orçamento"
py -3.12 comercial.py "Quero agendar uma reunião"
py -3.12 comercial.py "Preparar retorno" --contato-autorizado
```

Triagem por regras, consulta ao manual, qualificação de leads e rascunho de follow-up. A agenda coleta preferências. A confirmação e o envio ficam com o operador. É uma base para um futuro fluxo no n8n.

## Reproduzir os testes

Na pasta do README, após instalar as dependências do painel:

```powershell
.\.venv\Scripts\python -m unittest -v
```

Os testes verificam somas em centavos, consultas reconhecidas, CSV inválido, referências, perguntas fora do manual, consentimento, separação de treino e teste, autenticação, limite de uso e indisponibilidade do modelo. A integração com um modelo real é uma etapa local separada.

## Publicação

Sugestão de nome: portfolio-ia-varejo-suporte. O ZIP contém uma seleção explícita de código, testes, documentos e exemplos sintéticos. Extraia-o em uma pasta nova. Guarde futuros arquivos reais em privado/. Confira `git status --short` e `git diff --cached` antes do commit. Se futuramente integrar um serviço externo, configure a credencial no servidor e habilite a proteção de push disponível no GitHub. A revisão deste pacote cobre os arquivos entregues, não alterações futuras.

## Referências

- [GitHub — Push protection](https://docs.github.com/en/code-security/concepts/secret-security/push-protection)
- [Ollama — API de chat](https://docs.ollama.com/api/chat)
- [Hugging Face — Fine-tuning](https://huggingface.co/docs/transformers/training)
