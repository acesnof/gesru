# coding=utf-8
from django.contrib import messages
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.contrib.auth.decorators import login_required, user_passes_test
from modulos.gestao.forms import *
from modulos.gestao.filters import *
from modulos.permissoes import (
    admin_comando,
    admin_comando_cmdt,
)
from django.db.models import Q, Count, F
from django.db.models import Sum
from datetime import timedelta
from modulos.qop.models import QOPCargoPostoPessoal
from datetime import timedelta, date
from django.db.models import Sum
from django.db.models import Count
from django.db.models.functions import TruncMonth, TruncDay
import json
from django.http import JsonResponse
from django.contrib import messages
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.contrib.auth.decorators import login_required, user_passes_test
from modulos.administracao.forms import *
from modulos.gestao.forms import *
from modulos.gestao.filters import *
from modulos.permissoes import (
    admin_comando,
    admin_comando_cmdt,
)


# Comando

# Comando - Index
@login_required(login_url="/login/")
@user_passes_test(admin_comando, login_url='/acesso_negado/')
def comando(request):
    return render(request, 'gestao/comando/index.html')


# Comando - Comandante - Index
@login_required(login_url="/login/")
@user_passes_test(admin_comando_cmdt, login_url='/acesso_negado/')
def comando_cmdt(request):
    return render(request, 'gestao/comando/cmdt/index.html')
