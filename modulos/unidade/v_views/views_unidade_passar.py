from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from modulos.infoboard.v_views.visualizacao_views import get_infoboard_escalas_servico_context


@login_required(login_url="/login/")
def unidade_passar(request):
    """Visão geral do PASSAR: acessos."""
    return render(request, 'unidade/passar/index.html')


@login_required(login_url="/login/")
def unidade_passar_situacao_escalas_servico(request):
    context = get_infoboard_escalas_servico_context()
    return render(request, 'unidade/passar/situacao/escalas_servico/index.html', context)
