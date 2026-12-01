from modulos.gestao.filters import *
from modulos.permissoes import admin_comando_cmdt
from datetime import datetime, timedelta, date
from django.shortcuts import render
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Q
from django.db.models import Value, CharField
from django.db.models.functions import Concat
from django.utils.timezone import now


@login_required(login_url="/login/")
@user_passes_test(admin_comando_cmdt, login_url='/acesso_negado/')
def comando_cmdt_dashboard(request):

    context = {}

    return render(request, 'gestao/comando/cmdt/index.html', context)
