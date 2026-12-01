from django.contrib import messages
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.contrib.auth.decorators import login_required, user_passes_test
from modulos.gestao.forms import *
from modulos.gestao.filters import *
from modulos.permissoes import admin_ccs_prs
from django.db.models import Q, Count, F, Max
from django.db.models import Sum
from datetime import timedelta
from modulos.qop.models import QOPCargoPostoPessoal
from datetime import timedelta, date
from django.db.models import Sum
from django.db.models import Count
from django.db.models.functions import TruncMonth, TruncDay
import json
from django.http import JsonResponse

# Pelotão de Reabastecimento e Serviços

# PRS - Início
@login_required(login_url="/login/")
@user_passes_test(admin_ccs_prs, login_url='/acesso_negado/')
def ccs_prs(request):
    return render(request, 'gestao/ccs/pelotao_reabastecimento_servicos/index.html')
