"""Simule a triagem e prepare a próxima ação para revisão humana."""
import argparse
from busca import recuperar, termos


def atender(mensagem, consentimento=False):
    palavras = termos(mensagem)
    if palavras & {"agendar", "reuniao", "horarios"}:
        return "Agenda", "Quais dois horários funcionam para você? A equipe confirmará a disponibilidade."
    if palavras & {"orcamento", "contratar", "proposta"}:
        return "Qualificação", "Qual tarefa deseja automatizar, qual o volume mensal e quando pretende começar?"
    if palavras & {"retorno", "followup"}:
        if consentimento:
            return "Rascunho", "Podemos retomar a proposta? Há algum ponto que gostaria de ajustar?"
        return "Revisão", "Aguarde a autorização de contato."
    evidencia = recuperar(mensagem)
    if evidencia:
        return "FAQ", " ".join(evidencia)
    return "Atendimento humano", "Encaminhar a dúvida à equipe."


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mensagem")
    p.add_argument("--contato-autorizado", action="store_true")
    a = p.parse_args()
    print(*atender(a.mensagem, a.contato_autorizado), sep=" — ")
