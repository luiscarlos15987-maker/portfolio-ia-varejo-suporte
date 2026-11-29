import secrets
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient
from ajuste import preparar
from busca import recuperar
from comercial import atender
from dados import analisar
from painel import criar_app

BASE = Path(__file__).parent


class Portfolio(unittest.TestCase):
    def test_receita(self):
        _, linhas = analisar(BASE / "exemplos/vendas.csv", "Qual o faturamento por setor?")
        self.assertEqual(linhas, [("Mercearia", 2500), ("Hortifruti", 1500)])

    def test_unidades(self):
        _, linhas = analisar(BASE / "exemplos/vendas.csv", "unidades por setor")
        self.assertEqual(dict(linhas), {"Mercearia": 5, "Hortifruti": 5})

    def test_consulta_desconhecida(self):
        with self.assertRaises(ValueError):
            analisar(BASE / "exemplos/vendas.csv", "previsão de vendas")

    def test_csv_invalido(self):
        with tempfile.TemporaryDirectory() as pasta:
            arquivo = Path(pasta) / "v.csv"
            arquivo.write_text("setor,unidades,centavos\nA,-2,3\n")
            with self.assertRaises(ValueError):
                analisar(arquivo, "unidades por setor")

    def test_fontes(self):
        trecho, fonte = recuperar("Qual o prazo de troca?")
        self.assertIn("15 dias", trecho)
        self.assertEqual(fonte, "manual.txt §1")
        self.assertIsNone(recuperar("Qual a previsão meteorológica?"))

    def test_comercial(self):
        for mensagem, esperado in [("Quero um orçamento", "Qualificação"), ("Agendar reunião", "Agenda"),
                                   ("Prazo de troca", "FAQ"), ("Dúvida especial", "Atendimento humano"),
                                   ("Fazer retorno", "Revisão")]:
            self.assertEqual(atender(mensagem)[0], esperado)
        self.assertEqual(atender("retorno", True)[0], "Rascunho")

    def test_dados_treino(self):
        treino, teste = preparar()
        self.assertEqual({r for _, r in treino}, {r for _, r in teste})
        self.assertFalse(set(treino) & set(teste))


class Painel(unittest.TestCase):
    def setUp(self):
        senha = secrets.token_hex(16)
        self.cliente = TestClient(criar_app(senha))
        self.auth = ("demo", senha)
        self.dados = {"pergunta": "Prazo de troca?"}

    def consulta(self, **extras):
        return self.cliente.post("/consulta", auth=self.auth, json=self.dados | extras)

    def test_login(self):
        self.assertEqual(self.cliente.get("/").status_code, 401)
        self.assertEqual(self.cliente.post("/consulta", json=self.dados).status_code, 401)
        self.assertEqual(self.cliente.get("/", auth=self.auth).status_code, 200)

    def test_resposta(self):
        self.assertIn("15 dias", self.consulta().text)
        self.assertEqual(self.consulta(pergunta="").status_code, 422)

    def test_limite(self):
        for _ in range(10):
            self.assertEqual(self.consulta().status_code, 200)
        self.assertEqual(self.consulta().status_code, 429)

    @patch("painel.gerar", side_effect=OSError)
    def test_modelo_indisponivel(self, _):
        self.assertIn("Geração indisponível", self.consulta(gerar=True).text)
