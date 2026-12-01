from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render

from modulos.permissoes import admin_btm_ctmap_secretaria
from modulos.gestao.utils import construir_contexto_pauta_chamada


SUBUNIDADE = "BTm/CTmAp"
SUBUNIDADE_EXTENSO = "Companhia de Transmissões de Apoio"
SUBUNIDADE_LOGO = "img/logos/ctmap_logo.png"
UNIDADE = "Regimento de Transmissões"


@login_required(login_url="/login/")
@user_passes_test(admin_btm_ctmap_secretaria, login_url="/acesso_negado/")
def btm_ctmap_secretaria_pauta_chamada(request):
    context = construir_contexto_pauta_chamada(
        request=request,
        subunidade=SUBUNIDADE,
        subunidade_extenso=SUBUNIDADE_EXTENSO,
        subunidade_logo=SUBUNIDADE_LOGO,
        unidade=UNIDADE,
    )

    return render(
        request,
        "gestao/comum/dashboard/pauta_chamada/imprimir.html",
        context,
    )