from gesru.versoes import VERSAO_ATUAL, VERSOES

NOME_APLICACAO = "GesRUD"
NOME_COMPLETO_APLICACAO = "Gestão dos Recursos da Unidade - Digital"


def identidade_aplicacao(request):
    return {
        "nome_aplicacao": NOME_APLICACAO,
        "nome_completo_aplicacao": NOME_COMPLETO_APLICACAO,
        "versao_aplicacao": VERSAO_ATUAL,
        "versoes_aplicacao": VERSOES,
    }
