from modulos.unidade.models import *
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from modulos.gestao.filters import *
from dateutil.relativedelta import relativedelta
from django.db.models import Sum
from datetime import datetime

@login_required(login_url="/login/")
def unidade_gastos_mensais(request):
    ultima_atualizacao = GastosMensaisImpressao.objects.all().order_by('-data')[0]

    data_mais_recente = GastosMensaisImpressao.objects.aggregate(Max('data'))['data__max']

    if data_mais_recente:
        ultimo_ano = data_mais_recente - timedelta(days=365)
    else:
        ultimo_ano = None

    impressoes_global = GastosMensaisImpressao.objects.all()
    impressoes = GastosMensaisImpressao.objects.filter(data__gte=ultimo_ano)
    nr_impressoes_ultimo_ano = GastosMensaisImpressao.objects.filter(data__gte=ultimo_ano).count()

    if nr_impressoes_ultimo_ano > 0:
        total_pb = GastosMensaisImpressao.objects.filter(data__gte=ultimo_ano).aggregate(Sum('pb'))['pb__sum']
        total_cores = GastosMensaisImpressao.objects.filter(data__gte=ultimo_ano).aggregate(Sum('cores'))['cores__sum']
        media_pb = total_pb / 12
        media_cores = total_cores / 12
    else:
        total_pb = 0
        total_cores = 0
        media_pb = total_pb / 12
        media_cores = total_cores / 12

    context = {
        'impressoes_global': impressoes_global,
        'ultima_atualizacao': ultima_atualizacao,
        'impressoes': impressoes,
        'total_pb': total_pb,
        'total_cores': total_cores,
        'media_pb': media_pb,
        'media_cores': media_cores,
    }

    return render(request, 'unidade/gastos_mensais/gastos_mensais.html', context)
