from django.contrib import messages
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.contrib.auth.decorators import login_required, user_passes_test
from modulos.gestao.forms import *
from modulos.gestao.filters import *
from modulos.permissoes import admin_em_secpes_matricula
from django.db.models import Q
from modulos.qop.models import QOPCargoPostoPessoal
from datetime import timedelta
from django.db.models import Max
from django.contrib.auth.models import User
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db.models import Count


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_matricula, login_url='/acesso_negado/')
def em_secpes_matricula_analise_louvor(request):
    """Análise de louvores: cola-se o texto e devolve-se a análise completa (critérios por medalha e elegibilidade)."""
    if request.method == 'POST':
        from django.http import JsonResponse
        from modulos.gestao.utils import analisar_texto_louvor_jd
        analise = analisar_texto_louvor_jd(request.POST.get('texto', ''))
        return JsonResponse({'success': True, 'analise': analise, 'ranges': analise.get('_ranges', [])})
    return render(request, 'gestao/em/secpes/matricula/louvores_condecoracoes/analise_louvor.html')
